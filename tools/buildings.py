"""World-space architecture. All floors share the same origin as the outdoor paths."""

from inside import *
import mesh

F = 0.425
H = 3.6
cream = "fff0cc"
patina = "2e625e"
walnut = "90552e"
glass = "324e55"


def rect(x, z, w, l, y=0):
    p = pt((x - w / 2, y, z - l / 2))
    q = pt((x + w / 2, y, z + l / 2))
    return [min(p[0], q[0]), min(p[2], q[2]), max(p[0], q[0]), max(p[2], q[2]), p[1]]


def area(name, x, z, w, l, y=0):
    mesh.bounds["rooms"].append(rect(x, z, w, l, y) + [name])


def floor(x, z, w, l, y=0):
    mesh.bounds["flats"].append(rect(x, z, w, l, y))


def dest(key, name, x, z, angle=0, pitch=-0.1):
    mesh.bounds["places"].append([key, name, *pt((x, 0, z)), atan2(mesh.s, mesh.c) + angle, pitch])


def info(key, x, z, r=1.65):
    mesh.bounds["items"].append([key, *pt((x, 0, z)), r])


def sitting(x, z, ang=0):
    mesh.bounds["seats"].append([*pt((x, 0, z)), atan2(mesh.s, mesh.c) + ang])


def art(p, w, h, i, flat=False, lit=False):
    x, y, z = p
    W = w * 0.5
    L = h * 0.5
    a = i % 4 * 0.25 if i < 64 else i % 8 * 0.125
    b = i // 4 * 96 / 2048 if i < 64 else 0.75 + (i - 64) // 8 * 0.125
    u = 0.25 if i < 64 else 0.125
    v = 96 / 2048 if i < 64 else 0.125
    t = 0.00135
    pts = (
        [(x - W, y - L, z), (x + W, y - L, z), (x + W, y + L, z), (x - W, y + L, z)]
        if not flat
        else [(x - W, y, z + L), (x + W, y, z + L), (x + W, y, z - L), (x - W, y, z - L)]
    )
    quad(
        pts,
        "ffffff",
        "litlabel" if lit else "label",
        [(a + t, b + v - t), (a + u - t, b + v - t), (a + u - t, b + t), (a + t, b + t)],
    )


def stripe(x, y, z, w, h, i):
    p = (x, y, z)
    with at(p, pi):
        art((0, 0, 0), w, h, i, lit=True)


def poster(x, y, z, w, i, rot=0):
    with at((x, y, z), rot):
        box((0, 0, 0), (w + 0.1, w + 0.1, 0.04), walnut)
        art((0, 0, 0.028), w, w, i)


def glow(p, r):
    mark("glow", p, r)


def pendant(x, z, h=2.74, r=0.236):
    cyl((x, h, z), H - h - 0.17, 0.012, iron, N=6)
    cyl((x, h - 0.17, z), 0.196, r, patina, 0.084, N=12)
    cyl((x, h - 0.184, z), 0.017, r * 0.96, "ffedbb", m="light")
    ball((x, h - 0.204, z), (0.06, 0.073, 0.06), "ffedbc", "light", 7, 4)
    glow((x, h - 0.254, z), r * 2.45)


def barrier(x, z, w, l, color, h=3.43, m="wall"):
    box((x, h / 2, z), (w, h, l), color, m, 0.46)
    block(x, z, w, l)


def trimrail(p, q, height=1.0, C=iron):
    rod(add(p, (0, height, 0)), add(q, (0, height, 0)), 0.043, walnut, N=7)
    rod(add(p, (0, 0.175, 0)), add(q, (0, 0.175, 0)), 0.027, C, N=5)
    count = ceil(hypot(*sub(p, q)) / 0.236)
    for i in range(count + 1):
        t = mix(p, q, i / count)
        cyl(t, height, 0.016 if i % 5 else 0.03, C, N=5)


def arch(x, z, w, h=2.65):
    for i in [-1, 1]:
        box((x + i * w / 2, h * 0.5, z), (0.113, h, 0.22), patina)
        box((x + i * w / 2, 0.51, z), (0.151, 1.02, 0.252), walnut)
    box((x, h, z), (w + 0.12, 0.124, 0.22), patina)


def sash(x, z, w, C, bay=3.1, open_air=False):
    # Full-height window bays with stone jambs. Wall normal is +Z.
    count = max(1, round(w / bay))
    box((x, 0.366, z), (w, 0.732, 0.21), C, "brick", 0.4)
    box((x, 0.74, z), (w, 0.073, 0.39), cream, "wood", 0.9)
    box((x, 3.255, z), (w, 0.321, 0.221), C, "brick", 0.43)
    box((x, 2.61, z), (w, 0.053, 0.086), glass)
    box((x, 0.827, z), (w, 0.056, 0.074), glass)
    block(x, z, w, 0.22)
    for j in range(count + 1):
        u = x - w * 0.5 + j * w / count
        box((u, 1.915, z), (0.203, 2.393, 0.24), cream)
        if j < count:
            box((u + 0.5 * w / count, 1.91, z), (0.049, 2.392, 0.067), glass)
            if not open_air:
                for s1 in [-1, 1]:
                    box((u + w / count * (0.5 + s1 * 0.439), 1.922, z), (0.048, 2.391, 0.085), glass)


def landing_stair(j, top, extra, name, C):
    # incoming and outgoing flights. Continuous foot plane spans the treads.
    group(name + "Steps" + str(j))
    floor(-2.8, 2.1, 5.6, 4.2)
    box((-2.8, -0.089, 2.1), (5.6, 0.178, 4.2), "cfbfa1", "tile", 0.48)
    if j == 0:
        for x in [-4.91, -0.7]:
            barrier(x, 0, 1.4, 0.244, C)
            box((x, 1.556, -0.188), (0.15, 0.96, 0.17), "ffdf9b", "light")
            glow((x, 1.56, -0.33), 0.72)
        arch(-2.8, 0, 2.8)
        box((-2.8, 3.02, 0), (3.16, 0.772, 0.225), C)
        box((-2.8, 3.27, -0.912), (6.05, 0.196, 2.62), cream)
        box((-2.8, 3.13, -0.924), (6.17, 0.102, 2.71), patina)
        for i in [-1, 1]:
            box((-2.8 + i * 2.76, 1.554, -1.4), (0.178, 3.106, 0.213), patina)
        mat_color = "a84334" if name == "Residence" else "316862"
        topmat = (-2.8, 0.009, 1.122)
        globals()["top"](topmat, 3.36, 1.736, mat_color)
    else:
        sash(-2.8, 0, 5.6, C)
    # Partition runs along the whole stair, except for the opening to this floor.
    for v, w in [(0.604, 1.21), (7.84, 9.12)]:
        barrier(0, v, 0.225, w, "efe7d5")
        box((0, 0.507, v), (0.262, 1.01, w), "70a59b")
    box((0, 3.013, 2.245), (0.252, 0.82, 2.09), ivory)
    with at((0, 0, 2.242), pi / 2):
        arch(0, 0, 2.07)
    if name == "Third" and j == 1:
        # Upper doorway through the outside stair wall leads to the covered bridge.
        for center in [0.47, 3.73]:
            barrier(-5.6, center, 0.21, 0.94, C)
        box((-5.6, 3.014, 2.1), (0.209, 0.829, 2.363), C)
        with at((-5.6, 0, 2.1), pi * 0.5):
            arch(0, 0, 2.3)
    else:
        barrier(-5.6, 2.1, 0.204, 4.2, C)
    with at((-5.47, 1.768, 2.03), pi / 2):
        if name == "Third" and j == 1:
            art((0, 1.231, 0.018), 2.01, 0.42, 19, lit=True)
        else:
            art((0, 0, 0), 1.42, 0.69, 12 + j, lit=True)
    with at((-0.156, 0, 2.244), -pi / 2):
        art((0, 2.983, 0), 2.02, 0.449, room_tag(name, j), lit=True)
    with at((-5.48, 0, 0)):
        if name != "Third" or j != 1:
            box((0, 0.53, 2.1), (0.076, 1.06, 4.13), "679686", "wall")
    pendant(-2.73, 2.11, 3.103, 0.29)
    # Never place the ground below the lower flight on the walk graph.
    if j == 0:
        barrier(-1.462, 4.196, 2.62, 0.118, "e2d4b8", 1.35)
        stripe(-1.465, 1.0, 4.123, 1.84, 0.426, 22 if name == "Residence" else 17)
        pot(-0.66, 0.004, 3.851, 0.57)
        if name == "Residence":
            chair(-1.772, 3.684, pi, "8a664a")
    if j > 0:
        stripe(-1.485, 3.005, 4.058, 1.322, 0.338, 21)
        box((-1.47, 2.995, 4.156), (1.42, 0.409, 0.06), patina)
    if j < top or extra:
        stripe(-4.135, 3.005, 4.058, 1.32, 0.338, 20)
        box((-4.135, 2.995, 4.156), (1.42, 0.409, 0.06), patina)
        for x in [-5.6, 0]:
            if x < 0:
                barrier(x, 7.382, 0.204, 6.4, C)
        length = 4.56 if extra and j == top else 2.603
        with at((0, 1.8, 0)):
            floor(-2.8, 7.8 + length / 2, 5.41, length)
            box((-2.8, -0.084, 7.8 + length / 2), (5.593, 0.168, length), "d9c9ad", "tile", 0.52)
            if not (j == top and extra):
                sash(-2.8, 10.4, 5.6, C)
                if j == 0:
                    box((-2.8, -0.9, 10.4), (5.62, 1.8, 0.208), C, "brick", 0.41)
                with at((-2.8, 0, 10.4), pi):
                    art((0, 0.51, 0.125), 1.324, 0.319, 12 + j, lit=True)
                pot(-5.0, 0.02, 9.893, 0.471)
                pendant(-2.74, 9.1, 3.084, 0.3)
        flights = 1 if j == top and extra else 2
        for i in range(flights):
            a, b = (-5.4, -2.99) if not i else (-2.61, -0.214)
            x = (a + b) * 0.5
            z0, z1 = (4.2, 7.8) if i == 0 else (7.8, 4.2)
            y0 = 1.8 * i
            mesh.bounds["ramps"].append([*pt((x, y0, z0)), *pt((x, y0 + 1.8, z1)), (b - a) * 0.5 - 0.08])
            for k in range(12):
                t = z0 + (z1 - z0) * (k + 0.5) / 12
                h = y0 + (k + 1) * 0.15
                box((x, h - 0.129, t), (2.613, 0.258, 0.304), "d8c6a9", "stone", 0.42)
                box((x, h + 0.002, t - 0.119 * (1 - 2 * i)), (2.585, 0.007, 0.03), walnut)
            for side in [-1, 1]:
                off = x + side * 1.22
                trimrail((off, y0, z0), (off, y0 + 1.8, z1), 0.971, patina)
    if j == top:
        if extra:
            box((-2.8, 3.508, 1.609), (5.721, 0.21, 3.317), ivory)
            box((-2.8, 4.897, 7.484), (5.72, 0.224, 9.86), "d4bd95")
            box((-2.8, 4.12, 3.194), (5.72, 1.601, 0.217), C)
            box((-1.165, 4.704, 11.612), (0.394, 0.097, 0.477), "706555")
            box((-1.165, 4.621, 11.612), (0.284, 0.088, 0.298), "99918e")
            for x in [-5.6, 0]:
                box((x, 4.06, 7.744), (0.214, 1.708, 9.19), C)
            with at((0, 1.8, 0)):
                box((-2.8, 1.539, 12.34), (5.646, 3.073, 0.199), "efe4cc")
                box((-2.8, 0.508, 12.223), (5.629, 1.015, 0.08), "7dafa1")
                block(-2.8, 12.342, 5.65, 0.2)
                for x in [-5.6, 0]:
                    block(x, 10.026, 0.225, 4.812)
                box((-5.6, 0, 11.335), (0.227, 3.58, 2.017), C)
                trimrail((-2.834, 0, 7.85), (-0.147, 0, 7.85), 1.0, patina)
                block(-1.43, 7.845, 2.841, 0.103)
                with at((-3.688, 0, 6.426)):
                    landing()
                area("八号楼 · 六楼半", -2.8, 10.0, 5.6, 4.9)
                dest("landing", "六楼半", -2.669, 8.51, pi, -0.271)
                info("lamp", -2.45, 11.37, 1.5)
                mesh.bounds["ceiling"] = pt((-2.876, 2.739, 10.43))
                cyl((-2.876, 2.821, 10.43), 0.14, 0.223, "806a47")
                cyl((-2.876, 2.793, 10.43), 0.03, 0.201, "ffefc3", 0.202, m="light")
        else:
            barrier(-4.17, 4.19, 2.78, 0.22, "ebd9be")
            poster(-4.153, 1.668, 4.056, 1.468, 71, pi)
            box((-5.6, 1.71, 7.32), (0.207, 3.432, 6.34), C)
            box((-2.8, 3.507, 5.234), (5.736, 0.18, 10.54), ivory)
            box((-2.8, 2.51, 10.4), (5.59, 1.843, 0.212), C)
    area(title[name] + " · " + str(j + 1) + "楼楼梯间", -2.8, 5.2, 5.63, 10.4)


def room_tag(name, j):
    return {
        "Residence": [31, 8, 8, 8, 7, 8],
        "Library": [59, 27, 24, 26, 25],
        "Dining": [5, 29],
        "Studio": [56, 56, 28, 52, 56],
        "Club": [31, 30],
        "Third": [40, 41],
        "Fourth": [42, 56],
    }[name][j]


title = {
    "Residence": "八号楼",
    "Library": "图书馆",
    "Dining": "二食堂",
    "Studio": "设计学院",
    "Club": "大学生活动中心",
    "Third": "三号教学楼",
    "Fourth": "四号教学楼",
}


def shell(name, x, z, a, w, l, levels, i, room):
    with at((x, F, z), a):
        C = ["bd7358", "d39868", "cf835f", "b86736", "bcb9af", "deac7b"][i] if i < 6 else "ce855b"
        mesh.bounds["cut"].append(rect((w - 5.6) / 2, l * 0.5, w + 5.6, l))
        # The recess behind the windowed half landings has a stone base.
        group(name + "Shell")
        # Masonry closes the stairwell end behind the window on each half landing.
        if name == "Residence":
            for j in range(5):
                box((-2.8, 5.306 + j * H, 10.393), (5.59, 0.213, 0.236), C)
        for j in range(levels):
            box((-5.598, j * H + 3.504, 5.19), (0.219, 0.202, 10.42), cream)
            box((-0.004, j * H + 3.504, 6.17), (0.223, 0.2, 12.354), ivory)
        box((-2.796, 0.859, (l + 10.412) / 2), (5.59, 1.713, max(0.05, l - 10.405)), C, "brick", 0.41)
        for k in range(levels):
            with at((0, k * H, 0)):
                landing_stair(k, levels - 1, name == "Residence", name, C)
                group(name + "Exterior")
                floor(w / 2, l / 2, w, l)
                box((w / 2, -0.095, l / 2), (w, 0.19, l), "dbc7a9", "tile", 0.48)
                if k == levels - 1 and name != "Library":
                    box((w / 2, H - 0.1, l / 2), (w + 0.41, 0.2, l + 0.39), cream)
                if l > 12.41:
                    barrier(0, (l + 12.4) * 0.5, 0.225, l - 12.4, ivory)
                for zz in [0, l]:
                    if name == "Library" and k == 4 and zz == 0:
                        continue
                    sash(w / 2, zz, w, C)
                if name == "Fourth" and k == 1:
                    with at((w, 0, 2.1), -pi * 0.5):
                        for mn, mx in [(0.0, 0.94), (3.26, l)]:
                            sash((mn + mx) * 0.5 - 2.1, 0, mx - mn, C)
                        arch(0, 0, 2.3)
                        box((0, 3.014, 0), (2.371, 0.831, 0.221), cream)
                        art((0, 3.013, 0.127), 2.0, 0.446, 18, lit=True)
                elif name != "Library" or k != 4:
                    with at((w, 0, l / 2), pi * 0.5):
                        sash(0, 0, l, C)
                if name != "Library" or k != 4:
                    box(((w - 5.6) / 2, H - 0.137, 0), (w + 6.21, 0.271, 0.54), cream)
                box((w / 2, H - 0.137, l), (w + 0.31, 0.271, 0.453), cream)
                if name != "Library" or k != 4:
                    box((w, H - 0.137, l / 2), (0.43, 0.27, l), cream)
                if name == "Residence":
                    for u in [1.38, 4.55, 7.57, 10.57, 13.68]:
                        box((u, 0.46, -0.358), (2.743, 0.138, 0.729), ivory)
                        trimrail((u - 1.24, 0.52, -0.645), (u + 1.24, 0.52, -0.645), 0.786)
                        if k != 4:
                            box(
                                (u, 0.916, -0.677),
                                (0.671, 0.79, 0.047),
                                pick(["cc835c", "6a988f", "e2c378"]),
                            )
                group(name + "Room" + str(k))
                area(title[name] + " · " + str(k + 1) + "楼", w / 2, l / 2, w, l)
                room(k, w, l)
        group(name + "Exterior")
        stripe(-2.8, 3.276, -2.321, 4.988, 0.81, i)
        if name == "Studio":
            for j in range(223):
                u = rr(-5.4, w - 0.15)
                h = rr(0.49, 17.46)
                if u < 0 and h < 4:
                    continue
                if h > 9.0 + 6.48 * sin(u * 1.71) and rr(0, 1) < 0.84:
                    continue
                card(
                    (u, h, rr(-0.414, -0.23)),
                    rr(0.68, 2.351),
                    rr(1.3, 3.219),
                    pick(greens),
                    "leaf",
                    0.68,
                )
        if name == "Dining":
            with at((12.59, 0, -0.232), pi):
                box((0, 1.502, 0.02), (3.12, 2.92, 0.24), "80422b")
                # Deep tiled wall, brass cellar hatch and a row of countertop steamers.
                box((0, 1.47, 0.146), (2.843, 1.76, 0.073), "d49b69", "tile", 1.26)
                box((0, 0.611, 0.322), (3.021, 0.87, 0.461), "3f807b", "tile")
                for u in [-1.442, 1.442]:
                    box((u, 1.482, 0.36), (0.113, 1.902, 0.475), walnut, "wood")
                    for v in [1.167, 2.024]:
                        box((u, v, 0.604), (0.143, 0.061, 0.033), gold)
                    rod((u, 2.17, 0.356), (u, 2.67, 1.02), 0.041, patina)
                box((0, 1.0, 0.553), (3.239, 0.115, 1.08), "9f632c", "wood")
                box((0, 1.073, 0.553), (3.289, 0.035, 1.12), "fbe7be", "stone")
                box((0, 2.679, 0.553), (3.362, 0.119, 1.14), patina)
                box((0, 2.152, 0.383), (2.714, 0.063, 0.202), ivory, "light")
                box((0, 2.442, 1.06), (3.189, 0.526, 0.053), walnut)
                art((0, 2.446, 1.091), 3.18, 0.507, 44, lit=True)
                art((0, 1.814, 0.196), 1.841, 0.311, 57, lit=True)
                for side in [-1, 1]:
                    u = side * 1.154
                    cyl((u, 1.921, 0.583), 0.242, 0.009, iron, N=6)
                    cyl((u, 1.875, 0.583), 0.105, 0.044, gold)
                    ball((u, 1.847, 0.583), (0.077, 0.097, 0.077), cream, "light", 8, 6)
                    glow((u, 1.819, 0.676), 0.589)
                    # Spare enamel cups, stacked up by the jamb.
                    for j in range(5):
                        y = 1.123 + j * 0.063
                        cyl((u, y, 0.461), 0.077, 0.1, ivory, 0.137)
                        cyl((u, y + 0.061, 0.461), 0.014, 0.139, patina)
                for j in range(3):
                    x = (j - 1) * 0.691
                    for t in range(2):
                        y = 1.093 + t * 0.109
                        cyl((x, y, 0.708), 0.112, 0.317, "d69952", 0.319, N=24)
                        for v in [0.008, 0.084]:
                            cyl((x, y + v, 0.708), 0.014, 0.321, "995730", N=24)
                    cyl((x, 1.312, 0.708), 0.012, 0.289, "835130", N=24)
                    for k in range(8):
                        u = x + 0.191 * cos(k * tau / 7) if k != 7 else x
                        v = 0.712 + 0.191 * sin(k * tau / 7) if k != 7 else 0.712
                        if j == 2:
                            ball((u, 1.381, v), (0.062, 0.076, 0.067), "b0602b", N=8, L=5)
                            ball((u + 0.022, 1.43, v + 0.031), (0.01, 0.011, 0.013), "fac47d", N=6, L=4)
                        else:
                            ball((u, 1.36, v), (0.077, 0.061, 0.076), "fff0c6", N=10, L=6)
                            for n in range(6):
                                a = n * pi / 3.0
                                rod(
                                    (u + 0.054 * cos(a), 1.389, v + 0.054 * sin(a)),
                                    (u, 1.425, v),
                                    0.009,
                                    "e5cda7",
                                    N=4,
                                )
                            ball((u, 1.423, v), (0.018, 0.009, 0.018), "fff4cf", N=6, L=4)
                for j in range(3):
                    box((-1.186, 1.11 + j * 0.033, 0.857), (0.253, 0.027, 0.306), "cf945b", "wood")
                box((1.191, 1.254, 0.888), (0.234, 0.318, 0.095), patina)
                art((1.191, 1.256, 0.942), 0.212, 0.251, 67)
                glow((0, 2.116, 0.514), 1.338)
                mark("lamp", (0, 1.982, 0.991), 0.591)
                box((1.16, 0.814, 1.123), (0.19, 0.229, 0.15), "f56525")
                box((1.16, 0.824, 1.201), (0.161, 0.081, 0.018), ivory)
                block(0, 0.585, 3.251, 1.246)
        if name in ["Club", "Dining", "Third", "Fourth"]:
            roof((w - 5.6) * 0.5, levels * H, l * 0.5, w + 5.6, l, 2.07)
