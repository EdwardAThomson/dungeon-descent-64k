"""Run with python3 tests/gameplay.py after building, or import game for scripted runs."""

import os
import shutil
import unittest
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "dist/game.zip"

# Advance the real game loop on demand so slow GPUs cannot change input timing.
# Observe the first Web Audio gain node, which controls the master volume.
INSTRUMENT = """
let nextFrame, now = 0;
window.requestAnimationFrame = callback => { nextFrame = callback };
window.tick = (frames = 1) => {
    for (let i = 0; i < frames; i++) nextFrame(now += 40);
};
const createGain = AudioContext.prototype.createGain;
AudioContext.prototype.createGain = function() {
    const gain = createGain.call(this);
    window.masterGain ??= gain.gain;
    return gain;
};
"""


@contextmanager
def game(browser, seed="ember", packed=False, timezone=None):
    """Yield a fresh Playwright page. Use page.evaluate('tick()') to advance 40 ms."""
    if packed:
        with ZipFile(ARCHIVE) as archive:
            html = archive.read("index.html")
    else:
        html = (ROOT / "index.html").read_bytes()
    page = browser.new_page(timezone_id=timezone, viewport={"width": 480, "height": 320})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        page.add_init_script(INSTRUMENT)
        page.route("http://localhost/**", lambda route: route.fulfill(
            body=html, content_type="text/html; charset=utf-8"))
        page.goto(f"http://localhost/index.html#{seed}")
        if errors:
            raise AssertionError(errors)
        page.evaluate("tick()")
        yield page
        gl_error = page.evaluate("document.querySelector('#c').getContext('webgl2').getError()")
        if errors or gl_error:
            raise AssertionError(f"Page errors {errors}, WebGL error {gl_error}")
    finally:
        page.close()


def set_utc(page, instant):
    # Only override the wall clock. Playwright's clock also replaces the
    # animation frame callback that the harness uses for deterministic steps.
    page.evaluate("""instant=>{
        if(!window.realDate)window.realDate=Date;
        window.Date=class extends realDate{
            constructor(...args){super(...(args.length?args:[instant]))}
            static now(){return realDate.parse(instant)}
        }
    }""", instant)


class Gameplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = playwright.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"])
        cls.addClassCleanup(cls.browser.close)

    def test_archive(self):
        self.assertLessEqual(ARCHIVE.stat().st_size, 64 * 1024)
        with ZipFile(ARCHIVE) as archive:
            self.assertEqual(archive.read("index.html"), (ROOT / "dist/index.html").read_bytes())

    def test_controls(self):
        for packed in (False, True):
            with self.subTest(packed=packed), game(self.browser, packed=packed) as page:
                js = page.evaluate
                keys = page.keyboard
                self.assertEqual(js("!!window._dbg"), not packed)
                self.assertIn("seed ember", page.text_content("#msg"))
                self.assertIn("Optional Hunt", page.text_content("#msg"))
                js("window.ms=5000;performance.now=()=>window.ms")
                keys.down("m")
                keys.down("m")
                keys.up("m")
                page.mouse.click(240, 160)
                js("ms+=61000;tick(2)")
                self.assertIn("1:01", page.text_content("#sub"))
                self.assertIn("KILLS 0/105", page.text_content("#sub"))
                self.assertFalse(page.is_visible("#msg"))
                self.assertIn("MUTED", page.text_content("#sub"))
                self.assertEqual(js("masterGain.value"), 0)
                keys.press("m")
                self.assertGreater(js("masterGain.value"), 0)

                # Let the browser dispatch the asynchronous unlock before resuming.
                js("""window.unlocked=document.pointerLockElement ?
                    new Promise(resolve=>document.addEventListener('pointerlockchange',
                        ()=>resolve(true),{once:true})) : true;void 0""")
                keys.down("p")
                keys.down("p")
                keys.up("p")
                js("window.unlocked")
                self.assertIn("PAUSED", page.text_content("#msg"))
                keys.press("p")
                self.assertFalse(page.is_visible("#msg"))

                length = js("history.length")
                keys.down("n")
                seed = js("location.hash.slice(1)")
                keys.down("n")
                keys.up("n")
                self.assertNotEqual(seed, "ember")
                self.assertEqual(js("history.length"), length)
                self.assertEqual(js("location.hash"), "#" + seed)
                self.assertIn("seed " + seed, page.text_content("#msg"))
                js("location.hash = 'torch'")
                page.wait_for_function("document.querySelector('#msg').textContent.includes('seed torch')",
                                       polling=50, timeout=3000)
                page.go_back()
                page.wait_for_function("s => document.querySelector('#msg').textContent.includes('seed '+s)",
                                       arg=seed, polling=50, timeout=3000)

    def test_music_controls(self):
        for packed in (False, True):
            with self.subTest(packed=packed), game(self.browser, packed=packed) as page:
                press = page.keyboard.press
                press("b")
                self.assertIn("B music off", page.inner_text("#msg"))
                page.mouse.click(240, 160)
                page.evaluate("tick(2)")
                self.assertIn("MUSIC OFF", page.inner_text("#sub"))
                self.assertGreater(page.evaluate("masterGain.value"), 0)
                press("Escape")
                press("b")
                self.assertIn("B music on", page.inner_text("#msg"))
                press("p")
                page.evaluate("tick(2)")
                self.assertNotIn("MUSIC OFF", page.inner_text("#sub"))

    def test_score_lifecycle(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            js = page.evaluate
            for floor, zone in [(2, 0), (7, 1), (12, 2)]:
                js("f=>_dbg.deep(f)", floor)
                page.wait_for_function("_dbg.score().beat>0", polling=25)
                self.assertEqual(js("_dbg.score().zone"), zone)
                page.keyboard.press("Escape")
                frozen = js("_dbg.score()")
                self.assertFalse(frozen["active"])
                self.assertEqual(frozen["voices"], 0)
                page.wait_for_timeout(470)
                self.assertEqual(frozen, js("_dbg.score()"))
                page.keyboard.press("p")
                page.wait_for_function("n=>_dbg.score().beat>n", arg=frozen["beat"], polling=25)
            page.keyboard.press("Escape")
            page.keyboard.press("t")
            self.assertFalse(js("_dbg.score().active"))

    def test_pause_menu(self):
        for packed in (False, True):
            with self.subTest(packed=packed), game(self.browser, packed=packed) as page:
                js = page.evaluate
                press = page.keyboard.press
                msg = lambda: page.text_content("#msg")

                def select(label):
                    box = page.locator("button", has_text=label).bounding_box()
                    self.assertIsNotNone(box)
                    page.mouse.click(box["x"] + box["width"]/2, box["y"] + box["height"]/2)

                js("window.ms=5000;performance.now=()=>ms")
                js("document.querySelector('#c').requestPointerLock=()=>Promise.reject();void 0")
                page.mouse.click(240, 160)
                js("ms+=12000")
                press("Escape")
                self.assertIn("Seed ember · Floor 1 · 0:12.00", msg())
                self.assertIn("100 HP · 0 kills", msg())
                self.assertIn("WASD", msg())
                self.assertEqual(page.locator("button").count(), 6)
                select("Sensitivity")
                self.assertIn("1.5×", msg())
                select("Graphics")
                self.assertIn("Graphics Low", msg())
                select("Sound")
                self.assertIn("Sound Off", msg())
                self.assertEqual(js("masterGain.value"), 0)
                js("ms+=45000;tick(2)")
                select("Resume")
                js("ms+=1000;tick(2)")
                self.assertIn("0:13", page.text_content("#sub"))
                page.keyboard.down("w")
                page.keyboard.down("Space")
                js("dispatchEvent(new Event('blur'));dispatchEvent(new Event('focus'))")
                self.assertIn("PAUSED", msg())
                press("Escape")
                if not packed:
                    before = js("_dbg.s()")
                    js("_dbg.step(.04)")
                    self.assertEqual(before, js("_dbg.s()"))
                    self.assertLessEqual(js("_dbg.combat().cool"), 0)
                    js("_dbg.deep(7)")
                page.keyboard.up("w")
                page.keyboard.up("Space")
                press("p")
                select("Restart")
                press("p")
                self.assertIn("Seed ember · Floor 1 · 0:00.00", msg())
                self.assertIn("1.5×", msg())
                select("Return to title")
                self.assertIn("DUNGEON DESCENT 64K", msg())
                self.assertEqual(js("location.hash"), "#ember")
                self.assertEqual(page.locator("button").count(), 0)

    def test_free_mouse_and_turn_keys(self):
        with game(self.browser) as page:
            js = page.evaluate
            mouse = page.mouse
            js("document.querySelector('#c').requestPointerLock=()=>Promise.reject();void 0")
            mouse.click(240, 160)
            js("_dbg.e().length=0")
            yaw = js("_dbg.s().ya")
            mouse.down()
            mouse.move(410, 160, steps=5)
            js("_dbg.step(.04)")
            mouse.up()
            self.assertGreater(js("_dbg.s().ya") - yaw, .9)
            self.assertLessEqual(js("_dbg.combat().cool"), 0)
            mouse.click(410, 160)
            self.assertGreater(js("_dbg.combat().cool"), 0)
            yaw = js("_dbg.s().ya")
            page.keyboard.down("e")
            js("_dbg.step(.04)")
            first = js("_dbg.s().ya") - yaw
            js("_dbg.step(.04);_dbg.step(.04)")
            yaw = js("_dbg.s().ya")
            js("_dbg.step(.04)")
            self.assertGreater(js("_dbg.s().ya") - yaw, first * 1.5)
            page.keyboard.up("e")
            yaw = js("_dbg.s().ya")
            js("_dbg.step(.04)")
            self.assertEqual(js("_dbg.s().ya"), yaw)
            page.keyboard.down("q")
            js("_dbg.step(.04)")
            self.assertAlmostEqual(yaw - js("_dbg.s().ya"), first)

    def test_captured_mouse(self):
        with game(self.browser) as page:
            js = page.evaluate
            page.mouse.click(240, 160)
            page.wait_for_function("document.pointerLockElement!==null", polling=50, timeout=3000)
            yaw = js("_dbg.s().ya")
            js("dispatchEvent(new MouseEvent('mousemove',{movementX:100}))")
            self.assertGreater(js("_dbg.s().ya") - yaw, .3)
            self.assertEqual(js("_dbg.combat().cool"), 0)
            page.mouse.down()
            self.assertGreater(js("_dbg.combat().cool"), 0)
            js("document.exitPointerLock()")
            page.wait_for_function("!document.pointerLockElement", polling=50)
            page.wait_for_function("_dbg.s().state=='pause'", polling=50)
            page.mouse.up()
            page.keyboard.press("p")
            js("_dbg.e().length=0;for(let i=0;i<18;i++)_dbg.step(.04)")
            self.assertLessEqual(js("_dbg.combat().cool"), 0)

    def test_daily_utc_and_shared_links(self):
        snapshots = []
        for packed in (False, True):
            for zone in ("Pacific/Honolulu", "Pacific/Kiritimati"):
                with self.subTest(packed=packed, zone=zone), game(
                        self.browser, packed=packed, timezone=zone) as page:
                    js = page.evaluate
                    press = page.keyboard.press
                    set_utc(page, "2028-02-29T23:59:59Z")
                    self.assertIn("Y daily dungeon", page.text_content("#msg"))
                    press("y")
                    self.assertEqual(js("location.hash"), "#20280229")
                    self.assertIn("2028-02-29 UTC", page.text_content("#msg"))
                    page.mouse.click(240, 160)
                    js("tick(2)")
                    self.assertIn("DAILY 20280229", page.text_content("#sub"))
                    if not packed:
                        snapshots.append(js("[_dbg.s(), _dbg.exit(), _dbg.e()]"))
                    set_utc(page, "2028-03-01T00:00:01Z")
                    press("y")
                    self.assertEqual(js("location.hash"), "#20280229")
                    press("p")
                    press("y")
                    self.assertIn("PAUSED", page.text_content("#msg"))
                    page.reload()
                    self.assertIn("2028-02-29 UTC", page.text_content("#msg"))
                    if not packed:
                        page.mouse.click(240, 160)
                        js("tick(2)")
                        self.assertEqual(js("[_dbg.s(), _dbg.exit(), _dbg.e()]"), snapshots[0])
                        page.reload()
                    set_utc(page, "2028-03-01T00:00:01Z")
                    press("y")
                    self.assertEqual(js("location.hash"), "#20280301")
                    press("n")
                    self.assertRegex(js("location.hash"), r"^#[a-z0-9]{5}$")
                    self.assertIn("DUNGEON DESCENT 64K", page.text_content("#msg"))
        self.assertEqual(snapshots[0], snapshots[1])

    def test_daily_midnight_retry_and_records(self):
        with game(self.browser) as page:
            js = page.evaluate
            set_utc(page, "2026-12-31T23:59:59Z")
            page.keyboard.press("y")
            page.mouse.click(240, 160)
            start = js("_dbg.s()")
            set_utc(page, "2027-01-01T00:00:01Z")
            js("""()=>{
                const {x,z}=_dbg.s(), list=_dbg.e(), template=list[0];
                list.length=0;
                for(let i=0;i<10;i++)list.push({...template,x,z,t:0,on:1,cd:0});
                _dbg.step(.04)
            }""")
            self.assertEqual(js("_dbg.s().state"), "dead")
            page.mouse.click(240, 160)
            self.assertEqual(js("_dbg.s()"), start)
            self.assertEqual(js("location.hash"), "#20261231")
            js("""()=>{
                const d=_dbg;
                d.deep(13);
                const {cx,cz}=d.exit(),e=d.guardian();
                d.e().length=1;
                Object.assign(e,{x:cx+.5,z:cz+.1,hp:3});
                d.tp(cx+.5,cz+.5,0);d.fire();d.step(.04)
            }""")
            self.assertEqual(js("_dbg.s().state"), "win")
            self.assertGreater(js("+localStorage['dd1:20261231']"), 0)
            page.reload()
            self.assertIn("Best ", page.text_content("#msg"))
            set_utc(page, "2027-01-01T00:00:01Z")
            page.keyboard.press("y")
            self.assertEqual(js("location.hash"), "#20270101")
            self.assertNotIn("Best ", page.text_content("#msg"))
            js("Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}})")
            page.keyboard.press("y")
            self.assertIn("2027-01-01 UTC", page.text_content("#msg"))

    def test_hunt_records(self):
        with game(self.browser, seed="20280229") as page:
            js = page.evaluate
            js("window.ms=5000;performance.now=()=>window.ms")

            def win(kills, duration):
                page.mouse.click(240, 160)
                self.assertEqual(js("_dbg.s().kills"), 0)
                # Cluster weakened enemies at the exit. The guardian dies last.
                js("""([count, duration])=>{
                    ms+=duration;
                    const d=_dbg;
                    d.deep(13);
                    const {cx,cz}=d.exit(), e=d.guardian(), list=d.e();
                    Object.assign(e,{x:cx+.5,z:cz+.1,hp:3});
                    list.length=0;
                    while(list.length<count-1)list.push({...e,hp:1});
                    list.push(e);
                    d.tp(cx+.5,cz+.5,0);d.fire();d.step(.04);
                }""", [kills, duration])
                self.assertEqual(js("_dbg.s().state"), "win")
                self.assertEqual(js("_dbg.s().kills"), kills)
                return page.text_content("#msg")

            self.assertNotIn("Hunt complete", win(104, 50000))
            self.assertIsNone(js("localStorage.getItem('dd1:20280229:h')"))
            self.assertIn("Hunt complete · New best", win(105, 70000))
            self.assertIn("Hunt complete · Best 1:10.00", win(106, 72000))
            self.assertIn("Hunt complete · New best", win(105, 60000))
            self.assertEqual(js("localStorage['dd1:20280229']"), "50000")
            self.assertEqual(js("localStorage['dd1:20280229:h']"), "60000")
            page.reload()
            self.assertIn("105+ kills · Best 1:00.00", page.text_content("#msg"))

    def test_run_timer(self):
        with game(self.browser) as page:
            js = page.evaluate
            js("window.ms=5000;performance.now=()=>window.ms")
            def click():
                page.mouse.click(240, 160)

            press = page.keyboard.press
            def win():
                return js("""()=>{
                    const d=_dbg;
                    d.deep(13);
                    const {cx,cz}=d.exit(),e=d.guardian();
                    d.e().length=1;
                    Object.assign(e,{x:cx+.5,z:cz+.1,hp:3});
                    d.tp(cx+.5,cz+.5,0);d.fire();d.step(.04);
                    return document.querySelector('#msg').textContent
                }""")
            click()
            js("ms+=10000")
            press("p")
            js("ms+=30000")
            press("p")
            js("""()=>{
                ms+=20000;_dbg.deep(3);
                const {cx,cz}=_dbg.exit();_dbg.tp(cx+.5,cz+.5);_dbg.step(.04);
                ms+=45000;
            }""")
            self.assertEqual(js("_dbg.s().state"), "choose")
            press("2")
            js("ms+=31230")
            self.assertIn("1:01.23 · New best", win())
            click()
            js("ms+=72000")
            self.assertIn("1:12.00 · Best 1:01.23", win())
            click()
            js("ms+=59999")
            self.assertIn("0:59.99 · New best", win())
            self.assertEqual(js("localStorage['dd1:ember']"), "59999")
            click()
            js("""()=>{
                const {x,z}=_dbg.s(), list=_dbg.e(), template=list[0];
                list.length=0;
                for(let i=0;i<10;i++)list.push({...template,x,z,t:0,on:1,cd:0});
                _dbg.step(.04)
            }""")
            self.assertEqual(js("_dbg.s().state"), "dead")
            self.assertEqual(js("localStorage['dd1:ember']"), "59999")
            js("location.hash='torch'")
            page.wait_for_function("_dbg.s().state=='title'", polling=50)
            click()
            js("ms+=81000")
            self.assertIn("1:21.00 · New best", win())
            self.assertEqual(js("localStorage['dd1:ember']"), "59999")
            click()
            js("Storage.prototype.setItem=()=>{throw Error('full')};ms+=50000")
            self.assertIn("0:50.00", win())
            self.assertEqual(js("localStorage['dd1:torch']"), "81000")
            click()
            js("Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}});ms+=13200")
            self.assertIn("0:13.20", win())

    def test_level_culling(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            js = page.evaluate
            for floor in (1, 7, 13):
                js("f=>{_dbg.deep(f);_dbg.e().length=0;tick()}", floor)
                full = js("_dbg.triangles()")
                submitted = js("_dbg.submitted()")
                self.assertGreater(submitted, 0)
                self.assertLess(submitted, full)
                # Change cells, rebuild the mesh in place and check both views.
                js("()=>{const {cx,cz}=_dbg.exit();_dbg.tp(cx+.5,cz-.5);tick()}")
                current = js("_dbg.submitted()")
                page.keyboard.press("g")
                js("tick()")
                self.assertLessEqual(js("_dbg.submitted()"), current)
                page.keyboard.press("g")
                js("tick()")
                self.assertEqual(js("_dbg.submitted()"), current)

    def test_region_transitions(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            for floor, name, passes in [
                (4, "SUNFALL ABBEY", 2), (5, "DROWNED CISTERN", 2),
                (9, "DROWNED CISTERN", 2), (10, "IRON CRUCIBLE", 1),
                (13, "IRON CRUCIBLE", 1), (1, "SUNFALL ABBEY", 2)
            ]:
                draws = page.evaluate("""f=>{
                    const gl=document.querySelector('#c').getContext('webgl2');
                    const draw=gl.drawElements;
                    let n=0;
                    gl.drawElements=function(...args){n++;return draw.apply(gl,args)};
                    try{_dbg.deep(f);tick()}finally{gl.drawElements=draw}
                    return n
                }""", floor)
                self.assertEqual(draws, passes)
                self.assertIn(name, page.text_content("#fl"))
                if floor == 13:
                    self.assertIn("DEFEAT THE GOLDEN EYE", page.text_content("#ban"))

    def test_graphics_switch(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            js = page.evaluate
            js("_dbg.fire()")
            snapshot = "[_dbg.s(),_dbg.combat(),_dbg.e()]"
            before = js(snapshot)
            full = js("_dbg.triangles()")
            page.keyboard.press("g")
            self.assertLess(js("_dbg.triangles()"), full)
            self.assertEqual(js(snapshot), before)
            js("tick()")
            page.keyboard.press("g")
            self.assertEqual(js("_dbg.triangles()"), full)
            js("tick()")

    def test_optional_relics(self):
        with game(self.browser) as page:
            js = page.evaluate
            key = "_dbg.recordKey(':h')"
            self.assertEqual(js(key), "dd1:ember:h")
            page.keyboard.press("6")
            self.assertEqual(js(key), "dd1:ember:relic6:h")
            page.keyboard.press("6")
            self.assertEqual(js(key), "dd1:ember:h")
            page.keyboard.press("6")
            page.mouse.click(240, 160)
            damage = js("""()=>{
                const d=_dbg, es=d.e(), template=es[0];
                d.tp(20.5,6.5,Math.PI);
                return Array.from({length:4},()=>{
                    es.length=0;
                    // Impact at (20.45,6.8). The lateral offset puts 8.5 just outside radius 1.7.
                    for(const z of [7,8.15,8.5])es.push({...template,x:20.5,z,t:0,hp:9});
                    d.fire();d.step(.04);
                    return [es[1].hp,es[2].hp]
                })
            }""")
            self.assertEqual(damage, [[9, 9], [9, 9], [8, 9], [9, 9]])
            page.keyboard.press("Escape")
            page.keyboard.press("t")
            page.keyboard.press("7")
            self.assertEqual(js(key), "dd1:ember:relic7:h")
            page.mouse.click(240, 160)
            page.keyboard.press("6")
            js("_dbg.hurt(110)")
            self.assertEqual(js("_dbg.s().hp"), 25)
            js("_dbg.deep(2);_dbg.hurt(110)")
            self.assertEqual(js("_dbg.s().state"), "dead")
            page.mouse.click(240, 160)
            js("_dbg.hurt(110)")
            self.assertEqual(js("_dbg.s().hp"), 25)

    def test_fallen_actor_lifetime(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            js = page.evaluate
            js("""()=>{
                const d=_dbg, es=d.e();
                d.tp(20.5,6.5,Math.PI);
                es.length=1;
                Object.assign(es[0],{x:20.5,z:7,t:0,hp:3});
                d.fire();tick()
            }""")
            self.assertEqual(js("[_dbg.s().kills,_dbg.e().length,_dbg.animation().fallen]"), [1, 0, 1])
            page.keyboard.press("Escape")
            paused = js("_dbg.animation().time")
            js("tick(2)")
            self.assertEqual(js("_dbg.animation().time"), paused)
            page.keyboard.press("p")
            js("for(let i=0;i<22;i++)_dbg.step(.04);tick()")
            self.assertEqual(js("_dbg.animation().fallen"), 0)
            self.assertEqual(js("_dbg.s().kills"), 1)
            js("_dbg.deep(2)")
            self.assertEqual(js("_dbg.animation().time"), 0)

    def test_cast_and_splash(self):
        with game(self.browser) as page:
            js = page.evaluate
            page.mouse.click(240, 160)
            # A straight section of ember, floor 1. Aim along +Z.
            js("""() => {
                _dbg.e().length=0;
                _dbg.tp(20.5,6.5,Math.PI);
            }""")
            page.keyboard.down("Space")
            js("tick()")
            cast = js("_dbg.combat()")
            self.assertEqual(cast["kick"], 1)
            self.assertEqual(len(cast["balls"]), 1)
            self.assertAlmostEqual(cast["balls"][0]["z"], 7.12)
            js("for(let i=0;i<14;i++)_dbg.step(.04)")
            self.assertEqual(js("_dbg.combat().kick"), 0)
            self.assertEqual(js("_dbg.combat().balls.length"), 1)
            js("_dbg.step(.04)")
            self.assertEqual(js("_dbg.combat().balls.length"), 2)
            page.keyboard.up("Space")

            # Cast into a side wall from the centre, then from touching distance.
            for x in (20.5, 20.76):
                result = js("""x=>{
                    _dbg.deep(1);_dbg.e().length=0;
                    _dbg.tp(x,7.5,Math.PI/2);
                    _dbg.fire();_dbg.step(.04);return _dbg.combat()
                }""", x)
                self.assertFalse(result["balls"])
                self.assertEqual(len(result["booms"]), 1)
                self.assertLess(result["booms"][0]["x"], 21)

            hp = js("""() => {
                _dbg.deep(1);_dbg.tp(20.5,6.5,Math.PI);
                const list=_dbg.e(), template=list[0];
                list.length=0;
                for(const z of [7,7.6,8.5])list.push({...template,x:20.5,z,t:0,hp:3});
                _dbg.fire();_dbg.step(.04);
                return list.map(e=>e.hp)
            }""")
            self.assertEqual(hp, [2, 3])
            self.assertEqual(js("_dbg.s().kills"), 1)

    def test_multicast_damage_per_cast_and_target(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            damage = page.evaluate("""()=>{
                const d=_dbg, es=d.e(), template=es[0];
                d.tp(20.5,6.5,Math.PI);
                es.length=0;
                // Both enemies are within the core of all three explosions.
                for(const z of [7,7.1])
                    es.push({...template,x:20.5,z,t:0,hp:18,on:1,cd:5});
                d.ranks()[2]=1;
                const cast=()=>{
                    d.fire();d.step(.04);
                    return es.map(e=>e.hp);
                };
                const first=cast();
                // Reset positions after monster separation, retaining identities.
                es.forEach((e,i)=>{e.x=20.5;e.z=7+i*.1});
                const second=cast();
                return [first,second,d.combat().booms.length];
            }""")
            self.assertEqual(damage, [[13, 13], [8, 8], 6])

    def test_lifedrain_ranks(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            gains = page.evaluate("""()=>{
                const d=_dbg, es=d.e(), template=es[0];
                d.tp(20.5,6.5,Math.PI);
                es.length=0;
                return [0,1,2,3,4].map(rank=>{
                    d.ranks()[3]=rank;
                    // Take a ten-point melee hit before each kill.
                    es.push({...template,x:20.5,z:6.5,t:0,hp:1,on:1,cd:0});
                    d.step(.04);
                    const hp=d.s().hp;
                    es[0].z=7;
                    d.fire();d.step(.04);
                    return d.s().hp-hp;
                })
            }""")
            self.assertEqual(gains, [0, 2, 3, 4, 5])
            self.assertEqual(page.evaluate("_dbg.s().kills"), 5)

    def test_walk_to_stairs(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            page.keyboard.press("m")
            # Keep the real guardian. Remove ordinary enemies to isolate traversal.
            # Only change heading via tp, never position. Auto-aim and cast using
            # normal cooldowns until the guardian dies, then finish the route.
            for floor in range(1, 14):
                self.assertEqual(page.evaluate("_dbg.s().floor"), floor)
                page.evaluate("""floor => {
                    const d=_dbg, key=(type,code)=>dispatchEvent(new KeyboardEvent(type,{code}));
                    d.e().length=[4,9,13].includes(floor)?1:0;
                    const {cx,cz}=d.exit(), path=d.path(cx,cz);
                    for(let i=0;i<1600;i++){
                        const {x,z,state}=d.s(), j=(z|0)*40+(x|0);
                        if(state!='play'||d.s().floor!=floor)return;
                        const boss=d.guardian();
                        if(boss && d.ok(x,z,boss.x,boss.z) && path[j]==0){
                            key('keydown','Space');
                            for(let t=0;t<250&&d.guardian()&&d.s().state=='play';t++){
                                d.tp(x,z,Math.atan2(boss.x-x,z-boss.z));
                                d.step(.04);
                            }
                            key('keyup','Space');
                            if(d.guardian())throw Error('Guardian survived on '+j+JSON.stringify([boss,d.s(),d.ranks()]));
                            if(d.s().state!='play'||d.s().floor!=floor)return;
                        }
                        const offset=[1,-1,40,-40].find(k=>path[j+k]==path[j]-1);
                        if(!offset)throw Error('No step at '+j);
                        const code=({1:'KeyD','-1':'KeyA',40:'KeyS','-40':'KeyW'})[offset];
                        d.tp(x,z,0);
                        key('keydown',code);
                        for(let k=0;k<8&&d.s().floor==floor;k++)d.step(1/24);
                        key('keyup',code);
                    }
                    throw Error('Route exceeded the grid size')
                }""", floor)
                if floor in (3, 6, 9, 12):
                    page.keyboard.press("3" if floor == 3 else "2")
            self.assertEqual(page.evaluate("_dbg.s().state"), "win")
            self.assertEqual(page.evaluate("_dbg.s().kills"), 3)

    def test_point_blank_cast(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            self.assertEqual(page.evaluate("""()=>{
                const d=_dbg;d.go('torch',4);
                const e=d.guardian();d.e().length=1;
                d.tp(e.x,e.z,0);d.fire();d.step(.04);
                return e.hp
            }"""), 6)

    def test_regional_attacks(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            result = page.evaluate("""()=>{
                const d=_dbg,stage=(f,r)=>{
                    d.go('ember',f);
                    const e=d.e().find(e=>e.variant);
                    d.e().splice(0,d.e().length,e);d.props().length=0;
                    d.tp(20.5,6.5,Math.PI);
                    Object.assign(e,{x:20.5,z:6.5+r,on:1,a:0,cd:0});
                    return e
                };
                // Use the same open lane on floor one for each attack.
                const knight=stage(1,1);
                d.fire();for(let i=0;i<3;i++)d.step(.04);
                const pattern=(variant,dodge)=>{
                    const e=stage(1,variant==2?2:1),before=d.s().hp;
                    Object.assign(e,{variant,t:variant==2?2:0,guard:false});
                    d.step(.04);
                    const warning=(e.rush||e.slam)>0;
                    if(dodge)d.tp(20.5,9.5,0);
                    for(let i=0;i<17;i++)d.step(.04);
                    return [warning,before-d.s().hp]
                };
                return [knight.guard,knight.hp,pattern(2,false),pattern(3,false),pattern(3,true)]
            }""")
            self.assertEqual(result, [False, 2, [True, 12], [True, 17], [True, 0]])

    def test_regional_volleys(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            for floor, counts in [(4, [2, 1]), (9, [8, 8])]:
                self.assertEqual(page.evaluate("""floor=>{
                    const d=_dbg;d.deep(floor);
                    const e=d.guardian();d.e().length=1;
                    d.tp(e.x+.7,e.z,0);
                    return [0,1].map(()=>{
                        d.combat().shots.length=0;
                        Object.assign(e,{on:1,cd:.02});
                        d.step(.04);
                        return d.combat().shots.length
                    });
                }""", floor), counts)

    def test_guardian_volley_and_spell_effects(self):
        with game(self.browser) as page:
            page.mouse.click(240, 160)
            js = page.evaluate
            # Keep only the guardian and place a clear shot along an open axis.
            def volley(hp):
                return js("""hp=>{
                    const d=_dbg;d.deep(13);
                    const e=d.guardian();d.e().length=1;
                    Object.assign(e,{on:1,hp,cd:.02});
                    d.tp(e.x+.7,e.z,0);
                    d.step(.04);
                    const shots=d.combat().shots;
                    return [e.cd,shots.length,new Set(shots.map(s=>s.vz)).size]
                }""", hp)
            self.assertEqual(volley(18), [2, 3, 3])
            self.assertEqual(volley(8), [1.5, 3, 3])
            # Use a controlled hit to verify Inferno, Frost and healing on kill.
            result = js("""()=>{
                const d=_dbg;d.deep(1);d.tp(20.5,6.5,Math.PI);
                const e=d.e()[0];d.e().length=0;
                d.e().push({...e,x:20.5,z:6.5,on:1,t:0,cd:0,hp:3});
                d.step(.04);
                d.e().length=0;
                d.ranks().splice(0,5,1,1,0,1,1);
                for(const z of [7,7.9])d.e().push({...e,x:20.5,z,t:0,hp:3});
                d.fire();d.step(.04);
                return [d.s().hp,d.e()[0].hp,d.e()[0].slow,d.combat().cool]
            }""")
            self.assertEqual(result[:2], [92, 2])
            self.assertAlmostEqual(result[2], .96)
            self.assertAlmostEqual(result[3], .51)
            self.assertEqual(js("""()=>{
                _dbg.deep(1);_dbg.tp(20.5,6.5,Math.PI);
                _dbg.ranks()[2]=1;_dbg.fire();
                return new Set(_dbg.combat().balls.map(b=>b.vx)).size
            }"""), 3)

    def test_retry_and_victory(self):
        with game(self.browser) as page:
            js = page.evaluate
            page.mouse.click(240, 160)
            start = js("_dbg.s()")
            self.assertEqual(start["state"], "play")
            # Fire as ten ghouls strike so hand animation, cooldown and damage overlap death.
            js("""() => {
                const {x,z} = _dbg.s(), enemies = _dbg.e();
                // Put the attackers behind the mage, within melee range but outside the cast.
                _dbg.tp(x,z,0);
                const ghoul = {...enemies[0], x,z:z+.55,t:0,on:1,cd:0,hp:3};
                enemies.length = 0;
                for (let i=0; i<10; i++) enemies.push({...ghoul});
            }""")
            page.keyboard.down("Space")
            js("tick()")
            page.keyboard.up("Space")
            self.assertEqual(js("_dbg.s().state"), "dead")
            page.mouse.click(240, 160)
            self.assertEqual(js("_dbg.s()"), start)
            self.assertEqual(js("_dbg.ranks()"), [0]*5)
            self.assertEqual(js("_dbg.combat()"), dict(balls=[], booms=[], cool=0, kick=0, shots=[]))
            # Put a target directly ahead and fire on the very first retry frame.
            js("""() => {
                const {x,z} = _dbg.s();
                _dbg.tp(x,z,0);
                Object.assign(_dbg.e()[0], {x,z:z-.4,hp:1});
            }""")
            page.keyboard.down("Space")
            js("tick()")
            page.keyboard.up("Space")
            self.assertEqual(js("_dbg.s().kills"), 1)
            self.assertEqual(js("document.querySelector('#hurt').style.opacity"), "0")

            for floor in range(1, 14):
                self.assertEqual(js("_dbg.s().floor"), floor)
                js("""() => {
                    const {cx,cz} = _dbg.exit();
                    _dbg.tp(cx+.5,cz+.5);
                    tick();
                }""")
                if floor in (4, 9):
                    self.assertEqual(js("_dbg.s().floor"), floor)
                    self.assertEqual(js("_dbg.guardian().hp"), 9 if floor == 4 else 12)
                    self.assertEqual(js("_dbg.s().state"), "play")
                    js("""()=>{
                        const d=_dbg,e=d.guardian(),{x,z}=d.s();
                        d.e().length=1;
                        Object.assign(e,{x,z:z-.4,hp:3});
                        d.tp(x,z,0);d.fire();tick()
                    }""")
                    self.assertIsNone(js("_dbg.guardian()"))
                if floor in (3, 6, 9, 12):
                    self.assertEqual(js("_dbg.s().state"), "choose")
                    before = js("_dbg.combat()")
                    page.mouse.click(240, 160)
                    js("tick()")
                    self.assertEqual(js("_dbg.combat()"), before)
                    if floor > 3:
                        page.keyboard.press("3")
                        self.assertEqual(js("_dbg.s().state"), "choose")
                    page.keyboard.press({3:"3",6:"1",9:"2",12:"4"}[floor])
                    self.assertEqual(js("_dbg.s().state"), "play")
            self.assertEqual(js("_dbg.ranks()"), [1,1,1,1,0])
            self.assertEqual(js("_dbg.guardian().hp"), 18)
            self.assertEqual(js("_dbg.L().find(l=>l.e).k"), [1, .16, .03])
            self.assertEqual(js("_dbg.s().state"), "play")
            # Defeat the guardian on the stairs and check that the lock releases.
            js("""()=>{
                const d=_dbg, e=d.guardian(), {x,z}=d.s();
                d.e().length=1;
                Object.assign(e,{x,z:z-.4,hp:3});
                d.tp(x,z,0);d.fire();tick();
            }""")
            self.assertIsNone(js("_dbg.guardian()"))
            self.assertEqual(js("_dbg.L().find(l=>l.e).k"), [.08, .7, .3])
            self.assertEqual(js("_dbg.s().state"), "win")
            page.mouse.click(240, 160)
            self.assertEqual(js("_dbg.s()"), start)
            self.assertEqual(js("_dbg.ranks()"), [0]*5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
