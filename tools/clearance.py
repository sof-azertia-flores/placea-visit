"""Bake headroom and solid obstacle clearance from the *rendered* triangles.

Rectangles mark big obstacles and walls. This extra pass catches angled tree
trunks, lamp posts, signs, planters and railings not aligned with the 20 cm grid.
Tests all occupied layers. Only an offline dependency, no run-time ray casting.
"""

import struct
import numpy as np


def triangles(filename):
    with open(filename, "rb") as f:

        def get():
            length = f.read(4)
            return f.read(struct.unpack("<I", length)[0]) if length else b""

        while tag := get().decode():
            v = np.frombuffer(get(), "<f4").reshape(-1, 3)
            get()
            get()
            get()
            i = np.frombuffer(get(), "<i4").reshape(-1, 3)
            part, material = tag.split("__")
            if part == "Skyline" or material in {
                "leaf",
                "willow",
                "ao",
                "lawn",
                "grass",
                "petals",
                "ripples",
                "pool",
            }:
                continue
            for k in range(0, len(i), 8192):
                yield material, v[i[k : k + 8192]]


def overlap(t, c, h):
    # Separating axes for a triangle and a box. Axial projections have already
    # been tested by the broad phase. Each edge supplies three further axes.
    t = t - c[:, None, :]

    def valid(axis):
        p = np.einsum("ntd,nd->nt", t, axis)
        radius = np.sum(np.abs(axis) * h, axis=1)
        return (p.max(axis=1) >= -radius) & (p.min(axis=1) <= radius)

    edges = t - np.roll(t, 1, axis=1)
    inside = valid(np.cross(edges[:, 0], edges[:, 1]))
    for i in range(3):
        for axis in np.eye(3, dtype="f4"):
            inside &= valid(np.cross(edges[:, i], axis))
    return inside


def clear_obstacles(height, x, z, base):
    before = np.count_nonzero(height >= 0)
    for material, tri in triangles("tools/campus.bin"):
        # Low bushy leaves may brush the legs, keep taller branches off the face.
        bot, top, r = (1.08, 1.85, 0.125) if material == "canopy" else (0.357, 1.852, 0.164)
        high = tri.max(axis=1)
        low = tri.min(axis=1)
        a = np.searchsorted(x, low[:, 0] - r)
        b = np.searchsorted(x, high[:, 0] + r, side="right")
        j = np.searchsorted(z, low[:, 2] - r)
        k = np.searchsorted(z, high[:, 2] + r, side="right")
        counts = (k - j) * (b - a) * (high[:, 1] >= base + bot)
        n = counts.sum()
        if not n:
            continue
        ids = np.repeat(np.arange(len(tri)), counts)
        offset = np.arange(n) - (np.cumsum(counts) - counts)[ids]
        ix = a[ids] + offset % (b - a)[ids]
        iz = j[ids] + offset // (b - a)[ids]
        half = np.array([r, (top - bot) / 2, r], "f4")
        for layer in height:
            h = layer[iz, ix]
            y = h * 0.1 + base
            hit = np.flatnonzero((h >= 0) & (high[ids, 1] >= y + bot) & (low[ids, 1] <= y + top))
            if not len(hit):
                continue
            centre = np.stack((x[ix[hit]], y[hit] + (top + bot) * 0.5, z[iz[hit]]), axis=1).astype("f4")
            hits = hit[overlap(tri[ids[hit]], centre, half)]
            layer[iz[hits], ix[hits]] = -1
    print("Mesh clearance removed", before - np.count_nonzero(height >= 0), "cells")
