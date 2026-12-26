"""Signs, labels, paper ephemera and bedding swatches used in the walkable campus."""

from PIL import Image, ImageDraw, ImageFont
from math import *
import random as r
from pathlib import Path
import os

r.seed(31)
a = Image.new("RGB", (2048, 2048), "#f6e7bf")
d = ImageDraw.Draw(a)


def font(sz, brush=False):
    f = Path(os.environ.get("YUZHOU_BRUSH", "art/brush.ttf"))
    if brush and f.exists():
        return ImageFont.truetype(str(f), sz)
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", sz, index=2)


def text(x, y, s, w, sz, ink, b=False):
    while font(sz, b).getlength(s) > w:
        sz -= 2
    d.text((x, y), s, ink, anchor="mm", font=font(sz, b))


labels = [
    "八号楼  8",
    "图 书 馆",
    "大学生活动中心",
    "榆大体育场",
    "设 计 学 院",
    "第 二 食 堂",
    "桌游社  ·  周五 19:00",
    "512  宿舍",
    "学生公寓",
    "体 育 馆",
    "游 泳 馆",
    "定向越野 · 起终点",
    "1 F",
    "2 F",
    "3 F",
    "4 F",
    "5 F",
    "6 F",
    "三号楼   ←",
    "四号楼   →",
    "上楼  ↑",
    "下楼  ↓",
    "男生止步",
    "自习区  请轻声",
    "工科书库  3F",
    "五楼露台",
    "自习阅览室",
    "期刊阅览室",
    "工业设计  03",
    "二楼小炒",
    "社团活动室",
    "值班室",
    " 512 ",
    "三号教学楼",
    "四号教学楼",
    " 513 ",
    "图书馆   ←",
    "学生公寓  →",
    "操场   →",
    "第七条路",
    "高等数学 C",
    "数理统计",
    "工程力学",
    "认  路",
    "夜宵 21:00 — 21:30",
    "榆 大  ·  定 向 越 野",
    "桌游社",
    "第九条路 · 连廊",
    "生活区   →",
    "八号楼   ←",
    "二食堂   ↑",
    "设计学院  ←",
    "招 新 季",
    "学生票  5 元",
    "浅水区  1.2 m",
    "深水区  1.8 m",
    "设计基础",
    "包子两只  ·  卤蛋一枚  4.5 元",
    "文学与历史",
    "借阅大厅",
    "开放书架",
    "电工技术",
    "夜场 18:30 — 20:30",
    "乒乓球室",
]
for i, t in enumerate(labels):
    x = i % 4 * 512
    y = i // 4 * 96
    bg, fg = ("#225354", "#f9e8c1")
    if i in [0, 1, 2, 3, 4, 5, 9, 10, 32, 33, 34, 35, 44, 46]:
        bg, fg = "#8e3928", "#ffe8b1"
    if i in range(12, 20) or i in range(24, 32) or i in [40, 41, 42, 43, 52, 57, 63]:
        bg, fg = "#f8eccb", "#265551"
    if i in [11, 22, 43, 52]:
        bg, fg = "#cc5123", "#ffebba"
    d.rectangle((x, y, x + 511, y + 95), bg)
    d.rounded_rectangle((x + 5, y + 5, x + 506, y + 90), 6, outline=fg, width=2)
    text(x + 256, y + 44, t, 473, 75, fg, i in [0, 1, 2, 3, 4, 5, 40, 41, 42, 43, 46, 52])
for i in range(8):
    x = i * 256
    y = 1536
    col = ["#f7edcd", "#ea9974", "#41787a", "#ede6d7", "#eadcad", "#d4e1d5", "#d0694e", "#204e56"][i]
    fg = "#214752" if i not in [2, 6, 7] else "#fff2cf"
    d.rectangle((x, y, x + 255, y + 255), col)
    if i == 0:
        text(x + 128, y + 61, "桌游社", 223, 64, fg, True)
        text(x + 128, y + 136, "周五  19:00", 233, 40, "#c44324", True)
        text(x + 128, y + 201, "来了就能玩", 234, 42, fg, True)
    elif i == 1:
        for v in range(7):
            for u in range(7):
                L = x + 19 + u * 32
                T = y + 16 + v * 32
                d.rounded_rectangle(
                    (L, T, L + 26, T + 26),
                    4,
                    fill=r.choice(["#ffeda1", "#94c0ae", "#e5ac75", "#c1d4a3"]),
                )
        d.rectangle((x + 52, y + 81, x + 205, y + 172), "#fcf2d6")
        text(x + 128, y + 125, "认路", 146, 65, fg, True)
    elif i == 2:
        text(x + 128, y + 41, "五缺一", 223, 34, fg)
        for v in range(6):
            for u in range(4):
                d.rectangle(
                    (x + 22 + u * 54, y + 75 + v * 26, x + 68 + u * 54, y + 95 + v * 26),
                    outline="#aac7ba",
                )
                text(x + 44 + u * 54, y + 85 + v * 26, str([378 + v, 5, 2, 1][u]), 36, 14, fg)
    elif i == 3:
        text(x + 127, y + 36, "签到表", 212, 38, fg, True)
        for v in range(7):
            d.line((x + 16, y + 75 + v * 24, x + 240, y + 75 + v * 24), fg, 1)
            for u in range(4):
                d.line((x + 18 + u * 74, y + 75, x + 18 + u * 74, y + 219), fg)
    else:
        text(x + 127, y + 41, ["工程力学", "数理统计", "定向越野", "社团招新"][i - 4], 218, 42, fg, True)
        for j in range(5):
            d.ellipse((x + 25 + j * 19, y + 82, x + 136 + j * 19, y + 191), outline=fg, width=3)
        text(x + 128, y + 224, "榆州大学", 216, 21, fg)
for i, col in enumerate(
    ["#b6ccc9", "#ecaf96", "#b7b3ca", "#f0cd8a", "#8eb6a8", "#d89a8b", "#889cba", "#ecc491"]
):
    x = i * 256
    y = 1792
    d.rectangle((x, y, x + 255, y + 255), col)
    for v in range(8):
        for u in range(8):
            if (i % 3) == 0:
                d.line((x + u * 32, y, x + u * 32, y + 255), "#f9efde", 3)
                d.line((x, y + v * 32, x + 255, y + v * 32), "#f9efde", 2)
            elif (u + v) % 2 == 0:
                cx = x + u * 32 + 16
                cy = y + v * 32 + 16
                for j in range(5):
                    X = cx + 6 * cos(j * 1.256)
                    Y = cy + 6 * sin(j * 1.256)
                    d.ellipse((X - 4, Y - 4, X + 4, Y + 4), "#fff2cd")
                d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), "#d78e57")
# Three square wayfinding cards share the unused end of the fabric row.
for j, (title, rows) in enumerate(
    [
        ("5 F", ["512 宿舍", "直行后左转  ↑", "  511 — 513  "]),
        ("八号楼", ["夜间请轻声", "23:00 熄灯", "失物请到值班室认领"]),
        ("图书馆", ["3F   工科书库", "4F   文学与历史", "5F   露台"]),
    ]
):
    x = (j + 5) * 256
    y = 1792
    bg, fg = [("#205963", "#f6e7bf"), ("#f4e6c0", "#753625"), ("#275852", "#eee5c7")][j]
    d.rectangle((x, y, x + 255, y + 255), bg)
    d.rounded_rectangle((x + 6, y + 6, x + 249, y + 249), 6, outline=fg, width=2)
    text(x + 128, y + 54, title, 206, 60, fg, True)
    d.line((x + 24, y + 96, x + 232, y + 96), fg, 2)
    for k, t in enumerate(rows):
        text(x + 128, y + 126 + k * 43, t, 212, 33, fg)
a.save("art/campus.png")
