# Graphics for Dungeon Descent 64K

For the implemented regional enemies, bosses and props, see the [encounter tests and rendering measurements](encounters.md). The proposal below predates these changes.

**Start with a room players can recognise on a return visit.** Build a bell shrine on floor 2 and give the middle floors a visible flood line. Then test whether players can recognise the place and the threat at its centre with the map hidden. Reserve most of the graphics budget for shape, motion and lighting that make that first glimpse memorable.

This study uses [the 64K starting point](../../index.html) at `cb7b215`. The [earlier rendering trials](../research/rendering.md) explain why the current hand and creatures already use tilted normals. Their silhouettes still come from boxes. The existing amber, teal and red gradients provide a natural starting point for three architectural periods. The procedural principle worth borrowing from .kkrieger is to store a small set of construction rules and generate reusable surfaces and shapes locally.

## Proposed allocation

These are **incremental ZIP allowances**, including visual work for gameplay features. They are estimates for planning. Render a small scene before committing each allowance. A compressed program's size can change in unexpected ways when features share code.

| Priority | Work | Bytes | What would justify keeping it |
| --- | --- | ---: | --- |
| 1 | Architecture and landmarks | 5,500 | Players can identify the shrine, exit and ordinary rooms in silhouette |
| 2 | Characters, first-person hand and motion | 5,000 | Players can distinguish an attack from recovery before damage lands |
| 3 | Light selection, contact and atmosphere | 4,000 | Passing projectiles no longer cause distant torch fixtures to disappear |
| 4 | Procedural surfaces and wear | 3,000 | Middle floors look waterlogged even with the colours desaturated |
| 5 | Spell and impact effects | 2,500 | Casts, blocked shots and kills read differently during a volley |
| 6 | Quality controls, instrumentation and fallback paths | 2,000 | Both graphics modes preserve cues and run acceptably on the target hardware |
| | **Total** | **22,000** | Rebuild the complete game against 65,536 bytes |

## First playable scene

For the proposed Hunt detour, start with seed `20270101`, floor 2, tile `(14,24)`. Put the bell's centre at `(14.5,24.5)` in the horizontal plane. Generate a flared bronze shell by revolving five radius/height pairs around a vertical axis with 12 sides. That takes 96 triangles for an open shell. Suspend the lip above eye level, with a dark clapper and a matching circular floor inlay. Keep the centre walkable and check clearance at camera height 0.55. A brass arch on the approach repeats the lip's outline. Leave the green and red stair colours exclusively associated with the exit in this room.

- **Ready** — A broken circle slowly closes on the inlay. Put interaction text in the HUD only when the gameplay system permits activation.
- **Ringing** — Swing the bell around its upper pin. Offset the clapper and send concentric rings across the inlay on the same strike event that starts the sound.
- **Spent** — Leave the clapper still and the circle visibly cracked. State should remain legible with sound muted and colour removed.

Gameplay owns the trigger, rewards and state. Rendering reads the state and strike time. It never advances the combat random stream. On low quality retain the bell silhouette and three inlay states, dropping reflections and particles. Test the view from both the entrance and the path back to the stairs.

## Build a visual language by depth

1. **Floors 1–4, foundry chapel.** Warm stone, black iron hinges, shallow bronze reliefs and paired ribs. Use one profile extrusion helper to generate arch voussoirs, bell mouldings and cast-metal door bands. Echo the bell's broken circle in the approach carvings.
2. **Floors 5–9, drowned galleries.** Use low mineral stains, worn copper tide marks and narrow spillways in the walls. Puddles catch a passing fireball. Distort its highlight with a tiny animated normal offset and attenuate with view angle. Avoid a full scene reflection pass.
3. **Floors 10–12, kiln.** Split the ribs into charred ceramic scales. Show black fissures with a muted amber interior on wall faces, leaving traversable ground unambiguous. Keep fine detail quiet behind enemy heads.
4. **Floor 13, eye chamber.** Surround the stair opening with three nested iris arcs. When the Golden Eye charges, contract the arcs in sync with its existing cooldown. On death, fold them outward and expose the green stairs. Preserve the locked stair shape in low mode.

In `mesh()`, attach static geometry to each cell's `ranges` entry before closing it. Split arches at cell boundaries so one culled cell cannot hide the other half. Reserve the always-submitted stair range for the actual exit. Use a separate hash of seed, floor and cell for decorative variants. Select wall details from existing solid faces and keep the physical grid and line-of-sight data unchanged.

## Measurements from this investigation

### A small material trial

Two full builds from isolated copies used the same Roadroller search seed. The control was **13,107 bytes** and the trial **13,230 bytes**, a difference of **123 bytes**. The reference release measured 13,112 bytes with a different packing search. This trial only measures one wet wall treatment.

In temporary source copies, I viewed `ember` on floors 1, 7 and 13 in Chromium with SwiftShader. Both versions rendered without WebGL or page errors. At 640 × 360 on floor 7, the nearest bricks showed a broken copper chevron above darker lower courses. The pattern disappeared down the corridor. Both versions submitted 6,420 of 10,714 static triangles there. No GPU timing claim follows from identical triangle counts. The thin lines may shimmer in motion. Try derivative-based smoothing before adoption.

| Floor 7 control | Waterline trial |
| --- | --- |
| [![Original stone corridor](images/baseline7.png)](images/baseline7.png) | [![Copper marks on the lower courses](images/tide7.png)](images/tide7.png) |

To repeat, insert this fragment immediately before the wall branch's `ao=(.5+.5` in `FS`. The trial uses the blue channel of the existing tint as a shortcut. A production shader should use an explicit district selector.

```glsl
if(uT.b>.52){
 float y=P.y+.026*ns(vec2(u*4.,1.));
 float band=abs(y-.32);
 float stripe=abs(band-.035);
 float crest=abs(y-.32-.04*(abs(fract(u*4.)-.5)*2.-.5));
 col*=mix(.48,1.,smoothstep(.26,.32,y));
 col=mix(col,vec3(.55,.34,.14),.8*smoothstep(.19,.42,hb)*(1.-smoothstep(.003,.007,min(crest,stripe)))*(1.-smoothstep(2.,6.,d)));
 w+=.38*(1.-smoothstep(.29,.36,y));
}
```

Use two temporary directories, each with its own copy of `index.html`. In each run `node -r /absolute/path/seed.cjs /absolute/path/to/repo/build.mjs` with the repository dependencies installed. Put this line in `seed.cjs` to fix only the build process's random search.

```js
let s=1; Math.random=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/2**32)
```

For the matched view, start the source game via [the browser harness](../../tests/gameplay.py), click to begin, call `_dbg.deep(7)`, clear enemies with `_dbg.e().length=0`, then `_dbg.tp(25.45,10.15,3.14159);tick(2)`. Restore an ordinary run with enemies before judging visibility in play.

### The lighting bottleneck

I used the generator extraction in [the level tests](../../tests/levels.test.mjs) and counted `lights.length` after `load()` generates each floor, before mesh construction. The light list includes the exit. In play the hand already takes one of ten shader slots. This leaves at most nine for fixtures before any projectiles fly.

| Floors | Maps from test0 through test999 | Mean fixtures | Maps with more than nine |
| --- | ---: | ---: | ---: |
| 1–4 | 4,000 | 13.76 | 3,942 |
| 5–9 | 5,000 | 12.44 | 4,434 |
| 10–12 | 3,000 | 10.26 | 1,832 |
| 13 | 1,000 | 8.93 | 402 |

In **10,610 of 13,000** maps, some fixtures necessarily miss a light slot. A missed slot can be out of sight. Measuring visible flicker requires a moving camera. Currently `draw()` also builds torch geometry only for selected lights. Nine dynamic lights including the hand can leave just one fixture slot.

First bake brackets into the static mesh. Draw small emissive flame cards independently of the light budget, using stable phase offsets. Rank local lights by expected contribution and visibility, give the previous frame's selections a small retention bonus, and reserve space for nearby enemy shots. Cache a low-resolution ambient term from static fixtures at floor load. Keep the hand and moving lights dynamic. The existing fragment shader samples the occupancy texture up to 15 times per contributing light, so doubling the light count deserves a GPU benchmark first.

## Combat readability and performance

- **Hand and enemies.** Sweep tapered rings along existing `seg()` joints. Start on the mage's foreground fingertips and knuckles, then try bowed ghoul claws, an eyelid that retracts as a Watcher charges and hinged crawler plates. Read cooldowns and damage states directly. Keep impact flashes brief enough to see the next attack. Use a coarse silhouette for distant models.
- **Spells.** Make the player cast a pointed amber comet and enemy shots a hollow violet diamond. Leave a short trail that stops at the impact point. A wall hit throws grit along the surface, a body hit produces a brief inward pulse. Reserve the brightest pixels for live threats. Cap secondary effects and reuse buffers.
- **Protect essential draws.** The current dynamic array holds 1,600 boxes at 36 vertices × 40 bytes, or 2,304,000 bytes. `box()` silently returns at capacity. Particles are submitted before the hand and shots. Count dropped draws in debug builds, allocate essential geometry first, and use a separate instanced stream for effects. Test a crowded guardian fight with Multicast and require zero missing shots, hand parts or enemies.
- **Check frame time separately from ZIP size.** [The current benchmark](../../tests/benchmark.py) uses 320 × 180 with enemies removed and a blocking pixel read. Keep it for comparison. Add a populated run at 1280 × 720 and device pixel ratio 1 on an integrated GPU. Compare matched camera paths in both quality modes over three runs of 300 frames after warmup. Track median and p95 frame time, peak upload bytes, shader compile delay and level load stalls. Investigate a repeatable p95 regression above 10% per change. Seek 60 fps on Low and 30 fps on High as provisional targets. No hardware GPU timing was performed here.

**Defer full-screen bloom and volumetric ray marching.** First compare the shrine and the flooded corridor under a moving fireball. If ambience still feels flat, try a quarter-resolution glow buffer masked to actual emitters and composite it before drawing the HUD. Keep sharp enemy silhouettes as the deciding criterion.
