"""Run with python3 tests/props.py against the unpacked game."""

import unittest
import gameplay


class Props(unittest.TestCase):
    setUpClass = classmethod(gameplay.Gameplay.setUpClass.__func__)

    def test_placement(self):
        with gameplay.game(self.browser) as page:
            page.mouse.click(240, 160)
            for floor in (1, 5, 9):
                props = page.evaluate("""f=>{
                    const d=_dbg;
                    d.go('ember',f);
                    const sites=JSON.stringify(d.props()), exit=d.exit();
                    d.go('ember',f);
                    return [sites===JSON.stringify(d.props()),
                        d.props().filter(p=>p.cache).length,
                        d.props().every(p=>d.open(p.x,p.z)&&
                            (p.x<exit.x||p.z<exit.z||p.x>=exit.x+exit.w||p.z>=exit.z+exit.h))]
                }""", floor)
                self.assertEqual(props, [True, 1, True])

    def test_linked_kegs(self):
        with gameplay.game(self.browser) as page:
            page.mouse.click(240, 160)
            result = page.evaluate("""()=>{
                const d=_dbg, enemies=d.e(), target=enemies[0], props=d.props();
                enemies.length=props.length=0;
                d.tp(20.5,6.5,Math.PI);
                // Only the second keg reaches the target.
                enemies.push({...target,x:20.5,z:9.35,t:0,hp:3,guard:false});
                props.push({x:20.5,z:7.18,a:0},{x:20.5,z:8.55,a:0});
                tick();
                d.fire();d.step(.04);
                return [props.length,d.combat().booms.length,d.s().kills,d.s().hp]
            }""")
            self.assertEqual(result, [0, 3, 1, 100])

    def test_cache_waits_until_injured(self):
        with gameplay.game(self.browser) as page:
            page.mouse.click(240, 160)
            result = page.evaluate("""()=>{
                const d=_dbg, props=d.props();
                d.e().length=props.length=0;
                d.tp(20.5,6.5,Math.PI);
                props.push({x:20.5,z:7.1,a:0,cache:true});
                tick();
                d.fire();d.step(.04);
                d.tp(20.5,7.1,Math.PI);
                d.step(.04);d.hurt(20);d.step(.04);d.step(.04);
                return [props.length,d.combat().booms.length,d.s().hp]
            }""")
            self.assertEqual(result, [0, 1, 90])


if __name__ == "__main__":
    unittest.main()
