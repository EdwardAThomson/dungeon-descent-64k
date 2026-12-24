"""Create a standalone slider from matched source builds, using git for the reference."""

import base64
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import gameplay

SCENES = [
    ("Ghoul · 01", "ghoul", "d.go('ember',1);d.face(d.e().findIndex(e=>!e.t))"),
    ("Chapel · 02", "chapel", "d.go('20270101',2);d.tp(14.5,26.5,0)"),
    ("Flooded passage · 07", "tide", "d.go('ember',7);d.tp(25.45,10.15,Math.PI)"),
    ("Arches · 07", "arches", "d.go('ember',7);d.tp(25.5,13.4,Math.PI)"),
    ("Furnace hall · 12", "forge", "d.go('ember',12);d.tp(10.15,3.5,Math.PI/2)"),
    ("Golden Eye · 13", "eye", "d.go('ember',13);d.face(0)"),
    ("Crawler · 07", "crawler", "d.go('ember',7);d.face(d.e().findIndex(e=>e.t==2))"),
    ("Impact · 01", "impact", """d.go('ember',1);d.tp(20.5,6.5,Math.PI);
        const es=d.e();es.length=1;Object.assign(es[0],{x:20.5,z:9.5,t:0,hp:9});
        d.fire();for(let j=0;j<9;j++)d.step(.04)"""),
]


def capture(browser, root, out, tag):
    with patch.object(gameplay, "ROOT", root), gameplay.game(browser) as page:
        page.set_viewport_size({"width": 960, "height": 540})
        page.mouse.click(240, 160)
        for _, name, setup in SCENES:
            page.evaluate("()=>{const d=_dbg;" + setup +
                          ";tick(2);document.getElementById('ban').style.display='none'}")
            page.screenshot(path=out / f"{tag}-{name}.png")


def gallery(out, reference="a411c1f"):
    html = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Dungeon Descent · Catacombs</title>
<style>
body{background:#100f12;color:#eedfcc;max-width:960px;margin:5vh auto;padding:0 3vw;font:16px system-ui}
h1{font:normal clamp(26px,5vw,46px) Georgia;margin:10px 0 22px}
small{color:#f1b264;letter-spacing:.2em}
button{font:inherit;color:#ddc9b7;background:none;border:1px solid #554638;border-radius:5px;margin:0 6px 8px 0;padding:7px 12px;cursor:pointer}
button[aria-pressed=true]{background:#ffc67f;color:#25170f}
figure{margin:10px 0;position:relative;aspect-ratio:16/9}
img{width:100%;position:absolute}
img+img{clip-path:inset(0 0 0 var(--cut,40%))}
figure:after{content:"";position:absolute;left:var(--cut,40%);height:100%;border-left:2px solid #ffc67f}
footer{display:flex;gap:1em;align-items:center}input{flex:1;accent-color:#ffc67f;min-width:40px}
p{color:#bdada3;font-size:14px}
</style>
<small>DUNGEON DESCENT &nbsp; / &nbsp; 64K</small>
<h1>The Catacombs</h1>
<nav>"""
    for title, _, _ in SCENES:
        html += f"<button>{title}</button>"
    html += "</nav>"
    for _, name, _ in SCENES:
        html += "<figure hidden>"
        for tag in ("old", "final"):
            data = base64.b64encode((out / f"{tag}-{name}.png").read_bytes()).decode()
            html += f'<img alt="{name} {tag}" src="data:image/png;base64,{data}">'
        html += "</figure>"
    html += """<footer>Original <input type=range value=40 aria-label="Reveal original"> Catacombs</footer>
<p>Move the slider left to see the full experiment. Each pair uses the same seed, floor and camera.
Captured in WebGL with enemies active and the floor banner hidden.</p>
<script>
const views=[...document.querySelectorAll('figure')],tabs=[...document.querySelectorAll('button')];
tabs.forEach((b,i)=>b.onclick=()=>views.forEach((v,j)=>{
  v.hidden=i!==j;tabs[j].setAttribute('aria-pressed',i===j)
}));
tabs[0].click();
document.querySelector('input').oninput=e=>document.body.style.setProperty('--cut',e.target.value+'%')
</script></html>"""
    if reference == "11334d3":
        html = html.replace("The Catacombs", "Three regions").replace(
            "<footer>Original ", "<footer>Previous ").replace(" Catacombs</footer>", " Regions</footer>").replace(
            "and the floor banner hidden.", "and the floor banner hidden. Impact uses a staged 9 HP target.")
    if reference == "2cb8439":
        html = html.replace("The Catacombs", "Catacombs · Creatures and magic").replace(
            "<footer>Original ", "<footer>Gothic vaults ").replace(" Catacombs</footer>", " Creatures and magic</footer>").replace(
            "Reveal original", "Reveal Gothic vaults").replace("and the floor banner hidden.", "and the floor banner hidden. Impact uses a staged 9 HP target.")
    if reference == "8664970":
        html = html.replace("The Catacombs", "Catacombs · Gothic vaults").replace(
            "<footer>Original ", "<footer>Lighting pass ").replace(" Catacombs</footer>", " Gothic vaults</footer>").replace(
            "Reveal original", "Reveal lighting pass")
    if reference == "b34ef46":
        html = html.replace("The Catacombs", "Catacombs · Lighting study").replace(
            "<footer>Original ", "<footer>Catacombs ").replace(" Catacombs</footer>", " New lighting</footer>").replace(
            "Reveal original", "Reveal first pass")
    (out / "compare.html").write_text(html)


if __name__ == "__main__":
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "catacombs-views")
    reference = sys.argv[2] if len(sys.argv) > 2 else "a411c1f"
    dest.mkdir(parents=True, exist_ok=True)
    with gameplay.sync_playwright() as pw, tempfile.TemporaryDirectory() as folder:
        baseline = Path(folder)
        (baseline / "index.html").write_bytes(subprocess.check_output(
            ["git", "show", f"{reference}:index.html"], cwd=gameplay.ROOT))
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"])
        capture(browser, baseline, dest, "old")
        capture(browser, gameplay.ROOT, dest, "final")
        browser.close()
    gallery(dest, reference)
