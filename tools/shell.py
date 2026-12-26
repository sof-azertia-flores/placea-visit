"""Customize the exported web loader, without modifying engine internals."""

from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[2] / "builds" / "web"
page = root / "index.html"
html = page.read_text().replace('<html lang="en">', '<html lang="zh-CN">')
css = """
@font-face{font-family:brush;src:url(logo.ttf)}
#status{background:linear-gradient(180deg,#081c2190,#15262447 46%,#0d1e24d4),#22383b url(cover.jpg) center center/cover;visibility:visible;z-index:2}
#status-splash{display:none}
#status-progress{width:min(25rem,54%);height:5px;background:#ffffff40;accent-color:#ffd485;border:0;border-radius:5px;bottom:13%}
#status-progress::-webkit-progress-bar{background:#ffffff40;border-radius:4px}
#status-progress::-webkit-progress-value{background:#fdd698;border-radius:4px}
#status .brand{font:clamp(60px,9vw,132px) brush,serif;color:#fff9e6;text-shadow:0 4px 23px #162120ab}
#status .caption{color:#fff6dd;letter-spacing:.32em;font:17px serif;text-shadow:0 1px 10px #0b191b;margin-top:9px}
#status .load{position:absolute;bottom:16%;letter-spacing:.22em;font:14px sans-serif;color:#ffefce}
"""
script = """(function(){
 const gl=document.createElement('canvas').getContext('webgl2')
 const ext=gl?.getExtension('WEBGL_debug_renderer_info')
 const name=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):''
 window.lowPower=/swiftshader|llvmpipe|software rasterizer/i.test(name)
 if(location.search.includes('quality=high'))window.lowPower=false
 if(location.search.includes('quality=low'))window.lowPower=true
 gl?.getExtension('WEBGL_lose_context')?.loseContext()
})();
"""
if "window.lowPower" not in html:
    html = (
        html.replace("</style>", css + "</style>")
        .replace(
            '<div id="status">',
            '<div id="status"><div class="brand">五缺一</div><div class="caption">榆州大学 · 校园漫游</div><div class="load">正在载入校园…</div>',
        )
        .replace("const GODOT_CONFIG", script + "const GODOT_CONFIG")
    )
    page.write_text(html)
shutil.copy(Path(__file__).parent.parent / "art" / "brush.ttf", root / "logo.ttf")
for name in ["cover.jpg", "serve.py"]:
    shutil.copy(Path(__file__).parent / name, root / name)
