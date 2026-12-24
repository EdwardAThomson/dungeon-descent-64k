"""Render a half-speed, side-by-side combat clip with Chromium and FFmpeg."""

import base64
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import gameplay

REFERENCE = "2cb8439"
# Stage one six-HP ghoul in a straight hall. Fix the particle RNG for both runs.
SETUP = """()=>{
    const d=_dbg;
    d.go('ember',1);
    d.tp(20.5,6.5,Math.PI);
    let n=14;
    Math.random=()=>((n=Math.imul(n,1664525)+1013904223>>>0)/4294967296);
    const es=d.e();
    es.length=1;
    Object.assign(es[0],{x:20.5,z:10.5,t:0,hp:6,on:1,cd:.5})
}"""
FRAME = """i=>{
    if(i==5||i==37)_dbg.fire();
    tick();
    return document.querySelector('#c').toDataURL('image/jpeg',.95).split(',')[1]
}"""


def record(browser, root, folder, label):
    with patch.object(gameplay, "ROOT", root), gameplay.game(browser) as page:
        page.set_viewport_size({"width": 512, "height": 288})
        page.mouse.click(240, 160)
        page.evaluate(SETUP)
        for i in range(64):
            data = page.evaluate(FRAME, i)
            (folder / f"{label}{i:03}.jpg").write_bytes(base64.b64decode(data))
        assert page.evaluate("_dbg.s().kills") == 1


def encode(folder, dest):
    layout = (
        "[0:v][1:v]hstack=inputs=2,pad=1024:332:0:44:color=0x161318,"
        "drawtext=text='BEFORE   /   GOTHIC VAULTS':x=18:y=13:fontsize=16:fontcolor=0xf3ddbc,"
        "drawtext=text='AFTER   /   CREATURES AND MAGIC':x=530:y=13:fontsize=16:fontcolor=0xffbe61"
    )
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y",
        "-framerate", "12.5", "-i", str(folder / "before%03d.jpg"),
        "-framerate", "12.5", "-i", str(folder / "after%03d.jpg"),
        "-filter_complex", layout, "-an", "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", str(dest)
    ], check=True)


if __name__ == "__main__":
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "catacombs-views/duel.mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with gameplay.sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "index.html").write_bytes(subprocess.check_output(
            ["git", "show", f"{REFERENCE}:index.html"], cwd=gameplay.ROOT))
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"])
        record(browser, folder, folder, "before")
        record(browser, gameplay.ROOT, folder, "after")
        browser.close()
        encode(folder, dest)
