"""Alternate identical views between two source builds. Run separately from other GPU tests."""

import os
import shutil
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from unittest.mock import patch

import gameplay
from compare import SCENES

# Force the frame to finish before taking its time. Include submission and readback.
FRAME = """()=>{
    const gl=document.getElementById("c").getContext("webgl2"),pixel=new Uint8Array(4);
    const t=performance.now();
    tick();
    gl.readPixels(160,90,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
    return performance.now()-t
}"""


def compare(browser, baseline):
    with ExitStack() as stack:
        pages = []
        for root in (baseline, gameplay.ROOT):
            with patch.object(gameplay, "ROOT", root):
                page = stack.enter_context(gameplay.game(browser))
            page.set_viewport_size({"width": 320, "height": 180})
            page.mouse.click(150, 90)
            pages.append(page)

        for _, name, setup in SCENES:
            if name not in ("chapel", "tide", "eye", "ghoul", "impact", "forge"):
                continue
            values = [[], []]
            for page in pages:
                page.evaluate("()=>{const d=_dbg;" + setup + ";tick(3)}")
            for i in range(12):
                for j in (i % 2, 1 - i % 2):
                    ms = pages[j].evaluate(FRAME)
                    if i >= 2:
                        values[j].append(ms)
            before, after = map(median, values)
            print(f"{name}: {before:.1f} to {after:.1f} ms ({after/before-1:+.1%})", flush=True)


if __name__ == "__main__":
    reference = sys.argv[1] if len(sys.argv) > 1 else "11334d3"
    with gameplay.sync_playwright() as pw, tempfile.TemporaryDirectory() as folder:
        baseline = Path(folder)
        (baseline / "index.html").write_bytes(subprocess.check_output(
            ["git", "show", f"{reference}:index.html"], cwd=gameplay.ROOT))
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"])
        compare(browser, baseline)
        browser.close()
