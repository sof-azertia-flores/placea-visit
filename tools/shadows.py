"""A small baked ground shadow mask for the WebGL software-renderer fallback."""

from PIL import Image, ImageDraw, ImageFilter
import struct, numpy as np

n = 2048
images = [Image.new("L", (n, n), 0) for i in range(3)]
with open("tools/campus.bin", "rb") as f:

    def read():
        size = f.read(4)
        if not size:
            return b""
        return f.read(struct.unpack("<i", size)[0])

    while tag := read().decode():
        p = np.frombuffer(read(), dtype="f4").reshape(-1, 3)
        read()
        read()
        read()
        tri = np.frombuffer(read(), dtype="i4").reshape(-1, 3)
        if tag.startswith("Skyline") or tag.split("__")[1] in [
            "leaf",
            "willow",
            "ao",
            "lawn",
            "stone",
            "grass",
            "petals",
            "ripples",
        ]:
            continue
        tri = tri[p[tri, 1].max(axis=1) > 0.51]
        for im, (x, y, z) in zip(images, [(0.144, 0.294, -1), (0.205, 0.283, -1), (0.41, 0.887, -0.54)]):
            v = p[:, [0, 2]] - (p[:, 1:2] - 0.4) * np.array([[x / y, z / y]])
            v = (v / 72 + 0.5) * n
            a = v[tri]
            keep = (np.min(a, axis=1) < n).all(axis=1) & (np.max(a, axis=1) > 0).all(axis=1)
            d = ImageDraw.Draw(im)
            for tr in a[keep]:
                d.polygon(tr.flatten().tolist(), fill=242)
Image.merge("RGB", [im.filter(ImageFilter.GaussianBlur(1.15)) for im in images]).save("art/shadow.png")
