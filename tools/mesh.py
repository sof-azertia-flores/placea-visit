"""Geometry authoring library. +Y is up, due north is -Z, one unit is one metre."""

from math import *
import random as R, struct, json, os
from array import array
from functools import lru_cache
from contextlib import contextmanager

rr = R.uniform
pick = R.choice
Y = (0, 1, 0)
Z = (0, 0, 1)
X = (1, 0, 0)


def add(p, q):
    return (p[0] + q[0], p[1] + q[1], p[2] + q[2])


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1], p[2] - q[2])


def mul(p, k):
    return (p[0] * k, p[1] * k, p[2] * k)


def cross(p, q):
    return (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])


def unit(p):
    return mul(p, 1 / max(1e-8, hypot(*p)))


def mix(a, b, k):
    return add(mul(a, 1 - k), mul(b, k))


@lru_cache(None)
def rgb(s):
    return tuple(int(s[i : i + 2], 16) / 255 for i in [0, 2, 4])


def col(c, f=1):
    return mul(rgb(c) if type(c) == str else c, f)


def tone(c):
    return col(c, rr(0.88, 1.06))


def ring(a):
    return (cos(a), 0, sin(a))


def rot(v):
    return (c * v[0] + s * v[2], v[1], c * v[2] - s * v[0])


def pt(v):
    return add(o, rot(v))


@contextmanager
def at(p, a=0):
    global o, c, s
    old = o, c, s
    o = pt(p)
    c, s = c * cos(a) - s * sin(a), s * cos(a) + c * sin(a)
    yield
    o, c, s = old


def setup(seed):
    global data, o, c, s, part, bounds
    R.seed(seed)
    data = {}
    part = "Site"
    o = (0, 0, 0)
    c = 1
    s = 0
    bounds = dict(
        rect=[],
        round=[],
        lamp=[],
        glow=[],
        rooms=[],
        flats=[],
        ramps=[],
        cut=[],
        places=[],
        items=[],
        paths=[],
        seats=[],
    )


def group(name):
    global part
    part = name


def block(x, z, w, l):
    x, y, z = pt((x, 0, z))
    bounds["rect"].append([x, z, abs(w * c) + abs(l * s), abs(l * c) + abs(w * s), y])


def mark(kind, p, r=0):
    bounds[kind].append([*pt(p), r])


def surface(m):
    k = part + "__" + m
    if k not in data:
        data[k] = [array("f") for _ in range(4)] + [array("i")]
    return data[k]


def vertex(d, p, n, uv, color):
    d[0].extend(pt(p))
    d[1].extend(rot(n))
    d[2].extend(uv)
    d[3].extend(color)
    d[3].append(1.0)


def cells(d, i, j, k, l):
    d[4].extend([i, k, j, i, l, k])


def quad(v, C, m="plain", uv=None, n=None, grad=1):
    d = surface(m)
    j = len(d[0]) // 3
    if not n:
        n = unit(cross(sub(v[1], v[0]), sub(v[3], v[0])))
    if not uv:
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    color = col(C)
    for i, p in enumerate(v):
        vertex(d, p, n, uv[i], mul(color, grad) if i < 2 else color)
    cells(d, j, j + 1, j + 2, j + 3)


def box(p, sz, C, m="plain", k=1, grad=0.91):
    x, y, z = p
    w, h, l = sz
    a = w / 2
    b = h / 2
    t = l / 2
    vs = [
        (x - a, y - b, z + t),
        (x + a, y - b, z + t),
        (x + a, y + b, z + t),
        (x - a, y + b, z + t),
        (x - a, y - b, z - t),
        (x + a, y - b, z - t),
        (x + a, y + b, z - t),
        (x - a, y + b, z - t),
    ]
    for f, n, u, v, g in [
        ((0, 1, 2, 3), Z, w, h, grad),
        ((5, 4, 7, 6), (0, 0, -1), w, h, grad),
        ((1, 5, 6, 2), X, l, h, grad),
        ((4, 0, 3, 7), (-1, 0, 0), l, h, grad),
        ((3, 2, 6, 7), Y, w, l, 1),
        ((4, 5, 1, 0), (0, -1, 0), w, l, 1),
    ]:
        quad([vs[i] for i in f], C, m, [(0, v * k), (u * k, v * k), (u * k, 0), (0, 0)], n, g)


def top(p, w, l, C, m="plain", k=1):
    x, y, z = p
    w /= 2
    l /= 2
    quad(
        [(x - w, y, z + l), (x + w, y, z + l), (x + w, y, z - l), (x - w, y, z - l)],
        C,
        m,
        [(0, l * 2 * k), (w * 2 * k, l * 2 * k), (w * 2 * k, 0), (0, 0)],
        Y,
    )


def card(p, w, h, C, m="leaf", grad=0.72, slant=0):
    x, y, z = p
    w /= 2
    h /= 2
    quad(
        [(x - w, y - h, z), (x + w, y - h, z), (x + w, y + h, z + slant), (x - w, y + h, z + slant)],
        C,
        m,
        n=Y,
        grad=grad,
    )


def sign(p, w, h, i, flat=False, lit=False):
    x, y, z = p
    W = w * 0.5
    H = h * 0.5
    a = i % 4 * 0.25
    b = i // 4 / 16 if i < 32 else 0.5 + (i - 32) // 4 * 0.25
    q = 0.0625 if i < 32 else 0.25
    t = 0.0018
    v = (
        [(x - W, y - H, z), (x + W, y - H, z), (x + W, y + H, z), (x - W, y + H, z)]
        if not flat
        else [(x - W, y, z + H), (x + W, y, z + H), (x + W, y, z - H), (x - W, y, z - H)]
    )
    quad(
        v,
        "ffffff",
        "litprint" if lit else "print",
        [(a + t, b + q - t), (a + 0.25 - t, b + q - t), (a + 0.25 - t, b + t), (a + t, b + t)],
    )


def rod(p, q, r, C, R=None, m="plain", N=8, cap=True, grad=0.88):
    d = surface(m)
    di = sub(q, p)
    h = hypot(*di)
    axis = unit(di)
    u = unit(cross(X if abs(axis[0]) < 0.8 else Y, axis))
    v = cross(axis, u)
    if R == None:
        R = r
    base = len(d[0]) // 3
    for j in range(N + 1):
        a = tau * j / N
        n = add(mul(u, cos(a)), mul(v, sin(a)))
        normal = unit(add(n, mul(axis, (r - R) / max(h, 0.0001))))
        vertex(d, add(p, mul(n, r)), normal, (j / N, h * 0.32), col(C, grad))
        vertex(d, add(q, mul(n, R)), normal, (j / N, 0), col(C))
        i = base + j * 2
        if j:
            cells(d, i - 2, i, i + 1, i - 1)
    if cap:
        for i in range(1, N - 1):
            d[4].extend(
                [base, base + 2 * i, base + 2 * i + 2, base + 1, base + 2 * i + 3, base + 2 * i + 1]
            )


def cyl(p, h, r, C, R=None, m="plain", N=12):
    rod(p, add(p, (0, h, 0)), r, C, R, m, N)


def ball(p, sz, C, m="plain", N=10, L=6, jit=0, grad=0.72):
    d = surface(m)
    base = len(d[0]) // 3
    for i in range(L + 1):
        b = pi * (i / L - 0.5)
        cb = cos(b)
        sb = sin(b)
        for j in range(N):
            a = tau * j / N
            v = cos(a) * cb, sb, sin(a) * cb
            k = rr(1 - jit, 1 + jit) if jit else 1
            vertex(
                d,
                add(p, (v[0] * sz[0] * k, v[1] * sz[1] * k, v[2] * sz[2] * k)),
                v,
                (j / N, i / L),
                col(C, (grad + (1 - grad) * (sb * 0.5 + 0.5)) * k),
            )
            if i:
                l = base + i * N + j
                t = base + i * N + (j + 1) % N
                cells(d, l, t, t - N, l - N)


def ao(p, w, l, f=0.48):
    quad(
        [
            (p[0] + x * w, p[1], p[2] + z * l)
            for x, z in [(-0.5, 0.5), (0.5, 0.5), (0.5, -0.5), (-0.5, -0.5)]
        ],
        (f, f, f),
        "ao",
        n=Y,
    )


def export(name):
    total = 0
    with open("tools/" + name + ".bin", "wb") as f:
        for key, d in data.items():
            f.write(struct.pack("<i", len(key)) + key.encode())
            for a in d:
                f.write(struct.pack("<i", len(a) * 4) + a.tobytes())
            total += len(d[4]) // 3
    print(name, len(data), "batches", total, "triangles")
    if name == "campus":
        with open("src/campus.json", "w", encoding="utf-8") as f:
            json.dump(bounds, f, ensure_ascii=False)
