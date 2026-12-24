"""Render a matched 16-second Web Audio encounter for each region in both builds."""
import base64
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from unittest.mock import patch

import gameplay

REFERENCE = "0f26317"
SCENES = [(2, "abbey"), (7, "cistern"), (12, "crucible")]
# Drive the game's interval with the offline audio clock. Native suspend/resume
# keeps source lifetimes, compressor behaviour and reverb in the render.
CLOCK = """
let seedAudio=117;
Math.random=()=>((seedAudio=Math.imul(1664525,seedAudio)+1013904223>>>0)/4294967296);
window.AudioContext=class extends OfflineAudioContext{
  constructor(){super(2,48000*16,48000);window.ac=this}
};
window.setInterval=(fn,ms)=>{window.job=fn;window.period=ms;return 1};
"""
RENDER = """async floor=>{
  const d=_dbg;
  d.go('ember',floor);
  const actors=d.e(),ghoul={...actors[0],t:0,hp:3,on:1,cd:.9};
  actors.length=0;
  const exit=d.exit();
  let lane;
  for(let i=1;i<39&&!lane;i++)for(let j=1;j<34;j++){
    if(Array.from({length:6},(_,k)=>d.open(i,j+k)&&!(i==exit.cx&&j+k==exit.cz)).every(Boolean)){
      lane=[i+.5,j+.5];break
    }
  }
  const [x,z]=lane;
  d.tp(x,z,Math.PI);
  const pauses=[];
  for(let ms=10;ms<16000;ms+=10)pauses.push(ac.suspend(ms/1000));
  const rendered=ac.startRendering();
  let peakPressure=0,next=period;
  for(let i=0;i<pauses.length;i++){
    await pauses[i];
    const ms=(i+1)*10;
    if(ms==5200)actors.push({...ghoul,x,z:z+4.5});
    if(ms==6600)d.fire();
    if(ms==1600||ms==2140||ms==2680||ms==12000||ms==12540)d.walk(0,0,.35);
    d.step(.01);
    if(ms>=next){job();next+=period}
    if(d.score)peakPressure=Math.max(peakPressure,d.score().pressure);
    await ac.resume()
  }
  const audio=await rendered,channels=[audio.getChannelData(0),audio.getChannelData(1)];
  const pcm=new Int16Array(audio.length*2);
  let peak=0;
  for(let i=0;i<audio.length;i++)for(let c=0;c<2;c++){
    const a=channels[c][i];if(!Number.isFinite(a))throw Error('nonfinite sample');
    peak=Math.max(peak,Math.abs(a));
    pcm[2*i+c]=Math.round(32767*Math.min(1,i/480,(audio.length-i)/12000)*Math.max(-1,Math.min(1,a)))
  }
  const bytes=new Uint8Array(pcm.buffer);
  let data='';
  for(let i=0;i<bytes.length;i+=16384)data+=String.fromCharCode(...bytes.subarray(i,i+16384));
  return {data:btoa(data),peak,peakPressure,score:d.score?.(),kills:d.s().kills}
}"""


def render(browser, root, dest, version):
    with patch.object(gameplay, "ROOT", root), patch.object(gameplay, "INSTRUMENT", gameplay.INSTRUMENT + CLOCK):
        for floor, name in SCENES:
            with gameplay.game(browser) as page:
                page.mouse.click(240, 160)
                result = page.evaluate(RENDER, floor)
                data = base64.b64decode(result.pop("data"))
                print(version, name, result, flush=True)
                assert result["kills"] == 1 and 0 < result["peak"] < .95
                if version == "after":
                    assert result["peakPressure"] == 1 and result["score"]["pressure"] == 0
                with wave.open(str(dest / f"{name}-{version}.wav"), "wb") as audio:
                    audio.setparams((2, 2, 48000, 0, "NONE", ""))
                    audio.writeframes(data)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "catacombs-views/audio")
    out.mkdir(parents=True, exist_ok=True)
    with gameplay.sync_playwright() as pw, tempfile.TemporaryDirectory() as folder:
        baseline = Path(folder)
        (baseline / "index.html").write_bytes(subprocess.check_output(
            ["git", "show", f"{REFERENCE}:index.html"], cwd=gameplay.ROOT))
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"])
        render(browser, baseline, out, "before")
        render(browser, gameplay.ROOT, out, "after")
        browser.close()
