from mesh import *

G = 0.36
greens = ["688641", "96ad4c", "72954b", "508251", "809941", "417851", "a2a94b", "93a340"]
warm = ["dd8238", "e29e33", "eec149", "cb6733", "edbd5f"]
flower = ["fff4d3", "ffe8dd", "ff907d", "ff9379", "ee6980", "ffc865"]


def clump(p, r, C, dense=True):
    x, y, z = p
    ball(
        p, (r * 0.89, r * 0.61, r * 0.84), C, "canopy", 7 if dense else 5, 4 if dense else 3, 0.13, 0.46
    )
    amount = 18 if dense else 7
    for i in range(amount):
        a = i * 2.4
        v = rr(-0.86, 1)
        h = sqrt(1 - v * v) * r
        w = rr(0.69, 1.18) * r * (1 if dense else 1.45)
        with at((x + h * cos(a) * 0.77, y + v * r * 0.57, z + h * sin(a) * 0.78), -a + rr(0.6, 2.46)):
            card(
                (0, 0, 0),
                w,
                w * 0.82,
                col(C, rr(0.89, 1.1) * (0.98 + v * 0.29)),
                "leaf",
                0.72,
                w * rr(-0.39, 0.4),
            )


def tree(x, z, h=7, willow=False, far=False, y=G, C=None):
    if C == None:
        C = pick(greens)
    # Clear the two lecture halls and doorways before placing the background canopy.
    if -48.7 < z < -32.8 and (1.3 < x < 16.8 or 22.9 < x < 38.92):
        return
    if abs(x - 20.0) < 4.0 and -39 < z < -30:
        return
    if 41.6 < x < 56.2 and z > 31.4:
        return
    with at((x, y, z), rr(0, tau)):
        r = h * rr(0.032, 0.051)
        wood = pick(["755037", "624535", "62463b", "503a32"])
        mark("round", (0, 0, 0), r * 1.08)
        if not far:
            ao((0, 0.037, 0), r * 10, r * 10, 0.56)
            for i in range(6):
                a = i * 1.047
                rod(
                    mul(ring(a), r * rr(1.6, 2.8)),
                    (0, r * 1.89, 0),
                    r * 0.57,
                    wood,
                    r * 0.29,
                    "bark",
                    6,
                    False,
                )
        q = (h * rr(-0.072, 0.072), h * rr(0.29, 0.39), 0)
        rod((0, -0.09, 0), q, r * 1.28, wood, r * 0.75, "bark", 8)
        t = add(q, (-h * 0.048, h * 0.30, h * 0.063))
        rod(q, t, r * 0.87, wood, r * 0.51, "bark", 7)
        for i in range(4 if far else 9):
            a = i * 2.4
            p = mix(q, t, rr(-0.13, 1))
            b = add(p, mul(ring(a), h * rr(0.10, 0.19)))
            b = add(b, (0, h * rr(0.09, 0.17), 0))
            end = add(b, mul(ring(a + 0.36), h * rr(0.08, 0.19)))
            end = add(end, (0, h * rr(0.08, 0.22), 0))
            if not far:
                rod(p, b, r * 0.55, wood, r * 0.33, "bark", 6, False)
                rod(b, end, r * 0.36, wood, r * 0.098, "bark", 6, False)
                rod(b, add(end, mul(ring(a + 2), h * 0.138)), r * 0.25, wood, 0.01, "bark", 5, False)
            else:
                rod(p, end, r * 0.52, wood, 0.042, "bark", 5, False)
            if not far or i < 3:
                clump(
                    end,
                    h * rr(0.146, 0.221) if willow else h * rr(0.18, 0.28) if not far else h * 0.32,
                    tone(C),
                    not far,
                )
            if willow:
                for j in range(8):
                    v = add(end, mul(ring(j * pi / 4), h * 0.169))
                    w = h * rr(0.125, 0.234)
                    l = max(0.7, v[1] - rr(1.18, 3.86))
                    with at(v, rr(-1.1, 1.1)):
                        card((0, -l / 2, 0), w, l, col(C, rr(0.76, 1.41)), "willow", 1.22, l * 0.075)
        clump((0, h * 0.86, 0), h * rr(0.24, 0.37), tone(C), not far)


def grass(x, y, z, h=0.38, C=None):
    if not C:
        C = pick(greens)
    with at((x, y + h * 0.44, z), rr(-pi, pi)):
        for i in range(2):
            with at((0, 0, 0), i * 1.57):
                card((0, 0, 0), h * 2, h, C, "grass", 0.48, rr(-0.09, 0.1))


def blossom(x, z, y=G, h=0.45, C=None):
    if C == None:
        C = pick(flower)
    for k in range(6):
        a = rr(0, pi)
        p = (x + rr(-0.37, 0.37), y, z + rr(-0.34, 0.34))
        t = add(p, (rr(-0.14, 0.14), h * rr(0.6, 1.22), rr(-0.12, 0.12)))
        rod(p, t, 0.006, "72953a", 0.004, N=3, cap=False)
        w = rr(0.032, 0.076)
        d = surface("petals")
        i = len(d[0]) // 3
        vertex(d, t, Y, (0, 0), col("f69220"))
        for j in range(10):
            v = mul(ring(a + j * tau / 10), w * (1 if j % 2 else 0.45))
            v = add(v, (0, w * (0.51 if j % 2 else 0.24) + v[0] * 0.47, 0))
            vertex(d, add(t, v), Y, (0, 0), col(C))
            d[4].extend([i, i + j + 1, i + 1 + (j + 1) % 10])
        ball(add(t, (0, 0.014, 0)), (0.016, 0.014, 0.016), "ffd041", "petals", 4, 2)


def rock(x, z, r, y=0.12):
    with at((x, y, z), rr(0, 6)):
        ball(
            (0, 0, 0),
            (r * 1.3, r * 0.85, r),
            pick(["998875", "ab9981", "8e8274", "b6a48a", "887e74"]),
            "plain",
            6,
            4,
            0.24,
            0.52,
        )


def pond():
    group("Banks")

    # Curved retaining wall, concentric promenade, edging and grass verges.
    def point(a, d, y):
        return ((18 + d) * sin(a), y, (14 + d) * cos(a))

    N = 128
    for i in range(N):
        a = i * tau / N
        b = (i + 1) * tau / N
        for r, R1, y, Y1, t, m in [
            (-0.04, 0, -0.8, G, "938b75", "brick"),
            (0, 1.34, G, G, "94a64c", "lawn"),
            (1.34, 1.49, G + 0.028, G + 0.028, "c9bd9d", "plain"),
            (1.49, 5.15, G + 0.022, G + 0.022, "d7bd9b", "stone"),
            (5.15, 5.3, G + 0.03, G + 0.03, "c9bd9d", "plain"),
            (5.3, 46, G, G, "91a048", "lawn"),
        ]:
            v = [point(a, r, y), point(b, r, y), point(b, R1, Y1), point(a, R1, Y1)]
            if m == "brick":
                uv = [(i / 3, 0.6), ((i + 1) / 3, 0.6), ((i + 1) / 3, 0), (i / 3, 0)]
            else:
                uv = [(x * 0.37, z * 0.37) for x, y, z in v]
            quad(v, t, m, uv, Y if m != "brick" else (-sin(a), 0, -cos(a)))
    for i in range(225):
        a = rr(0, tau)
        x, y, z = point(a, rr(-0.37, 0.12), G)
        rock(x, z, rr(0.21, 0.7))
        if abs(x) > 2 or z < 0:
            grass(x, y - 0.15, z, rr(0.37, 0.91))
            if i % 3 == 0:
                p = (x, 0, z)
                t = (x + rr(-0.14, 0.14), rr(0.81, 1.37), z)
                rod(p, t, 0.011, "92a144", N=4)
                cyl(t, 0.18, 0.027, "90512d", N=6)
    for i in range(370):
        a = rr(0, tau)
        x, y, z = point(a, rr(0.12, 1.316), G)
        if abs(x + 2.28) < 1.48 and z > 0:
            continue
        grass(x, y, z, rr(0.28, 0.62))
        if i % 4 == 0:
            blossom(x, z, y, rr(0.28, 0.65))
    for i in range(54):
        a = rr(0, tau)
        x, y, z = point(a, rr(0.25, 1.1), G)
        if z < 0 or abs(x) > 5:
            clump((x, y + 0.2, z), rr(0.42, 1.0), pick(greens), False)
    for i in range(54):
        x = pick([rr(-5.75, -3.27), rr(-0.73, 4.98)])
        z = 14.64 + rr(-0.32, 0.49) - x * x * 0.019
        grass(x, G, z, 0.54)
        clump((x, G + 0.133, z), rr(0.25, 0.55), pick(greens), False)
        blossom(x, z, G, rr(0.49, 0.816), pick(flower))
    group("Lilies")
    for a in [-0.4, 0.43, 0.86, 1, 1.4, 1.63, 1.8, 2.2, 3.1, 4.1, 5.1, 5.35, 5.58]:
        x, _, z = point(a, rr(-2.5, -1.3), 0.02)
        for i in range(31):
            p = (x + rr(-1.9, 1.9), rr(0.016, 0.035), z + rr(-1.3, 1.3))
            r = rr(0.064, 0.269)
            cyl(p, 0.009, r, pick(["61884d", "89a553", "a3af45", "527f46"]), N=8)
            if i % 9 == 0:
                for k in range(7):
                    t = mul(ring(k * 0.897), 0.062)
                    rod(
                        add(p, (0, 0.021, 0)),
                        add(p, add(t, (0, 0.094, 0))),
                        0.044,
                        "fff0dd",
                        0.009,
                        N=5,
                        cap=False,
                    )
                ball(add(p, (0, 0.091, 0)), (0.025, 0.025, 0.025), "ffae23", N=5, L=3)
    group("Grove")
    for a, h in [
        (0.327, 7.65),
        (-0.435, 7.7),
        (-0.9, 8.3),
        (-1.8, 6.7),
        (1.55, 7.2),
        (2.25, 7),
        (3.37, 6.1),
        (-2.73, 6.65),
    ]:
        x, _, z = point(a, 0.93, G)
        tree(x, z, h, True, C=pick(["72983d", "93ab40", "84a345"]))
    for i in range(100):
        a = rr(0, tau)
        x, y, z = point(a, rr(5.5, 7), G)
        if z > 19 or x > 21 or (x < -21 and z > 7):
            continue
        clump((x, G + 0.38, z), rr(0.56, 1.29), pick(greens + warm), False)
    for i in range(66):
        x, z = rr(-43, 43), rr(-52, -19.8)
        if z < -29 and abs(x + 10) < 13:
            continue
        if x < -18 or x > 7:
            continue
        if z > -30 and abs(x + 10) < 11:
            continue
        tree(x, z, rr(5, 12), far=True, C=pick(greens + warm))
    for x, z in [
        (-8, 19.9),
        (6, 20.1),
        (-14, 18),
        (12, 18),
        (-21, 13),
        (-23, 6),
        (-24, -2),
        (-20, -11),
        (-14, -17),
        (-3, -20),
        (11, -18),
        (15.855, -13.523),
        (20, -8),
        (21.6, 4),
        (18, 12),
        (16, 16),
    ]:
        tree(x, z, rr(6.5, 9.5), C=pick(greens + warm[:2]))


def swan():
    group("Swan")
    # Local origin at water level. Head points to +X.
    dark = "252337"
    ball((0, 0.166, 0), (0.533, 0.26, 0.249), dark, N=18, L=9)
    for j in [-1, 1]:
        ball((-0.106, 0.24, j * 0.15), (0.37, 0.205, 0.124), "312f40", N=12, L=6)
        for i in range(6):
            p = (-0.1 - i * 0.059, 0.302, j * (0.19 - 0.01 * i))
            rod(
                p,
                add(p, (-0.23, 0.136 + i * 0.004, -j * 0.05)),
                0.074,
                "3c3848" if i != 4 else "ede3ce",
                0.005,
                N=6,
            )
    rod((-0.28, 0.22, 0), (-0.703, 0.361, 0), 0.185, dark, 0.008)
    q = (0.289, 0.236, 0)
    r = 0.128
    for a, b, k in [
        (0.435, 0.366, 0.095),
        (0.454, 0.476, 0.078),
        (0.408, 0.569, 0.064),
        (0.309, 0.671, 0.058),
        (0.295, 0.772, 0.057),
        (0.36, 0.864, 0.062),
        (0.437, 0.889, 0.064),
    ]:
        p = (a, b, 0)
        rod(q, p, r, dark, k, N=10)
        ball(p, (k, k, k), dark, N=8, L=5)
        r = k
        q = p
    ball((0.45, 0.885, 0), (0.12, 0.089, 0.078), dark)
    rod((0.53, 0.876, 0), (0.68, 0.818, 0), 0.054, "ff472c", 0.022)
    rod((0.647, 0.831, 0), (0.66, 0.824, 0), 0.029, "fff5d8", 0.027)
    for j in [-1, 1]:
        ball((0.49, 0.909, j * 0.069), (0.012, 0.012, 0.012), "ff9251", N=6, L=4)
    ao((0, 0.013, 0), 1.7, 0.93, 0.83)
    for j in range(3):
        for i in range(54):
            a = i * tau / 54
            if sin(a * 3 + j) < -0.2:
                continue

            def p(t, r):
                return (
                    (0.74 + 0.227 * j + r) * cos(t) - 0.104 * j,
                    0.011 + j * 0.001,
                    (0.36 + j * 0.189 + r) * sin(t),
                )

            w = 0.014 + 0.01 * sin(4 * a + j)
            quad([p(a, 0), p(a + 0.117, 0), p(a + 0.117, w), p(a, w)], "ffe7ac", "ripples", n=Y)
    export("swan")
