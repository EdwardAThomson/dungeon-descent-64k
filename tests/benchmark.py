"""Measure frame time for fixed and moving views. Run from the repository root."""
import os
import shutil
from statistics import median

from playwright.sync_api import sync_playwright
from gameplay import game

# A moving run includes changing the visible cells and updating the mesh indices.
SCENES = [
    ("warm", 1, 20.5, 5.5, 3.14159),
    ("cool", 7, 25.45, 10.15, 3.14159),
    ("final", 13, 6.4, 7.5, 1.570796),
    ("walk", 7, 25.5, 10.5, 3.14159),
]

MEASURE = """([floor,x,z,angle])=>{
    const gl=document.querySelector('#c').getContext('webgl2'), pixel=new Uint8Array(4);
    _dbg.deep(floor);
    _dbg.e().length=0;
    _dbg.tp(x,z,angle);
    const samples=[];
    for(let i=0;i<28;i++){
        const start=performance.now();
        tick();
        gl.readPixels(160,90,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
        if(i>=8)samples.push(performance.now()-start);
    }
    return [samples.sort((a,b)=>a-b), _dbg.submitted?.() ?? _dbg.triangles(), _dbg.triangles()]
}"""


def measure(browser):
    with game(browser) as page:
        page.set_viewport_size({"width": 320, "height": 180})
        page.mouse.click(180, 100)
        page.keyboard.press("m")
        for scene, *args in SCENES:
            if scene == "walk":
                page.keyboard.down("w")
            times, submitted, total = page.evaluate(MEASURE, args)
            if scene == "walk":
                page.keyboard.up("w")
            print(f"{scene}: median {median(times):.1f} ms, p95 {times[18]:.1f} ms, "
                  f"last frame {submitted}/{total} static triangles", flush=True)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"])
        measure(browser)
        browser.close()
