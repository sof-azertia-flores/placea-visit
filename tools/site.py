"""Expanded public grounds, track and field, stands, orienteering markers and paths."""

from rooms import *
from sport import sports_rooms, alley
from teaching import linked_halls
from garden import garden


def road(x, z, w, l, y=0.407):
    top((x, y, z), w, l, "d1ba97", "stone", 0.421)
    mesh.bounds["paths"].append(rect(x, z, w, l))


def arc_line(x, z, r, a, b, w=0.077, N=46, y=0.089):
    for i in range(N):
        P = []
        for j, d in [(0, 0), (0, w), (1, w), (1, 0)]:
            u = a + (b - a) * (i + j) / N
            P.append((x + cos(u) * (r + d), y, z + sin(u) * (r + d)))
        quad(P, white, n=Y)


def goal(side):
    with at((0, 0, side * 19.0), pi if side < 0 else 0.0):
        for j in [-1, 1]:
            cyl((j * 3.15, 0.085, 0), 2.273, 0.06, white, N=7)
            rod((j * 3.15, 2.35, 0), (j * 3.15, 0.081, 1.683), 0.043, ivory, N=6)
        rod((-3.15, 2.33, 0), (3.15, 2.33, 0), 0.065, white)
        for t in range(25):
            u = -3.15 + 0.2625 * t
            rod((u, 2.333, 0), (u, 0.084, 1.665), 0.009, white, N=3, cap=False)
        for t in range(13):
            v = 2.333 - 2.249 * t / 12
            z = 1.665 * t / 12
            rod((-3.15, v, z), (3.15, v, z), 0.009, white, N=3, cap=False)
        block(0, 0.9, 6.29, 1.56)


def stadium():
    group("Oval")
    with at((65, G, -9)):
        # Tangents and two half circles, six individual polyurethane lanes.
        top((0, 0.032, 0), 48.48, 28.0, "bb543c", "wall", 0.43)
        for side in [-1, 1]:
            cyl((0, 0.015, 14 * side), 0.019, 24.235, "be5137", N=96)
            cyl((0, 0.034, 14 * side), 0.012, 18.065, "e7cdb1", N=96)
            cyl((0, 0.046, 14 * side), 0.014, 17.885, "649044", N=96)
            with at((0, 0, 14 * side), pi if side == -1 else 0):
                for j in range(7):
                    arc_line(0, 0, 18.108 + j, 0, pi, 0.064, 64, 0.074)
            for j in range(7):
                top(((18.135 + j) * side, 0.074, 0), 0.065, 28, white)
            for j in range(6):
                top(((18.59 + j) * side, 0.079, -8.363 + 0.63 * j), 0.856, 0.124, white)
                top(((18.59 + j) * side, 0.077, 7.6 - 0.317 * j), 0.859, 0.098, "f6c94f")
            for j in [-11.0, -5.0, 0.0, 5.0, 11.0]:
                for i in range(6):
                    with at(((18.62 + i) * side, 0.08, j), 0 if side > 0 else pi):
                        quad(
                            [(-0.111, 0, 0.18), (0, 0, -0.174), (0.111, 0, 0.18), (0, 0, 0.119)],
                            ivory,
                            n=Y,
                        )
            goal(side)
        top((0, 0.064, 0), 35.827, 31, "72ae57", "lawn", 0.145)
        for j in range(16):
            top(
                (0, 0.065, j * 2.531 - 18.982), 29.416, 2.534, ["77a951", "659c4d"][j % 2], "lawn", 0.147
            )
        for z in [-19.0, 0.0, 19.0]:
            top((0, 0.088, z), 27.32, 0.107, white)
        for x in [-13.66, 13.66]:
            top((x, 0.088, 0), 0.114, 38.0, white)
        arc_line(0, 0, 5.084, 0, tau, 0.092, 72)
        cyl((0, 0.087, 0), 0.009, 0.19, ivory)
        for side in [-1, 1]:
            with at((0, 0, 19 * side), pi if side > 0 else 0.0):
                for w, l in [(17.51, 6.891), (9.43, 2.824)]:
                    top((0, 0.089, l), w, 0.091, white)
                    for x in [-w * 0.5, w * 0.5]:
                        top((x, 0.089, l * 0.5), 0.099, l, white)
                arc_line(0, 4.23, 4.11, 0.697, pi - 0.697)
                cyl((0, 0.087, 4.23), 0.013, 0.167, white)
                for side1 in [-1, 1]:
                    cyl((13.749 * side1, 0.078, 0), 1.466, 0.018, gold, N=5)
                    quad(
                        [
                            (13.75 * side1, 1.26, 0),
                            (13.75 * side1, 1.548, 0),
                            (13.75 * side1 + 0.412, 1.532, 0.016),
                            (13.75 * side1 + 0.384, 1.29, 0.014),
                        ],
                        "e89a28",
                    )
        # Orienteering start banner, cones and track numbers.
        for j in range(6):
            with at((18.63 + j, 0.081, 10.12), pi):
                # Seven-segment lane numbering.
                for seg in ["bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg"][j]:
                    x, z, w, l = {
                        "a": (0, -0.34, 0.368, 0.073),
                        "b": (0.17, -0.17, 0.066, 0.346),
                        "c": (0.17, 0.17, 0.066, 0.346),
                        "d": (0, 0.34, 0.368, 0.073),
                        "e": (-0.17, 0.17, 0.066, 0.346),
                        "f": (-0.17, -0.17, 0.066, 0.346),
                        "g": (0, 0, 0.368, 0.067),
                    }[seg]
                    top((x, 0.011, z), w, l, white)
        top((21.16, 0.086, 10.76), 6.139, 0.135, white)
        for j in range(9):
            x = 24.68
            z = 10.52 - j * 1.945
            box((x, 0.093, z), (0.312, 0.079, 0.315), "c94825")
            cyl((x, 0.121, z), 0.439, 0.139, "ec5b2b", 0.026)
            cyl((x, 0.274, z), 0.089, 0.107, white, 0.075)
        for side in [-1, 1]:
            for j in [-1, 1]:
                with at((side * 21.56, 0, j * 26.63), side * pi / 2):
                    mark("round", (0, 0, 0), 0.23)
                    cyl((0, 0, 0), 12.73, 0.166, "6a8085", 0.084)
                    box((0, 12.647, 0), (3.981, 1.165, 0.202), iron)
                    for a in range(8):
                        for b in [0, 1]:
                            box(
                                (-1.674 + a * 0.48, 12.374 + 0.524 * b, -0.147),
                                (0.39, 0.384, 0.117),
                                ivory,
                                "light",
                            )
                    glow((0, 12.642, -0.322), 3.1)
    group("EastStand")
    # East stand. A clear two-metre arcade runs under the roof all the way through.
    with at((90, F, -9), pi / 2):
        for j in range(8):
            h = 0.295 * (j + 1)
            v = 2.832 + j * 0.731
            box((0, 0.5 * h, v), (34.0, h, 0.733), "dbc098", "stone", 0.44)
            for i in range(49):
                if i % 12 in [0, 1, 11]:
                    continue
                x = (i - 24) * 0.693
                c = ["34787a", "3f818a", "3c6e78", "5a9591", "dee4cf", "e3dbbc", "eaac69", "cd7c4b"][j]
                box((x, h + 0.104, v), (0.643, 0.168, 0.452), c)
                box((x, h + 0.283, v + 0.204), (0.643, 0.389, 0.119), c)
        mesh.bounds["cut"].append(rect(0, 5.515, 34.19, 6.35))
        # Three stepped aisles. A separate continuous slope follows the front of each tread.
        for u in [-8.4, 0.0, 8.4]:
            mesh.bounds["ramps"].append([*pt((u, 0, 2.2)), *pt((u, 2.4, 8.2)), 0.789])
            for n in range(8):
                z = 2.297 + n * 0.732
                box((u, 0.295 * n + 0.073, z), (1.937, 0.145, 0.385), "c8ad8c", "stone")
                top((u, 0.295 * n + 0.148, z - 0.131), 1.681, 0.051, "ecd69e")
                for side in [-1, 1]:
                    if n % 2 == 1:
                        with at((0, 0.295 * (n + 1), 0)):
                            sitting(u + side * 1.384, 2.833 + 0.731 * n, 0.0)
            trimrail((u - 0.94, 2.37, 8.28), (u + 0.94, 2.37, 8.28), 1.0, patina)
        with at((0, 2.3, 0)):
            dest("track", "操场 · 东看台", -8.4, 8.0, -0.276, -0.152)
        for u in [-17.0, -10.0, -3.0, 4.0, 11.0, 17.0]:
            box((u, 3.41, 8.746), (0.334, 6.82, 0.383), ivory)
            rod((u, 4.28, 8.69), (u, 6.613, 1.54), 0.116, patina, N=6)
            box((u, 6.675, 4.416), (0.154, 0.24, 9.741), iron)
            block(u, 8.74, 0.442, 0.43)
            box((u, 6.218, 1.561), (1.3, 0.07, 0.158), ivory, "light")
        box((0, 6.952, 4.441), (36.41, 0.28, 10.52), "2b6469", "tile")
        for j in range(17):
            box((0, 6.809, -0.63 + j * 0.607), (36.41, 0.108, 0.076), "e3d0a9")
        box((0, 6.559, -0.826), (36.406, 0.953, 0.194), cream)
        stripe(0, 6.579, -0.94, 7.158, 0.836, 3)
        for u in [-14.0, 14.0]:
            stripe(u, 6.578, -0.941, 5.066, 0.79, 45)
        for side in [-1, 1]:
            for u in [4.5, 10.5, 14.36]:
                with at((side * u, 0, 2.414), pi):
                    art((0, 0.334, 0), 3.352, 0.383, 11, lit=True)
        # A borrowed folding table with the class roll, whistle and two soy milks.
        with at((-3.6, 0, 1.604), pi):
            table(0, 0, 2.76, 0.912)
            book((0, 0.819, 0.01), 67, 0.424)
            cup(0.969, 0.128, "fac467")
            cup(0.76, 0.103, "f9e4b9")
            rod((-0.698, 0.841, 0.21), (-0.58, 0.831, -0.106), 0.011, "da4731")
            sign((-0.81, 0.817, 0.051), 0.485, 0.373, 35, True)
            art((0, 0.578, 0.465), 2.23, 0.429, 11, lit=True)
    with at((0, F, 0)):
        area("东看台 · 定向越野", 94.0, -9, 10.16, 36.3)
        area("东操场 · 塑胶跑道", 65.0, -9.0, 49.62, 76.68)
        info("track", 90.99, -5.4, 2.369)


def pathsign(x, z, a, labels):
    with at((x, F, z), a):
        cyl((0, 0, 0), 2.681, 0.066, iron, N=7)
        mark("round", (0, 0, 0), 0.091)
        for i, t in enumerate(labels):
            box((0, 2.413 - i * 0.372, 0), (1.73, 0.334, 0.117), patina)
            art((0, 2.413 - i * 0.372, 0.062), 1.71, 0.33, t, lit=True)


def grounds():
    group("Paths")
    # Ring around the original water mesh. Do not draw grass over the lake.
    for x, z, w, l in [
        (-42.0, 0.0, 38.0, 123.0),
        (68.0, 0.0, 90.0, 123.0),
        (0.0, -40.75, 46.0, 41.5),
        (0.0, 40.75, 46.0, 41.5),
    ]:
        top((x, 0.338, z), w, l, "869d4d", "lawn", 0.23)
    # East-west, north-south paths connect directly to the existing promenade.
    paths = [
        (21.0, -31.0, 35.0, 3.871),
        (20.0, -39.87, 3.23, 19.0),
        (20.0, -49.3, 39.0, 2.875),
        (34.371, -32.4, 5.31, 4.321),
        (12.37, -31.312, 4.341, 5.63),
        (10.51, -24.35, 4.43, 15.55),
        (38.88, -24.12, 2.764, 19.2),
        (42.869, 45.787, 1.81, 8.28),
        (55.234, 45.27, 1.633, 8.587),
        (-22.67, -9.24, 4.99, 30.0),
        (-18.86, -22.278, 30.471, 4.541),
        (-29.642, -22.84, 11.44, 6.412),
        (-26.61, -23.419, 6.64, 5.14),
        (-25.12, 6.82, 2.43, 4.41),
        (28.0, -12.614, 19.0, 6.92),
        (36.371, 11.681, 6.86, 42.45),
        (35.218, 2.05, 18.55, 4.871),
        (34.714, 22.03, 22.312, 4.02),
        (49.22, 30.0, 30.83, 3.71),
        (62.61, 32.971, 11.272, 6.172),
        (42.854, 35.397, 1.676, 14.91),
        (49.01, 41.106, 13.871, 3.857),
        (55.183, 36.207, 1.738, 12.412),
        (28.47, 27.031, 22.245, 5.89),
        (65.0, 30.04, 54.44, 2.925),
        (90.86, -0.385, 3.061, 61.324),
        (31.49, -13.51, 10.86, 5.0),
        (-6.84, -24.46, 5.324, 6.563),
        (-23.0, 30.181, 4.35, 17.16),
        (-14.08, 37.73, 20.16, 3.179),
        (-5.232, 32.87, 2.513, 11.651),
    ]
    for i, (x, z, w, l) in enumerate(paths):
        road(x, z, w, l, 0.402 + i * 0.00063)
    mesh.bounds["paths"] += [rect(0, 22, 50, 4), rect(24.5, 6, 5.5, 44), rect(-23, 14, 6, 20)]
    pathsign(-19.78, -16.447, 0, [36, 37, 38])
    pathsign(28.19, 4.69, pi * 0.31, [38, 49, 50])
    pathsign(34.615, 19.849, pi, [51, 38, 48])
    pathsign(55.321, 33.42, pi, [39, 49])
    for x, z in [
        (-25.52, -18.6),
        (-30.28, -19.313),
        (-12.0, -24.76),
        (-18.22, -19.76),
        (-19.91, -6.3),
        (34.77, -8.688),
        (38.918, 5.776),
        (33.15, 15.43),
        (40.697, 25.91),
        (55.84, 29.27),
        (63.8, 28.48),
        (79.916, 28.716),
        (89.186, 26.95),
        (85.31, 19.333),
        (41.611, -17.464),
        (42.711, 38.633),
        (-25.332, 29.14),
    ]:
        lamp(x, z)
    for x, z, a in [
        (-30.631, -18.51, 0),
        (-10.744, -25.111, pi),
        (31.841, 12.176, pi * 0.5),
        (31.797, -3.01, pi * 0.5),
        (63.81, 34.546, 0),
        (76.81, 32.326, pi),
    ]:
        bench(x, z, a)
        with at((0, F, 0)):
            sitting(x, z, a)
    # Campus edge: walls, coping, external tree belts, avenues.
    group("Perimeter")
    # Ground extends beneath the distant tree belt and city silhouette.
    top((21.0, -0.515, 4.0), 480.0, 428.0, "768953", "lawn", 0.03)
    for x, z, w, l in [
        (21.0, -87.0, 260.0, 61.0),
        (-91.0, 12.0, 79.0, 146.0),
        (142.0, 12.0, 75.0, 146.0),
        (25.0, 113.0, 239.0, 67.0),
    ]:
        box((x, -0.799, z), (w, 1.974, l), "729360", "lawn", 0.069)

    for x, z, w, l in [
        (-49.31, 0, 0.37, 106.4),
        (103.63, 0, 0.37, 106.4),
        (27.09, -53.05, 153.22, 0.37),
        (-16.75, 53.05, 65.34, 0.37),
        (95.45, 53.05, 16.68, 0.37),
        (15.81, 64.803, 0.37, 23.641),
        (87.17, 64.803, 0.37, 23.641),
        (51.49, 76.624, 71.56, 0.37),
    ]:
        box((x, 1.547, z), (w, 2.46, l), "ac8167", "brick", 0.421)
        box((x, 2.789, z), (w + 0.14, 0.174, l + 0.14), ivory)
    for i in range(82):
        q = rr(-49, 103)
        for a in [-1, 1]:
            h = rr(2.4, 4.8)
            v = a * rr(56.5, 61)
            w, b, d = rr(3, 7), rr(2, 5), rr(3, 5)
            if q > 9.5 and q < 94.5 and a > 0:
                v += 25.0
            ball((q, h * 0.65, v), (w, b, d), pick(greens + warm[:3]), "canopy", 7, 4, 0.14)
    for j in range(8):
        tree(57.9 + j * 4.221, 55.35 + rr(0.25, 2.421), rr(3.146, 5.05), far=True, C=pick(warm + greens))
    for x in [61.0, 65.0, 70.0, 76.0]:
        blossom(x, 51.227, G, 1.09, pick(flower))
    for i in range(24):
        for a in [-52, 107]:
            tree(a, -51 + i * 4.44, rr(7, 13), far=True, C=pick(greens + warm))
    group("SportsGrove")
    for i in range(16):
        x = 41 + i * 3.64
        tree(x, rr(-51.71, -49.28), rr(5.8, 11.3), far=True, C=pick(greens + warm[:2]))
    for i in range(6):
        z = -41 + 7.97 * i
        if z < 0:
            tree(39.68, z, rr(7, 10), far=i % 2 == 0)
        tree(100.16, z, rr(5.6, 11), far=True)
    for x, z in [
        (40.77, 5.3),
        (40.268, 16.74),
        (41.144, 25.123),
        (47.81, 26.956),
        (54.31, 27.195),
        (75.442, 26.912),
        (81.17, 26.58),
        (87.473, 21.637),
        (92.71, 12.04),
        (91.67, -31.04),
        (87.416, -39.134),
        (82.145, -44.46),
        (47.461, -42.764),
        (79.512, 36.073),
    ]:
        tree(x, z, rr(6.6, 9.74), far=True, C=pick(greens + warm))
    group("Courtyards")
    for i in range(26):
        tree(rr(-45, 33), rr(-50, -44), rr(6.2, 10), far=True)
    for x, z in [
        (-43.0, -21.0),
        (-37.4, -17.746),
        (-33.4, -16.11),
        (-30.313, -9.844),
        (-37.28, -2.22),
        (-44.0, 5.0),
        (-42.203, 14.77),
        (-41.771, 23.38),
        (-36.72, 31.81),
        (-29.028, 32.637),
        (-23.18, 45.0),
        (-14.612, 33.11),
        (9.76, 32.141),
        (15.812, 37.341),
        (18.516, 45.72),
        (11.417, -22.783),
        (7.04, -29.176),
        (22.01, -34.011),
        (34.81, -33.542),
        (63.01, 30.36),
        (73.98, 29.72),
    ]:
        tree(x, z, rr(7.5, 10.1), far=True, C=pick(greens + warm))
    for j, (x, z, dx, dz) in enumerate(
        [
            (-43.0, -18.0, 1, 0),
            (-25.78, -16.0, 0, 1),
            (40.136, -10.0, 0, 1),
            (32.475, 5.0, 0, 1),
            (47.0, 27.6, 1, 0),
            (65.8, 33.78, 1, 0),
            (-20.0, -25.0, 1, 0),
            (-18.4, 31.4, 0, 1),
            (18.324, 31.0, 0, 1),
        ]
    ):
        for b in range(18):
            u = x + b * 0.69 * dx
            v = z + b * 0.69 * dz
            if j == 2 and abs(v - 2) < 3:
                continue
            clump((u, G + 0.312, v), rr(0.45, 0.873), pick(greens), False)
            if b % 2 == 0:
                blossom(u, v, G, 0.824, pick(flower))
    # Orientation box by the lake
    for x, z in [(-19.8, 6.17), (18.2, -10.21), (38.86, 21.07)]:
        cyl((x, G, z), 1.41, 0.044, walnut)
        box((x, 1.744, z), (0.279, 0.247, 0.294), "ed5c21")
        box((x, 1.736, z), (0.285, 0.094, 0.297), white)


def create():
    setup(214)
    lake_district()
    R.seed(224)
    grounds()
    stadium()
    sports_rooms()
    alley()
    build_all()
    linked_halls()
    garden(road)
    with at((0, F, 0)):
        dest("lake", "湖边长椅", -0.081, 19.63, 0.0, -0.062)
        dest("bike", "第十六条路", 4.0, 22.0, 1.57, -0.055)
        dest("gate", "八号楼下", 23.64, 24.842, -3.069, 0.164)
        dest("window", "夜宵窗口", 19.288, -12.853, 0.211, -0.19)
        info("window", 18.81, -15.119, 3.19)
        info("bike", -9, 25.0, 5.38)
        info("clock", -10, -24.796, 5.44)
        sitting(-2.13, 15.01, 0.154)
        sitting(20.53, 28.59)
        for a in [1.25, 2.83, 4.53, 5.35]:
            sitting(19.22 * sin(a), 15.22 * cos(a), a)
    export("campus")
    setup(68)
    swan()


if __name__ == "__main__":
    create()
