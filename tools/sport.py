"""Sports halls on the two sides of the seventh campus walk."""

from rooms import *


def side_wall(length, color, door=False):
    if door:
        for i in [-1, 1]:
            d = (length - 2.54) * 0.5
            barrier((1.27 + d * 0.5) * i, 0, d, 0.2, color, 3.101, "tile")
        arch(0, 0, 2.546)
        box((0, 2.902, 0), (2.577, 0.479, 0.2), color)
    else:
        barrier(0, 0, length, 0.21, color, 1.055, "tile")
        for line in [1.081, 2.759]:
            box((0, line, 0), (length, 0.085, 0.26), cream)
        for i in range(7):
            box(((i - 3) * length / 6, 2.082, 0), (0.061, 2.082, 0.115), iron)
    for i in range(4):
        x = length * (i / 3 - 0.5)
        box((x, 2.582, 0), (0.21, 5.29, 0.25), ivory)
        box((x, 4.032, 0), (0.291, 0.099, 0.33), patina)
        if i < 3:
            box((x + length / 6.0, 3.947, 0), (0.067, 1.982, 0.102), iron)
    box((0, 3.125, 0), (length, 0.189, 0.24), cream)
    box((0, 5.025, 0), (length, 0.382, 0.226), color)


def pool():
    # Origin on centre of the short, north wall. 25 m of open water, three lanes.
    w = 10.6
    l = 30.0
    group("PoolRoom")
    box((0, -0.055, 15.0), (w, 0.11, l), cream)
    top((0, 0.015, 15.0), 10.46, 29.86, "9ccac5", "tile", 0.82)
    for side in [-1, 1]:
        with at((0, 0, 15 + 15 * side), pi if side == -1 else 0):
            side_wall(w, "6fa5a1")
            art((0, 3.128, 0.151), 3.61, 0.723, 10, lit=True)
            with at((0, 0, -0.2), pi):
                art((0, 2.424, 0), 2.712, 0.523, 62 if side == -1 else 10, lit=True)
                art((0, 1.821, 0), 1.876, 0.41, 53 if side == -1 else 55, lit=True)
                for u in [-2.36, 2.36]:
                    for j in range(28):
                        k = j * tau / 28
                        p = (u, 1.766, 0.017)
                        rod(
                            add(p, mul((cos(k), sin(k), 0), 0.349)),
                            add(p, mul((cos(k + tau / 28), sin(k + tau / 28), 0), 0.349)),
                            0.082,
                            "e75334" if j % 7 < 5 else ivory,
                            N=7,
                        )
        for j in range(5):
            with at((side * w * 0.5, 0, 3.6 if j == 0 else 10.05 + 5.7 * (j - 1)), side * pi / 2):
                side_wall(7.2 if j == 0 else 5.7, "6fa5a1", j == 0)
                if j == 0:
                    art((0, 2.976, 0.141), 2.912, 0.598, 10, lit=True)
                    top((0, 0.027, 0.115), 2.508, 0.971, "267a73")
                if j in [1, 4]:
                    with at((0, 0, -0.21), pi):
                        art((0, 2.144, 0), 2.159, 0.553, 54 if j == 1 else 55, lit=True)
        for j in range(10):
            z = 1.379 + j * 3.046
            box((2.911 * side, 4.772, z), (1.54, 0.083, 0.234), patina)
            box((2.911 * side, 4.699, z), (1.488, 0.057, 0.184), ivory, "light")
            for i in [-0.561, 0.561]:
                cyl((2.911 * side + i, 4.818, z), 0.321, 0.018, iron, N=5)
            glow((2.911 * side, 4.642, z), 0.621)
    with at((0, 0, 15.0), pi / 2):
        roof(0, 5.27, 0, 30.0, w, 1.938)
    for i in range(9):
        z = 1.0 + i * 3.488
        rod((-5.271, 4.264, z), (5.271, 4.264, z), 0.079, patina)
        for j in range(12):
            x = -5.274 + j * 0.879
            for u in [0.0, 0.879]:
                rod((x + u, 4.264, z), (x + 0.44, 5.181, z), 0.046, iron, N=5)
    box((0, 0.024, 15.0), (6.566, 0.096, 25.36), "f8e3bb", "tile")
    top((0, 0.078, 15.0), 6.3, 25.0, "2a9caf", "pool")
    block(0, 15.0, 6.571, 25.36)
    for x in [-1.05, 1.05]:
        for j in range(200):
            color = "e24d3d" if j < 33 or j >= 167 else "fec767" if j % 20 > 9 else "2889ab"
            rod(
                (x, 0.093, 2.5 + j * 0.125),
                (x, 0.093, 2.62 + j * 0.125),
                0.048,
                color if j % 5 else ivory,
                N=6,
            )
    for side in [-1, 1]:
        for j in range(80):
            v = 2.601 + j * 0.313
            box((3.364 * side, 0.029, v), (0.115, 0.013, 0.225), "466863")
        for v in [5.432, 23.94]:
            x = side * 3.452
            for a in [-1, 1]:
                k = v + 0.351 * a
                cyl((x, 0.017, k), 0.548, 0.034, cream)
                rod((x, 0.572, k), (side * 2.943, 0.572, k), 0.034, cream)
                cyl((side * 2.943, 0.08, k), 0.49, 0.034, cream)
            for h in [0.202, 0.41]:
                rod((side * 2.943, h, v + 0.352), (side * 2.943, h, v - 0.352), 0.022, cream)
            block(x, v, 0.485, 0.898)
        for k in range(3):
            z = 12.341 + k * 0.621
            box((side * 4.927, 0.463, z), (0.419, 0.923, 0.603), "4d8688")
            box((side * 4.69, 0.681, z), (0.059, 0.061, 0.192), ivory)
        block(side * 4.937, 12.962, 0.426, 1.86)
        for z in [8.266, 18.01, 28.54]:
            pot(side * 4.72, 0.017, z, 0.549)
            block(side * 4.72, z, 0.52, 0.54)
        for z in [5.81, 24.16]:
            if side == -1:
                continue
            rod((-5.261, 2.992, z), (5.261, 2.992, z), 0.009, ivory, N=5)
            for k in range(31):
                x = (k - 15) * 0.335
                quad(
                    [
                        (x - 0.151, 2.992, z),
                        (x + 0.151, 2.992, z),
                        (x + 0.012, 2.612, z),
                        (x - 0.012, 2.612, z),
                    ],
                    ["ed7658", cream, "4b8dc3"][k % 3],
                )
    for x in [-2.1, 0.0, 2.1]:
        box((x, 0.268, 27.96), (0.34, 0.528, 0.311), "437c7f")
        box((x, 0.535, 27.96), (0.632, 0.083, 0.612), ivory)
        top((x, 0.578, 27.96), 0.594, 0.577, "32619a")
        block(x, 27.96, 0.632, 0.615)
    for j in range(6):
        v = 8.08 + j * 0.386
        box((4.915, 1.412, v), (0.122, 0.781, 0.364), "ffe4ba")
        box((4.804, 1.402, v), (0.119, 0.502, 0.289), pick(["f5a485", "86bcb8", "edeac9"]))
    area("游泳馆 · 25 米泳池", 0, 15.0, w, 30.0)
    dest("pool", "游泳馆", -3.604, 1.316, pi + 0.393, -0.178)
    info("pool", 0, 0.215, 2.431)


def ping_pong():
    top((0, 0.014, 0), 10.43, 7.12, "bb7443", "wood", 0.941)
    for i in range(33):
        top((-0.031, 0.019, (i - 16) * 0.212), 10.37, 0.015, "985a38")
    for a in [-1, 1]:
        x = a * 2.453
        with at((x, 0, 0), pi * 0.5):
            top((0, 0.021, 0), 5.483, 3.725, cream)
            top((0, 0.023, 0), 5.403, 3.645, "659781", "wall")
            table(0, 0, 2.743, 1.529, "26658a")
            top((0, 0.811, 0), 2.744, 1.524, ivory)
            top((0, 0.812, 0), 2.697, 1.482, "236492")
            top((0, 0.813, 0), 2.697, 0.024, ivory)
            for j in range(7):
                rod((0, 0.824 + j * 0.025, -0.835), (0, 0.824 + j * 0.025, 0.835), 0.005, "ededcc", N=4)
            for i in [-1, 1]:
                cyl((0, 0.7, i * 0.826), 0.287, 0.013, iron, N=6)
                for j in [-1, 1]:
                    rod((i * 1.076, 0.121, j * 0.638), (i * 0.519, 0.707, j * 0.629), 0.029, patina)
                    ball((i * 1.144, 0.083, j * 0.647), (0.055, 0.055, 0.055), iron, N=6, L=4)
            with at((0.88, 0.818, 0.379), 0.412):
                box((0.084, 0.012, 0), (0.182, 0.023, 0.032), walnut)
                cyl((0, 0.002, 0), 0.018, 0.081, "b64122")
                ball((-0.179, 0.026, 0.081), (0.021, 0.021, 0.021), ivory, N=8, L=5)
        for n in range(4):
            with at((x + n * 0.385 - 0.579, 0, 3.14), pi):
                chair(0, 0, 0, "437973")
        art((x, 2.126, -3.386), 1.857, 0.431, 63, lit=True)
    for i in range(3):
        pot(-4.766 + i * 4.766, 0.014, -3.01, 0.512)
    area("体育馆 · 乒乓球室", 0, 0, 10.6, 7.2)
    dest("gym", "体育馆", -3.962, 2.696, -0.683, -0.15)
    info("paddle", -2.453, -0.799, 2.117)


def sports_rooms():
    R.seed(890)
    with at((49.0, F, 43.0)):
        pool()
    for i, z in enumerate([35.6]):
        group("GymRoom")
        with at((49.0, F, z)):
            C = ["c78961", "6fa5a1"][i]
            box((0, -0.06, 0), (10.61, 0.12, 7.205), cream)
            roof(0, 5.27, 0, 10.6, 7.24, 1.463)
            for side in [-1, 1]:
                with at((side * 5.3, 0, 0), side * pi / 2):
                    side_wall(7.2, C, side == -1)
                with at((0, 0, side * 3.6), pi if side == -1 else 0):
                    side_wall(10.6, C)
                    if side == -1:
                        art((0, 3.128, 0.15), 3.54, 0.751, i + 9, lit=True)
                    else:
                        for j in [-3.86, 3.86]:
                            art((j, 3.121, 0.157), 2.635, 0.541, i + 9, lit=True)
                for x in [-3.82, 0.0, 3.82]:
                    box((x, 4.78, 1.89 * side), (1.323, 0.068, 0.235), iron)
                    box((x, 4.721, 1.89 * side), (1.264, 0.062, 0.181), ivory, "light")
                    for j in [-0.414, 0.414]:
                        cyl((x + j, 4.8, 1.89 * side), 0.38, 0.017, iron, N=5)
                    glow((x, 4.64, 1.89 * side), 0.548)
            for u in [-4.53, -1.51, 1.51, 4.53]:
                rod((u, 4.354, -3.541), (u, 4.354, 3.541), 0.083, patina)
                for j in range(8):
                    rod(
                        (u, 4.354, -3.541 + j * 0.889),
                        (u, 5.161, -3.542 + j * 0.889 + 0.444),
                        0.046,
                        iron,
                        N=5,
                    )
                    rod(
                        (u, 4.354, -3.541 + (j + 1) * 0.889),
                        (u, 5.161, -3.542 + j * 0.889 + 0.444),
                        0.046,
                        iron,
                        N=5,
                    )
            with at((-5.3, 0, 0), -pi / 2):
                art((0, 2.976, 0.141), 2.912, 0.598, i + 9, lit=True)
                top((0, 0.027, 0.115), 2.659, 1.175, "267a73")
            ping_pong()


def alley():
    group("SeventhWalk")
    with at((49, F, 41.113)):
        for i in range(6):
            x = -5.17 + i * 2.055
            cyl((x, 0, -1.669), 2.68, 0.066, "868d8a", N=8)
            block(x, -1.67, 0.14, 0.14)
            cyl((x, 0.681, -1.669), 0.076, 0.085, "636663", N=8)
        rod((-5.33, 2.689, -1.665), (5.32, 2.689, -1.665), 0.084, "767e84")
        # Only the rear wall of the swimming hall has a lamp. The rest is in shadow.
        with at((2.587, 2.346, 1.773), pi):
            box((0, 0, 0), (0.564, 0.224, 0.146), "514b36")
            box((0, -0.023, 0.083), (0.469, 0.169, 0.063), cream, "light")
            glow((0, 0, 0.137), 1.019)
            mark("lamp", (0, -0.044, 0.284), 0.694)
        with at((-3.933, 0, 0.047)):
            rod((0, 2.272, -1.66), (0, 2.272, 1.914), 0.104, "6b7374")
            for v in [-1.451, -0.212, 0.212, 1.372]:
                rod((0, 2.272, v), (0, 2.272, v + 0.075), 0.124, "8c8982")
            box((0, 2.034, 0.026), (0.279, 0.297, 0.352), "ea661c")
            box((0.143, 2.089, 0.021), (0.027, 0.077, 0.259), "ffdfb3")
            box((0.161, 1.991, 0.034), (0.022, 0.027, 0.182), "5e5952")
            for j in [-1, 1]:
                cyl((0, 1.921, 0.177 * j), 0.262, 0.023, iron, N=6)
        for u in [-4.813, -0.921, 3.69]:
            pot(u, 0, -1.327, 0.475)
            block(u, -1.33, 0.48, 0.61)
        box((1.11, 0.473, 1.348), (0.558, 0.946, 0.563), "486957")
        box((1.11, 0.984, 1.354), (0.618, 0.088, 0.627), "386052")
        block(1.11, 1.35, 0.596, 0.599)
        info("marker", -3.933, 0.04, 2.42)
        area("第七条路 · 两馆夹道", 0, 0, 10.82, 3.972)
        dest("alley", "第七条路", 0.462, -0.167, pi * 0.5, 0.075)
