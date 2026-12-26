from fontTools import subset
from pathlib import Path

s = "".join(chr(i) for i in range(32, 127)) + "— · … ½"
s += "".join(t.read_text() for t in Path("src").glob("*.gd"))
import json, os

s += "".join(
    str(q)
    for k, q in json.loads(Path("src/campus.json").read_text()).items()
    if k in ("rooms", "places")
)
s += Path("tools/atlas.py").read_text()
for source, name, ttc in [
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "ui", 2),
    ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", "serif", 2),
    (os.environ.get("YUZHOU_BRUSH", "tools/MaShanZheng-Regular.ttf"), "brush", 0),
]:
    if not Path(source).exists():
        continue
    subset.main(
        [
            source,
            "--font-number=" + str(ttc),
            "--text=" + s,
            "--output-file=art/" + name + (".ttf" if name == "brush" else ".otf"),
            "--no-hinting",
        ]
    )
