"""Procedural tiling materials, foliage cutouts and sign atlas. No downloaded textures."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from math import *
import numpy as np, random as R, os, json
from scipy.ndimage import gaussian_filter

R.seed(9)
np.random.seed(8)
rr = R.uniform


def noise(w, h, p, q):
    a = np.random.randn(q, p)
    from scipy.ndimage import map_coordinates

    return map_coordinates(
        a,
        np.meshgrid(np.arange(h) * q / h, np.arange(w) * p / w, indexing="ij"),
        mode="grid-wrap",
        order=3,
    )


def fb(w, h, p, q, layers=5, decay=0.61):
    return sum(noise(w, h, p * 2**i, q * 2**i) * decay**i for i in range(layers))


def save(name, a):
    Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save("art/" + name + ".png")


n = 512
grain = np.random.randn(n, n)
wall = 214 + fb(n, n, 5, 5) * 9 + grain * 6
wood = 207 + fb(n, n, 3, 61) * 18 + grain * 5
bark = 193 + fb(n, n, 38, 4) * 26 + grain * 4
lawn = 205 + fb(n, n, 4, 4) * 23 + fb(n, n, 98, 120, 2) * 13 + grain * 9
save("surface", np.stack([wall, wood, bark, lawn], axis=2))


def paving(xt, yt, sep, name):
    a = Image.new("L", (n, n), 130)
    d = ImageDraw.Draw(a)
    for j in range(yt):
        for i in range(-1, xt + 1):
            x = (i + (j % 2) * 0.5) * n / xt
            y = j * n / yt
            col = 205 + int(19 * sin(((i % xt) + j * 6) * 4.83))
            d.rounded_rectangle(
                (x + sep, y + sep, x + n / xt - 1, y + n / yt - 1),
                radius=sep + 1,
                fill=col,
                outline=min(255, col + 21),
                width=1,
            )
            d.line((x + sep + 2, y + n / yt - 1, x + n / xt - 1, y + n / yt - 1), fill=col - 39)
    A = np.array(a) * 0.99 + fb(n, n, 8, 8) * 8 + grain * 6
    if name == "brick":
        A = np.where(np.array(a) == 130, 226, A)
    return A


save(
    "paving",
    np.stack([paving(4, 6, 3, "stone"), paving(8, 16, 2, "brick"), paving(5, 5, 2, "tile")], axis=2),
)


# White-veined leaf sprays on transparent sheets. All channels store a different cutout.
def leaf(d, x, y, ang, l, w, c):
    a = cos(ang)
    b = sin(ang)
    d.polygon(
        [
            (x + t * l * a - u * w * b, y + t * l * b + u * w * a)
            for t, u in [(0, 0), (0.3, 0.8), (0.67, 1), (1.14, 0.1), (0.7, -0.72), (0.4, -0.93)]
        ],
        c,
    )


def spray(n, willow=False):
    a = Image.new("L", (n, n))
    d = ImageDraw.Draw(a)
    if willow:
        for i in range(8):
            x = n * (i + 0.5) / 8
            end = rr(0.62, 0.98) * n
            k = rr(0, 6)
            for j in range(40):
                y = end * j / 40
                xx = x + sin(j / 5 + k) * n * 0.014
                if j > 0:
                    d.line((prev, (xx, y)), fill=135, width=2)
                prev = (xx, y)
                if j > 0 and R.random() > 0.15:
                    leaf(
                        d,
                        xx,
                        y,
                        pi * 0.5 + (-1) ** j * rr(0.25, 1.09),
                        rr(0.04, 0.086) * n,
                        0.007 * n,
                        R.randint(110, 255),
                    )
    else:
        for i in range(80):
            ang = rr(0, tau)
            x = y = n * 0.5
            r = rr(0.16, 0.45) * n
            col = R.randint(110, 230)
            for j in range(17):
                a1 = ang + rr(-0.78, 0.78)
                k = rr(0.08, 1) * r
                x1 = x + k * cos(ang) + rr(-0.03, 0.03) * n
                y1 = y + k * sin(ang) + rr(-0.03, 0.03) * n
                leaf(
                    d,
                    x1,
                    y1,
                    a1,
                    rr(0.028, 0.072) * n,
                    0.019 * n,
                    R.randint(max(70, col - 26), min(255, col + 46)),
                )
    return a


a = spray(512)
b = spray(512, True)
c = Image.new("L", (512, 512))
d = ImageDraw.Draw(c)
for j in range(80):
    x = rr(4, 508)
    y = rr(80, 433)
    dx = rr(-76, 76)
    d.polygon(
        [
            (x - 7, 511),
            (x + dx * 0.25 - 4, y * 0.5 + 255),
            (x + dx, y),
            (x + dx * 0.25 + 4, y * 0.5 + 255),
            (x + 8, 511),
        ],
        R.randint(94, 255),
    )
Image.merge("RGB", [a, b, c]).save("art/plants.png")
# Stratified cloud density plus noise for water ripples.
a = fb(1024, 1024, 6, 7, 8, 0.54)
b = fb(1024, 1024, 19, 16, 6, 0.58)
c = fb(1024, 1024, 5, 57, 5, 0.58)
save("clouds", np.stack([a * 43 + 122, b * 37 + 131, c * 41 + 130], axis=2))
# contact shadows and soft halos
Y, X = np.mgrid[-1:1:256j, -1:1:256j]
r = (X**2 + Y**2) ** 0.5
save(
    "radial",
    255
    * np.stack(
        [np.maximum(0, 1 - r**2) ** 2, np.exp(-r * 5) * np.clip(2 - 2 * r, 0, 1), np.exp(-(r**2) * 9)],
        axis=2,
    ),
)
atlas = Image.new("RGB", (2048, 2048), "#ecd9a7")
d = ImageDraw.Draw(atlas)


def font(size, ser=False):
    return ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/Noto" + ("Serif" if ser else "Sans") + "CJK-Bold.ttc",
        size,
        index=2,
    )


names = [
    "设 计 学 院",
    "第 二 食 堂",
    "学生公寓  8",
    "校  医  院",
    "榆 州 大 学",
    "湖畔步道   →",
    "←   设计学院",
    "八号楼   →",
    "二食堂   →",
    "天台 · 禁止通行",
    "6 F   /   六层",
    "小炒肉    10.00",
    "面   点    2.00",
    "豆   浆    1.50",
    "家常菜    8.00",
    "夜宵  21:00 — 21:30",
    "工业设计  /  03",
    "安全出口   →",
    "榆大 · 定向越野",
    "图  书  馆",
    "建筑与设计",
    "教 学 楼",
    "清 汤 面   6.00",
    "盖 浇 饭   9.00",
    "板凳  /  座具设计",
    "宿舍区   →",
    "西门   ←",
    "请 勿 投 喂",
    "榆大便利店",
    "二食堂  2F",
    "6½",
    "八号楼 · 6F",
]
for i, t in enumerate(names):
    x = i % 4 * 512
    y = i // 4 * 128
    bg, fg = ("#234946", "#ffefc3")
    if i < 5 or i in [19, 20, 21]:
        bg, fg = "#71362a", "#ffeac0"
    if i in [9, 10, 16, 24, 27, 30, 31]:
        bg, fg = "#ebe4cd", "#205258"
    if i in [11, 12, 13, 14, 15, 22, 23, 29]:
        bg, fg = "#b45533", "#fff0cc"
    if i == 17:
        bg = "#167b56"
    d.rectangle((x, y, x + 511, y + 127), bg)
    d.rounded_rectangle((x + 8, y + 8, x + 503, y + 119), 6, outline=fg, width=2)
    fs = 82
    while font(fs).getlength(t) > 455:
        fs -= 3
    d.text((x + 256, y + 58), t, fg, font=font(fs), anchor="mm")


# Dial, notice board, plans, book covers, studio drawings
def dial(x, y):
    d.rectangle((x - 256, y - 256, x + 255, y + 255), "#fce8bc")
    for i in range(60):
        a = i * pi / 30
        s = sin(a)
        c = cos(a)
        r = 191 if i % 5 == 0 else 212
        d.line(
            (x + s * r, y + c * r, x + s * 228, y + c * 228), "#55352b", width=12 if i % 5 == 0 else 4
        )
    for a, l in [(5.7 * pi / 6, 132), (4 * pi / 3, 190)]:
        d.line((x, y, x + l * sin(a), y - l * cos(a)), "#472f27", width=15)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), "#885136")


dial(256, 1280)
for i in range(1, 8):
    x = i % 4 * 512
    y = 1024 + i // 4 * 512
    fg = "#244656"
    bg = ["", "#e9ddc4", "#ecc991", "#dee8de", "#40767d", "#f2ead4", "#df8350", "#f9dc8f"][i]
    if i == 4:
        fg = "#eee3c9"
    d.rectangle((x, y, x + 511, y + 511), bg)
    title = ["", "坐具设计", "高等数学 C", "榆大 · 定向越野", "社团招新", "LIGHT", "设计周", "每日一题"][
        i
    ]
    d.text((x + 35, y + 30), title, fg, font=font(46, True))
    d.line((x + 38, y + 113, x + 473, y + 113), fg, 3)
    if i in [1, 5]:
        for j in range(3):
            a = x + 103 + j * 151
            b = y + 212 + j % 2 * 73
            for k in range(4):
                if i == 1:
                    d.line((a - 52, b + k, a + 36, b + 111 + k), fg, 2)
                    d.line((a + 46, b + k, a - 49, b + 109 + k), fg, 2)
                    d.polygon(
                        [(a - 60, b), (a + 32, b), (a + 57, b - 30), (a - 40, b - 30)],
                        outline=fg,
                        width=2,
                    )
                else:
                    d.ellipse((a - 44, b + 64, a + 43, b + 90), outline=fg, width=3)
                    d.arc((a - 28, b - 65, a + 60, b + 68), 159, 316, fg, width=4)
                    d.ellipse((a + 17, b - 54, a + 70, b - 20), outline=fg, width=3)
                a += rr(-2, 2)
                b += rr(-2, 2)
    elif i == 3:
        for j in range(18):
            a = x + rr(50, 414)
            b = y + rr(152, 400)
            d.rectangle((a, b, a + 50, b + 19), "#97aa91")
        d.ellipse((x + 170, y + 220, x + 358, y + 338), "#68a8b1")
        ps = [(x + 76, y + 354), (x + 178, y + 176), (x + 378, y + 280), (x + 235, y + 358)]
        d.line(ps, "#ca6856", width=4)
        for a, b in ps:
            d.ellipse((a - 12, b - 12, a + 12, b + 12), outline="#ca6856", width=5)
    elif i == 7:
        d.text((x + 40, y + 208), "P(A) = 1 / 6 + …", fg, font=font(40, True))
        d.text((x + 227, y + 300), "6 : 5", fg, font=font(52, True))
    else:
        for j in range(7):
            d.ellipse((x + 36 + j * 36, y + 152, x + 213 + j * 36, y + 352), outline=fg, width=3)
    for j in range(4):
        d.rectangle((x + 40, y + 407 + j * 14, x + rr(180, 460), y + 411 + j * 14), fg)
atlas.save("art/signs.png")
