"""Check free walking and every auto-walk direction in the exported grid.

Run from the project root with 'python tools/check_walk.py'. Only the two
runtime data files are needed. No model generation or GPU is required.
"""

import json
import struct
import zlib
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

W, DEPTH, FLOORS = 780, 662, 6
PLANE = W * DEPTH
FIELD = PLANE * FLOORS
BASE = 0.425
PATH_LIMIT = 2400  # src/main.gd: trace_path()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_walk():
    places = json.loads(Path("src/campus.json").read_text(encoding="utf-8"))["places"]
    data = Path("src/paths.dat").read_bytes()
    layers = np.frombuffer(zlib.decompress(data[4:]), np.uint8).reshape(1 + len(places), FIELD)
    require(struct.unpack("<I", data[:4])[0] == layers.nbytes, "Unexpected data size")
    height = layers[0].astype(np.int32) - 1
    cells = np.flatnonzero(height >= 0).astype(np.int32)
    count = len(cells)
    index = np.arange(count, dtype=np.int32)
    row_of = np.full(FIELD, -1, dtype=np.int32)
    row_of[cells] = index
    feet = height[cells]
    require(np.array_equal((feet + 8) // 36, cells // PLANE), "Incorrect floor assignment")

    def neighbor(dx, dz):
        # Mirror cell_at(). A ramp may cross an array layer mid-flight.
        x = cells % W + dx
        z = cells % PLANE // W + dz
        in_bounds = (x >= 0) & (x < W) & (z >= 0) & (z < DEPTH)
        target = np.full(count, -1, dtype=np.int32)
        for offset in (0, PLANE, -PLANE):
            candidate = cells + dx + W * dz + offset
            valid = np.flatnonzero(in_bounds & (candidate >= 0) & (candidate < FIELD))
            other = height[candidate[valid]]
            match = valid[(other >= 0) & (np.abs(other - feet[valid]) <= 1)]
            require(np.all(target[match] == -1), "Ambiguous step between floors")
            target[match] = row_of[candidate[match]]
        return target

    # Manual movement resolves one axis at a time. No diagonal shortcuts
    # should be needed to reach any section, including stairs or bridges.
    edges = []
    for dx, dz in [(1, 0), (0, 1)]:
        target = neighbor(dx, dz)
        mask = target >= 0
        edges.append(np.stack((index[mask], target[mask])))
    source, target = np.hstack(edges)
    graph = coo_matrix((np.ones(len(source), np.uint8), (source, target)), shape=(count, count))
    pieces = connected_components(graph, directed=False, return_labels=False)
    require(pieces == 1, f"Manual walking has {pieces} disconnected regions")
    print(f"Manual walking connects all {count} accessible cells")

    for directions, (name, _, x, y, z, *_) in zip(layers[1:], places):
        code = directions[cells].astype(np.int32) - 1
        require(np.all((code <= 8) & (code != 4)), f"{name}: invalid direction")
        ends = np.flatnonzero(code < 0)
        require(len(ends) == 1, f"{name}: found {len(ends)} endpoints")
        end = ends[0]
        i = cells[end]
        offset = (i % W * 0.2 - 50 - x, BASE + 0.1 * feet[end] - y, i % PLANE // W * 0.2 - 54 - z)
        require(np.linalg.norm(offset) < 0.2, f"{name}: endpoint misses the place")
        code[end] = 4  # Keep the endpoint fixed while following the entire field.
        jump = neighbor(code % 3 - 1, code // 3 - 1)
        require(np.all(jump >= 0), f"{name}: path leaves the walk surface")
        length = (jump != index).astype(np.int32)
        # Double the number of steps followed in each pass. A successful
        # field converges at one endpoint in at most PATH_LIMIT points.
        for _ in range(PATH_LIMIT.bit_length()):
            length += length[jump]
            jump = jump[jump]
            if np.all(jump == end):
                break
        require(np.all(jump == end), f"{name}: cyclic or excessively long path")
        longest = int(length.max()) + 1
        require(longest <= PATH_LIMIT, f"{name}: path needs {longest} points")
        print(f"{name}: at most {longest} points")
    print(f"Verified {count * len(places)} start and destination combinations")


if __name__ == "__main__":
    check_walk()
