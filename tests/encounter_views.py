"""Capture staged views and dynamic geometry counts from the source game."""
import os
import shutil
import sys
from pathlib import Path
from gameplay import game, sync_playwright

SCENES = [('Knight', 1), ('Bishop', 4), ('Lurker', 7), ('Leviathan', 9),
          ('Golem', 11), ('Eye', 13), ('Keg', 1), ('Cache', 1)]
STAGE = """([name,f])=>{
    const d=_dbg;
    d.go('ember',f);
    const prop=name=='Keg'||name=='Cache';
    const e=prop ? d.props().find(p=>!!p.cache==(name=='Cache')) :
        d.guardian()||d.e().find(e=>e.variant);
    for(let i=0;i<16;i++){
        let a=i*Math.PI/8,x=e.x+Math.sin(a)*2.2,z=e.z+Math.cos(a)*2.2;
        if(!d.ok(x,z,e.x,e.z)) continue;
        d.tp(x,z,-a);
        if(!prop){e.on=1;e.cd=.38;e.a=Math.atan2(x-e.x,e.z-z)}
        tick(2);
        document.getElementById('ban').style.display='none';
        return [d.animation().vertices,d.submitted()]
    }
    throw Error(name)
}"""

if __name__ == '__main__':
    dest = Path(sys.argv[1] if len(sys.argv)>1 else 'catacombs-views/encounters')
    dest.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or shutil.which('chromium'),
                                   args=['--enable-unsafe-swiftshader'])
        with game(browser) as p:
            p.set_viewport_size({'width':960,'height':540})
            p.mouse.click(240,160)
            for name,f in SCENES:
                print(name,p.evaluate(STAGE,[name,f]),flush=True)
                p.screenshot(path=str(dest/(name+'.png')))
        browser.close()
