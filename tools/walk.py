"""Bake the common walk surface and turn-by-turn directions at 20 cm intervals.
An x,z cell can have up to six independent floors. Only edges with compatible
foot heights are connected. Neither stairs nor room boundaries need portals.
"""

import json, numpy as np, struct, zlib, math
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.ndimage import distance_transform_edt
from pathlib import Path

D = json.loads(Path("src/campus.json").read_text(encoding="utf-8"))
W, L, N = 780, 662, 6
B = 0.425
x = np.arange(W) / 5 - 50
z = np.arange(L) / 5 - 54
X, Z = np.meshgrid(x, z)
height = np.full((N, L, W), -1, dtype=np.int16)
ground = (
    (X >= -48.7)
    & (X <= 103.0)
    & (Z >= -52.45)
    & (Z <= 52.45)
    & ((X / 18.62) ** 2 + (Z / 14.62) ** 2 >= 1.0)
)
ground |= (X >= 16.4) & (X <= 86.6) & (Z > 52.45) & (Z <= 76.05)
height[0, ground] = 0


def idx(x0, z0, x1, z1, pad=0.0):
    return (
        slice(int(np.searchsorted(z, z0 - pad - 0.0001)), int(np.searchsorted(z, z1 + pad + 0.0001))),
        slice(int(np.searchsorted(x, x0 - pad - 0.0001)), int(np.searchsorted(x, x1 + pad + 0.0001))),
    )


for A, C, E, J, _ in D["cut"]:
    height[0][idx(A, C, E, J, 0.018)] = -1
for A, C, E, J, y in D["flats"]:
    h = round((y - B) * 10)
    height[(h + 8) // 36][idx(A, C, E, J)] = h
for x0, y0, z0, x1, y1, z1, r in D["ramps"]:
    u = np.clip(
        ((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0.0, 1.0
    )
    mask = (X - x0 - u * (x1 - x0)) ** 2 + (Z - z0 - u * (z1 - z0)) ** 2 <= r**2
    mask &= (
        (X >= min(x0, x1) - (0.0001 if abs(x0 - x1) > 0.01 else r))
        & (X <= max(x0, x1) + (0.0001 if abs(x0 - x1) > 0.01 else r))
        & (Z >= min(z0, z1) - (0.0001 if abs(z0 - z1) > 0.01 else r))
        & (Z <= max(z0, z1) + (0.0001 if abs(z0 - z1) > 0.01 else r))
    )
    iz, ix = np.where(mask)
    h = np.rint((y0 - B + u[iz, ix] * (y1 - y0)) * 10).astype(int)
    height[(h + 8) // 36, iz, ix] = h
for xx, zz, w, l, y in D["rect"]:
    a, b = idx(xx - w / 2, zz - l / 2, xx + w / 2, zz + l / 2, 0.204)
    v = height[:, a, b]
    v[np.abs(v - (y - B) * 10) < 5.01] = -1
for xx, y, zz, r in D["round"]:
    r += 0.22
    if abs(y - B) > 0.75:
        continue
    area = idx(xx, zz, xx, zz, r)
    height[0][area][(X[area] - xx) ** 2 + (Z[area] - zz) ** 2 <= r * r] = -1
from clearance import clear_obstacles

clear_obstacles(height, x, z, B)
# Prefer the paved walks and the centres of corridors to lawns or tight corners.
paving = np.zeros((L, W), bool)
for A, C, E, J, _ in D["paths"]:
    paving[idx(A, C, E, J)] = True
paving |= np.abs(np.sqrt((X / 21.4) ** 2 + (Z / 17.4) ** 2) - 1) < 0.081
paving |= (X > 41) & (X < 93) & (Z > -46) & (Z < 28)
for A, C, E, J, _ in D["cut"]:
    paving[idx(A, C, E, J)] = True
cost = np.ones_like(height, dtype="float32")
cost[0][~paving] = 2.55
for i in range(N):
    cost[i] += np.maximum(0.0, 4.2 - distance_transform_edt(height[i] >= 0)) ** 2 * 0.18
loc = np.where(height >= 0)
count = len(loc[0])
ids = np.full(height.shape, -1, np.int32)
ids[loc] = np.arange(count)
source = []
target = []
weight = []
for dx, dz in [(1, 0), (0, 1), (1, 1), (1, -1)]:
    s, v, u = loc
    e = height[loc]
    for ds in (0, 1, -1):
        if ds != 0:
            sel = np.where(((s + ds) >= 0) & ((s + ds) < N) & (e % 36 >= 26) & (e % 36 <= 30))[0]
            a, j, i = s[sel], v[sel], u[sel]
        else:
            a, j, i = s, v, u
        to = height[a + ds, j + dz, i + dx]
        valid = (to >= 0) & (abs(height[a, j, i] - to) <= 1)
        if dx and dz:
            for xi, zi in [(dx, 0), (0, dz)]:
                left = height[a, j + zi, i + xi]
                right = height[a + ds, j + zi, i + xi]
                valid &= ((left >= 0) & (abs(left - to) <= 1)) | ((right >= 0) & (abs(right - to) <= 1))
        a, j, i = a[valid], j[valid], i[valid]
        source.append(ids[a, j, i])
        target.append(ids[a + ds, j + dz, i + dx])
        weight.append((cost[a, j, i] + cost[a + ds, j + dz, i + dx]) * 0.5 * math.hypot(dx, dz))
s, t, w = map(np.concatenate, (source, target, weight))
A = csr_matrix((w, (s, t)), shape=(count, count))
A = A + A.T
components, cc = connected_components(A)
largest = np.bincount(cc).argmax()
hz = height[loc]
xx = x[loc[2]]
zz = z[loc[1]]
print("Accessible grid points", sum(cc == largest), " / ", count, "  components", components)
height[tuple(p[cc != largest] for p in loc)] = -1


def snap(p):
    k, x1, y1, z1 = p
    dist = (xx - x1) ** 2 + (zz - z1) ** 2 + (hz - (y1 - B) * 10) ** 2 + (cc != largest) * 1.0e6
    i = dist.argmin()
    print(k, round(xx[i], 2), round(zz[i], 2), "offset", round(dist[i] ** 0.5, 3), flush=True)
    if dist[i] > 0.81:
        raise ValueError(str(p) + " unreachable")
    return i


lookup = {p[0]: p for p in D["places"]}
D["places"] = [
    lookup[k]
    for k in (
        "lake",
        "room",
        "landing",
        "books",
        "deck",
        "track",
        "club",
        "alley",
        "meal",
        "window",
        "design",
        "bike",
        "gate",
        "bridge",
        "pool",
        "gym",
    )
]
cells = [snap([key, a, b, c]) for key, _, a, b, c, *_ in D["places"]]
np.seterr(invalid="ignore")
out = [(height + 1).astype("uint8").tobytes()]
for j, seed in enumerate(cells):
    distances, via = dijkstra(A, indices=seed, return_predecessors=True)
    mask = via >= 0
    a, b = loc[2][via[mask]] - loc[2][mask], loc[1][via[mask]] - loc[1][mask]
    assert np.isfinite(distances[cells]).all()
    codes = np.zeros_like(height, dtype=np.uint8)
    codes[tuple(c[mask] for c in loc)] = 1 + (a + 1) + 3 * (b + 1)
    out.append(codes.tobytes())
buf = b"".join(out)
raw = struct.pack("<I", len(buf)) + zlib.compress(buf, 6)
Path("src/paths.dat").write_bytes(raw)
print("baked", len(buf), "->", len(raw))
Path("src/campus.json").write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8")
