"""A covered, walk-through link between the two classroom wings."""

from rooms import *


def teaching_room(level, w, l, building):
    tag = [[40, 41], [42, 56]][building][level]
    for side in [-1, 1]:
        barrier(w / 2 + 2.18 * side, 4.14, 2.236, 0.17, "f6dfb6")
        box((w / 2 + 2.18 * side, 0.535, 4.036), (2.24, 1.07, 0.041), "85a896")
    arch(w / 2, 4.14, 2.11)
    box((w / 2, 3.04, 4.14), (2.244, 0.802, 0.21), "fee2b0")
    stripe(w / 2, 2.996, 4.01, 1.797, 0.427, tag)
    for x in [0.71, w - 0.71]:
        pot(x, 0, 0.68, 0.763)
        block(x, 0.68, 0.6, 0.6)
        pot(x, 0, 11.87, 0.47)
        for v in [2.03, 6.11, 10.11]:
            pendant(x * 0.733 + 0.77, v, 3.075, 0.255)
    for side in [-1, 1]:
        u = w / 2 + side * 1.56
        for row in range(4):
            z = 5.313 + row * 1.291
            table(u, z, 2.16, 0.589, "ca884a")
            for x in [u - 0.666, u + 0.023, u + 0.71]:
                chair(x, z - 0.499, pi, pick(["487a76", "996538", "ab7144"]))
                if rr(0, 1) < 0.24:
                    book((x, 0.81, z), 68 + int(level == 1), 0.24)
            if row == 3 and side < 0:
                tools(u - 0.33, z)
    # Chalkboard and notes
    with at((w / 2, 0, l - 0.438), pi):
        box((0, 1.91, 0), (5.325, 1.779, 0.101), walnut)
        box((0, 1.92, 0.059), (5.187, 1.687, 0.025), "2f5d56", "wall", 1.26)
        box((0, 1.012, 0.084), (5.34, 0.074, 0.191), ivory)
        box((-2.0, 1.075, 0.151), (0.203, 0.061, 0.097), "7c6238")
        for x in [-0.63, 1.147]:
            for dir in [(0, 0.99), (0.991, 0)]:
                rod((x, 1.443, 0.078), (x + dir[0], 1.443 + dir[1], 0.078), 0.009, "f5efd8", N=4)

            def graph(t):
                return (x + t, 1.57 + 0.559 * sin(t * 4.75) ** 2, 0.078)

            for j in range(28):
                rod(graph(j / 30.0), graph((j + 1) / 30.0), 0.009, "edc981", N=4)
        for j in range(11):
            for v in range(4):
                t = rr(0.033, 0.272)
                x = -2.42 + v * 0.366
                y = 2.532 - 0.112 * j
                rod((x, y, 0.078), (x + t, y, 0.078), 0.009, cream, N=4)
        table(0, 0.92, 1.92, 0.7, walnut)
        pile((0.36, 0.815, 0.91))
        tools(-0.404, 1.01)
        block(0, 0, 5.28, 0.22)


def linked_halls():
    R.seed(932)
    for j, (name, x) in enumerate([("Third", 9.6), ("Fourth", 31.6)]):
        shell(name, x, -34.0, pi, 6.6, 12.4, 2, 33 + j, lambda k, w, l: teaching_room(k, w, l, j))
    group("Skywalk")
    with at((20.1, F, -36.1)):
        for u in [-3.71, 3.71]:
            for v in [-1.512, 1.512]:
                box((u, 1.816, v), (0.276, 3.63, 0.271), "c08961", "brick", 0.6)
                box((u, 0.317, v), (0.411, 0.631, 0.416), "ebd9bb")
                block(u, v, 0.376, 0.376)
                rod((u, 2.624, v), (u - copysign(0.854, u), 3.57, v), 0.097, patina, N=6)
        box((0, H - 0.177, 0), (9.842, 0.355, 3.49), "e1bd88", "stone")
        with at((0, H, 0)):
            floor(0, 0, 9.84, 2.783)
            area("第九条路 · 空中连廊", 0, 0, 9.791, 3.243)
            top((0, 0.011, 0), 9.831, 3.18, "c88852", "wood", 0.834)
            for i in range(41):
                top(((i - 20) * 0.24, 0.013, 0), 0.01, 3.03, "795938")
            for side in [-1, 1]:
                v = side * 1.521
                trimrail((-4.866, 0, v), (4.866, 0, v), 1.092, patina)
                box((0, 1.067, v), (9.78, 0.081, 0.175), walnut, "wood")
                box((0, 2.834, v), (9.81, 0.242, 0.202), patina)
                for i in range(5):
                    u = (i - 2) * 2.389
                    box((u, 1.469, v), (0.122, 2.937, 0.129), walnut)
                    for a in [-1, 1]:
                        if i in [0, 4] and (i - 2) * a > 0:
                            continue
                        rod((u, 2.403, v), (u + a * 0.555, 2.843, v), 0.063, "b27441", N=6)
                    if i in [0, 2, 4]:
                        continue
                    box((u, 0.909, v + 0.205 * side), (1.657, 0.291, 0.36), "af6245")
                    for k in range(3):
                        blossom(u - 0.519 + 0.511 * k, v + 0.205 * side, 1.012, 0.42, pick(flower))
                with at((0, 2.817, v + 0.139 * side), 0 if side == 1 else pi):
                    art((0, 0, 0), 2.78, 0.519, 47, lit=True)
            roof(0, 3.07, 0, 9.03, 3.32, 0.858)
            for i in [-3.12, 0.0, 3.12]:
                cyl((i, 2.512, 0), 0.518, 0.022, iron)
                cyl((i, 2.493, 0), 0.268, 0.188, "eabc76", 0.106)
                ball((i, 2.484, 0), (0.118, 0.076, 0.118), "ffdea1", "light")
                glow((i, 2.425, 0), 0.542)
            # Breakfast on the inner ledge. A paper cup and two steamed buns.
            box((0, 1.062, 1.325), (0.989, 0.081, 0.396), walnut, "wood")
            with at((0, 0.291, 0)):
                cup(-0.273, 1.273, "efc178")
                top((0.14, 0.817, 1.304), 0.451, 0.27, ivory)
                for u in [0.043, 0.232]:
                    ball((u, 0.872, 1.306), (0.087, 0.066, 0.091), "fff1cb", N=10, L=6)
                    ball((u, 0.936, 1.306), (0.023, 0.009, 0.023), "f3d8ab")
            dest("bridge", "第九条路", -3.644, -0.703, -1.791, -0.084)
            info("bridge", 0, 1.265, 2.135)
    group("LectureCourt")
    for x, z in [(5.0, -31.88), (15.83, -31.96), (25.35, -30.17), (37.56, -31.631), (20.1, -41.0)]:
        lamp(x, z)
    for x, z in [
        (16.935, -42.349),
        (22.736, -44.742),
        (9.314, -31.682),
        (28.33, -30.825),
        (4.87, -23.92),
    ]:
        tree(x, z, rr(4.51, 6.232), C=pick(warm + greens))
        for i in range(6):
            blossom(x + cos(i * 1.047), z + sin(i * 1.047), G, 0.676, pick(flower))
