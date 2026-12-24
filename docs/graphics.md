# Giving Dungeon Descent more depth

## Skipping hidden geometry

The level mesh now records a vertex range for each open cell. A straight line cannot reverse direction along X or Z. Any cell visible through the grid therefore has an open route whose length equals its Manhattan distance from the player. Some hidden cells also pass this check, which is intentional.

Reuse the enemy distance field when it matches the camera cell. Otherwise compute a fresh one. Submit the surviving cells in order of distance using one index buffer, keeping the stairwell in the draw. Rebuild that buffer only when the player crosses a cell boundary or the mesh changes. Turning in place works in every direction without a rebuild. This optimisation does not alter enemy activation or simulation.

### Measurements against 8843f6f

Run `python3 tests/benchmark.py` after installing the browser test dependencies. Results below are one paired run on headless Chromium with SwiftShader, 320 × 180, seed `ember`, with monsters removed. Each scene warms up for eight frames and measures 20 frames, including a synchronous pixel readback. The walking route holds W along the floor 7 corridor. Triangle counts are for the last frame in each scene and omit moving objects.

| Scene | Median ms before → after | 95th percentile ms before → after | Static triangles before → after |
| --- | ---: | ---: | ---: |
| Floor 1 | 78.0 → 72.9 | 93.7 → 80.0 | 6,664 → 6,352 |
| Floor 7 | 93.5 → 68.5 | 99.1 → 76.0 | 10,714 → 6,420 |
| Floor 13 | 84.5 → 68.6 | 93.3 → 75.3 | 15,268 → 10,528 |
| Walking | 71.9 → 48.6 | 88.1 → 62.8 | 10,714 → 6,420 |

A separate colour-buffer comparison checked spawn, stairs and corridor views on those three floors in both graphics modes. Seventeen views matched exactly. In the remaining view the largest difference was one channel level out of 255. This check excludes the HTML timer and HUD. Repeat on integrated hardware before estimating player frame rates. Software rendering measurements vary between runs.

## Mage build

The game now draws vaulted passages, an illuminated stairwell and bevelled stone. **Press G** to switch to flat corridors with a pixel ratio cap of 1 instead of 1.5. The stairwell and material improvements stay active. Switching rebuilds the level mesh without regenerating the dungeon or resetting combat.

| Seed ember | Mage baseline | Updated |
| --- | --- | --- |
| Casting on floor 1 | ![Fireball under a flat roof](graphics/magehall1.png) | ![Light spilling across the vault](graphics/stonehall1.png) |
| Floor 7 | ![Plain passage](graphics/magehall7.png) | ![Ribbed passage](graphics/stonehall7.png) |
| Floor 13 | ![Bright iris before attack](graphics/magehall13.png) | ![Iris visible under the arch](graphics/stonehall13.png) |

The camera positions match the corridor study below. Floor 1 adds a cast immediately before the two simulation frames. The caster's hand lights the walls. Mortar tilts the shading normal while the original face normal still offsets shadow rays. The entrance frames skip isolated cells, posts use two boxes and intermediate ribs appear every fifth position. On the sampled final floor this reduces added corridor triangles from 16,546 to 11,602. The mage build grew from 10,793 to 11,415 ZIP bytes.

### Rendering cost

| Build | Median frame | 95th percentile |
| --- | ---: | ---: |
| Mage baseline | 50.3 ms | 62.3 ms |
| Vaults | 95.5 ms | 115.6 ms |
| Flat mode | 54.9 ms | 64.2 ms |

This is a software rendering check in headless Chromium using SwiftShader. Each run used the floor 13 camera at 320 × 180 with enemies removed, eight warm-up frames and 20 timed frames. Each sample included one 40 ms simulation step, drawing and a synchronous one-pixel readback. The percentile uses nearest rank. These results show a substantial cost on software rendering. Use G on slower devices. Repeat on physical GPUs before deciding on release defaults. Posts have no separate collision or shadow geometry.

## Earlier experiments

The remaining measurements, screenshots and patches are historical work on the pistol build at `63439ed`. Apply those patches only to that revision. The current mage build already includes the selected features. The old byte counts and weapon ideas below describe that earlier experiment.

## How much room is there?

[Pouët lists .kkrieger](https://www.pouet.net/prod.php?which=12036) as a Windows entry in the 96K game category at Breakpoint 2004. Taking 96 KiB as the category ceiling gives 98,304 bytes, about **9.7 times** the size of this game's 10,107-byte test ZIP. That compares a category limit with a measured archive. It does not establish the exact size of the original executable. The games also rely on different runtimes. Dungeon Descent ships HTML, JavaScript and GLSL and relies on the browser for WebGL and audio.

[Farbrausch's source archive](https://github.com/farbrausch/fr_public#readme) lists authored game data, the Werkkzeug toolchain and the V2 synthesizer. The authors caution that the published game branch postdates the release. The useful lesson for this game is to **design a few recognisable pieces and generate their variations**. A generator can place a carefully shaped gate at every exit, even when the room around it changes. Larger budgets could support more authored structures, richer material generation and more varied silhouettes. There is no need to raise the 13 KiB target to try the first three effects.

## Measured prototypes

Five temporary copies of commit `63439ed` went through the full Terser, Roadroller and ZIP build. Each packed build started, entered play and drew two gameplay frames without a reported JavaScript or WebGL error in headless Chromium with SwiftShader. No renderer changes were applied to the game.

| Experiment | ZIP bytes | Change from control | What it tested |
| --- | ---: | ---: | --- |
| Control | 10,107 | — | Current game |
| Brick relief | 10,163 | +56 | Tilt normals near joints and fade with distance |
| Damp sheen | 10,131 | +24 | Add a broad upward-facing highlight weighted by surface gloss |
| Ceiling ribs | 10,167 | +60 | Add three static quads every two tiles across each room |
| Combined | 10,254 | +147 | Leave **3,058 bytes** of the 13,312-byte target |

These are individual build results. The previous control was 10,104 bytes. Roadroller's search varies and compression interacts across effects, so use the combined measurement for planning. A small byte cost does not establish a small GPU cost.

### Matched views

| Current | All three effects |
| --- | --- |
| ![Starting room before changes](graphics/base.png) | ![Starting room with a raised ceiling rib](graphics/all.png) |
| ![Wall before changes](graphics/base-near.png) | ![Wall with shaded mortar edges](graphics/all-near.png) |

Source captures use seed `ember`, floor 1, with the test harness's initial frame followed by two 40 ms gameplay frames. The first pair uses the spawn point at yaw 0.5 radians, 480 × 320. The second moves 0.85 tiles along X and −0.7 along Z from spawn, yaw 1.05, 800 × 450, with the HUD hidden.

The rib above the right wall is the clearest room-scale difference. Its brick-patterned side looks like a strip of floating masonry. Give the next version a single timber or stone material and connect it to supports. In the close view, the left-facing edges of some bricks catch more light, but the broad wall still reads as a flat plane. Try less uniform courses and larger corner stones before adding finer noise. These views show little evidence for keeping the sheen. Capture a wet floor in motion before spending more time on it.

## Corridor study — raised vaults and stone supports

**Recommendation.** Keep the curve and the entrance frames. Try fewer intermediate supports before adopting this in the main game. The geometry adds a strong sense of depth, but it costs considerably more to render than its ZIP size suggests.

| Seed `ember` | Original | Vaulted |
| --- | --- | --- |
| Floor 1, entrance | ![Original flat roof](graphics/basehall1.png) | ![Warm arch at the corridor entrance](graphics/vaulthall1.png) |
| Floor 7, long view | ![Blue stone and flat ceiling](graphics/basehall7.png) | ![Blue passage with repeating ribs](graphics/vaulthall7.png) |
| Floor 13, attack cue | ![Watcher charging in a flat corridor](graphics/basehall13.png) | ![Bright Watcher iris below the vault](graphics/vaulthall13.png) |

**How it works.** Detect open cells with two opposite solid neighbours and two open ends. Replace the ceiling quad with an eight-panel elliptical vault along the passage. Add an arch rib at each mouth and every third grid position, with shallow posts on each side. Use the level mesh for all fixed faces. Bends and junctions keep their flat ceilings. No extra random draws, lights or draw calls are needed.

The first version lowered the roof and showed vertical streaks at the entrance. The revised arch rises to about 1.235 tiles and meets the normal ceiling height at a panel boundary. Giving the vault its own shading branch keeps the floor's grid-based corner darkening off the vertical end faces. The Watcher's bright iris remains visible in the staged shot. Close to a wall, a ghoul's horns could still intersect the arch. The posts protrude at most 0.09 tiles, within the player's 0.22-tile clearance. They do not stop bullets or cast separate shadows.

**Measured cost.** The full ZIP with stairwell and corridors was **10,622 bytes**, 336 above the stairwell prototype and 515 above the control. This leaves 2,690 bytes. The earlier relief, sheen and ceiling beam experiments are excluded.

| Floor | Vault cells | Ribs | End faces made of eight quads each | Extra corridor triangles |
| --- | ---: | ---: | ---: | ---: |
| 1 | 71 | 58 | 82 | 9,266 |
| 7 | 110 | 69 | 64 | 10,844 |
| 13 | 159 | 106 | 100 | 16,546 |

Counts use the sampled maps. Each cell adds 14 triangles after removing its old ceiling. Each rib adds 48 triangles for the arch and 72 for the six support boxes. Each end adds 16. On floor 13 this is about 1.89 MiB of extra vertex data at 120 bytes per triangle. The whole floor is submitted each frame. Before shipping, compare entrance-only ribs and omit hidden box faces. Profile physical hardware before choosing a default.

**Recreate the views.** Use the [combined patch](graphics/vault.patch) alone on a clean copy of the game. It includes the stairwell. Run `git apply docs/graphics/vault.patch` from the repository root. To undo the experiment run `git apply -R docs/graphics/vault.patch`. For the paired shots, use the same harness settings as the exit study below.

| Floor | X | Z | Yaw in radians |
| --- | ---: | ---: | ---: |
| 1 | 20.5 | 5.5 | π |
| 7 | 25.45 | 10.15 | π |
| 13 | 6.4 | 7.5 | π/2 |

On floor 13 retain the first enemy as a Watcher at (8.8, 7.5), set `t=1`, `on=1` and `cd=.13`, then advance two frames. This isolates the warning cue. The enemy positions in these images are staged.

**Checks.** On floor 1, start at Z = 6.5 facing π with X = 20.23, 20.5 and 20.77 in turn. Hold W for 56 steps of 40 ms with enemies removed. Both builds finished at Z = 13.22 with unchanged X on all three routes. The generator suite passed 13,000 floor checks and the replay test. The combined prototype passed all three Chromium regression tests, including packed controls and source victory.

## Exit study — a stairwell visible from four directions

**Try the stairwell first.** At corridor distance the posts and lintels frame the green beacon against the red stone. Up close the luminous strips show where the stairs drop. The frame changes the silhouette more clearly than the wall bevels do. The main risk is that solid-looking posts could hide enemies or suggest cover.

| Seed `ember` | Original | Stairwell |
| --- | --- | --- |
| Floor 1, warm stone | ![Original warm room](graphics/base1.png) | ![Warm room with stone frame](graphics/gate1.png) |
| Floor 7, oblique close view | ![Original slab](graphics/base7.png) | ![Six inset treads](graphics/gate7.png) |
| Floor 13, corridor approach | ![Original beacon from the corridor](graphics/base13.png) | ![Framed beacon from the corridor](graphics/gate13.png) |

**Cost and construction.** A full build measured 10,286 bytes, 179 above the 10,107-byte control and 3,026 below the target. This trial uses only the stairwell change. The original floor quad is omitted at the exit. Six treads descend 0.035 world units per step. The first prototype dropped 0.09 per step, hiding the lower strips from the near approach. Four corner pillars keep each side open. Upper and lower bands mark each post. The existing box helper emits 44 boxes into temporary storage once per floor. The level mesh gains 526 triangles after removing the floor quad. Only the floating beacon needs rebuilding each frame.

**Limitations.** The trigger still fires when the player enters the cell. The stairs are visual and always descend towards negative Z. Enemies and projectiles can pass through the posts, which have no entry in the shadow grid. The masonry shader also assumes full-cell walls when sampling adjacent tiles. Inspect seams, false cover and partial occlusion during a real fight before adopting this version. If the posts block attack cues, try half-height corner stones with the same green bands.

**Reproduce the comparison.** From the project root on a clean copy of `63439ed`, use the [prototype patch](graphics/stairwell.patch) with `git apply docs/graphics/stairwell.patch`. Run `npm test` and `npm run test:gameplay` after [setting up the harness](../README.md). To undo just the prototype run `git apply -R docs/graphics/stairwell.patch`.

For each source capture start the game in the harness, set the viewport to 640 × 360 and hide the HUD and minimap. In order, call `_dbg.deep(floor)`, clear enemies with `_dbg.e().length=0`, set the camera with `_dbg.tp(x,z,yaw)` and call `tick(2)`. Keep the same page for the three floors. Camera values rounded to four decimals follow.

| Floor | X | Z | Yaw in radians |
| --- | ---: | ---: | ---: |
| 1 | 18.1000 | 31.5019 | 1.57 |
| 7 | 31.1057 | 8.5803 | 0.35 |
| 13 | 5.9000 | 9.5019 | −1.57 |

The generator passed 13,000 floor checks and a replay check. Chromium passed the ZIP, controls and retry/victory tests. The images isolate the architecture by removing enemies. Neither the screenshots nor the automated floor transitions establish combat readability or GPU performance.

## What the screenshots reveal

| View | What works | Where to experiment |
| --- | --- | --- |
| [Combat](combat.jpg) | The Watcher's iris is a strong focal point. | Regular mortar and parallel ceiling bands dominate the corridor. The brick edges stay flat under the light. |
| [Exit](exit.jpg) | Warm torchlight and green spill already separate the goal from the rest of the room. | A glowing slab and cube barely suggest stairs. The ghoul's broad red planes look smoother than the stone around it. |
| [Monster turnarounds](monsters.jpg) | The hunched ghoul, floating eye and low crawler are easy to distinguish in profile. | Add surface variation on large body parts. Keep claws, legs and warning glints clean at distance. |

These images are art references. Capture fresh frames from the current build before judging changes to lighting or shadows.

## Lessons from .kkrieger

In .kkrieger, layered industrial structures break up long sightlines. Panels have borders, surfaces catch narrow highlights, and repeated supports create distinct pools of light. Dungeon Descent uses a much simpler grid of flat quads. Its brick pattern changes colour within a face, but every pixel on that face starts with the same normal. A brighter torch alone cannot reveal the shape of individual stones.

Translate those visual cues into the dungeon's own architecture. A torch can graze chipped masonry, iron straps can catch a bright edge, and a stone lintel can frame the green exit. Keep the original fantasy setting. No borrowed models or textures are needed.

## First pass — Make the light describe the stone

1. **Correct the existing shading first.** In `index.html`, the wall shader uses two descending `smoothstep` ranges. GLSL leaves those results undefined. Replace `smoothstep(.3,.08,f.y)` with `1.-smoothstep(.08,.3,f.y)` and `smoothstep(1.,.7,P.y)` with `1.-smoothstep(.7,1.,P.y)`. Preserve parentheses when subtracting. Compare top and bottom edges on two GPU families.
2. **Reuse the mortar calculation.** The wall shader already computes brick coordinates `f` and distance to the nearest joint `e`. For a vertical joint, tilt the shading normal towards the nearer side along the wall's horizontal axis. For a horizontal joint, tilt along Y. Start with a maximum slope of 0.25, taper to zero by `e = 0.12`, then normalise. Keep the original face normal for grid lookups, corner shading and shadow-ray offsets. A perturbed offset can put a ray inside the wall.
3. **Separate rough stone from wet patches.** The floor's dampness mask already increases specular weight for wall torches. The player's light lacks this highlight. Try a small, broad reflection on damp flagstones using the view direction as the headlamp direction. Leave dry mortar matte. Test while strafing and turning. A white patch fixed to the centre of the screen is grounds to reduce or drop the effect.
4. **Control shimmer.** At distance, fade out the bevel as the mortar gets narrower than a pixel. Use a width derived from the continuous brick coordinates before `fract`, or a cheaper distance fade. Avoid extra layers of fine noise until this looks stable in motion.

**Alternative for a larger build.** Generate a small tiling height and roughness texture once at startup, derive normals from neighbouring texels, then generate mipmaps. Sample it in wall or floor coordinates and retain large-scale moisture variation in world space. This trades shader arithmetic for texture reads, startup time, memory and generator code. A 256 × 256 RGBA8 tile with a full mip chain needs about 341 KiB of GPU storage. Measure first-frame time and inspect repeating patterns before committing to this path.

## Second pass — Give rooms recognisable shapes

Start with one landmark. Replace the exit slab with three shallow descending bands inside the same tile, flanked by two stone posts with green inlays. Keep the green beacon visible over the steps from every approach. Preserve the exit cell trigger, minimap symbol and walkable area. The steps are visual relief within the current flat world.

If that improves navigation, add shallow doorway surrounds at corridor mouths and occasional ceiling ribs in wider rooms. Orient ribs across the corridor. The current ceiling stripes vary with world X and always run parallel to Z. Use a hash of seed and cell for variation so decorations consume no random numbers from level generation.

Emit static faces once from `load()` into the level mesh. Reuse the existing `quad` helper. Avoid coplanar faces and keep the trim within the player's wall clearance. The 40 × 40 shadow grid only represents full cells, so thin trim will cast no real shadow. Paint a diffuse contact band at the join if it looks detached. Reserve `box()` for moving parts and small experiments. Its shared dynamic buffer stops accepting geometry after 1,600 boxes.

## Third pass — Tie creatures and weapons to the room

- **Ghoul.** Try a dark shoulder ridge and lighter worn knuckles. Use the existing per-box colour and a second shade around joints. Check that the jaw opening and white damage flash remain visible against red stone on floor 13.
- **Watcher.** Give its shell a narrow highlight while preserving the unlit iris. The iris must still visibly brighten before a shot. Keep decorative highlights dimmer than the attack cue.
- **Crawler.** Give the dormant rubble the same palette as nearby flagstones. Retain the intermittent green glint, then use brighter edges on the moving leg joints after it wakes.
- **Weapon.** Test a light upper bevel and a darker underside on the barrel. The gun stays in view throughout play, so two extra faces may deliver more value than detail on distant monsters.

If flat colours remain distracting, send face-local coordinates from `box()` to the shader. A small gradient or wear mask will move with the animated limb. World-space noise would slide across a moving creature. Compare the extra vertex bandwidth and packed bytes against the simpler per-box colours. Keep the existing soft contact shadows for the first pass.

## Lighting and performance

The fragment shader tests up to ten nearby lights. Each in-range light can sample the grid 15 times for visibility, up to 150 shadow samples per shaded fragment before corner shading. A second loop computes halos. The renderer caps pixel ratio at 1.5, which can still mean 2.25 times as many pixels as a ratio of 1.

| Experiment | Expected benefit | Failure to watch for |
| --- | --- | --- |
| Skip a light when its colour is zero. The shader receives padded arrays on sparse floors. | Avoid shadow work for unused slots near the grid origin. | Extra branches can cost more than they save. |
| Stop a shadow ray at the first solid cell. | Reduce samples in occluded rooms. | Neighbouring GPU lanes may still wait for the longest ray. |
| Compare an internal pixel ratio cap of 1 against 1.5 on a high-density screen. Keep the DOM HUD at native resolution. | Reduce fragment work without changing level generation. | Blurred eyes, distant bolts and thin joints. |
| Choose lights using distance and visibility, with a small preference for already selected lights. | Reduce torches popping in as the nearest ten change. | A torch around a corner can still illuminate the visible floor. Avoid culling purely by camera line of sight. |

Profile before adding more lights, per-monster shadow rays or a full-screen bloom pass. If reducing resolution barely changes frame time, inspect CPU work in `draw()`, particularly rebuilding animated boxes, temporary arrays and per-frame sorting.

## Deciding what ships

1. Save the seed, floor, camera position and yaw for an area lit only by the player, a torchlit wall, a wet corridor, an exit room and a crowded encounter. Use floors 1, 7 and 13 to cover warm, cool and red palettes. The source-only `_dbg.go` and `_dbg.tp` hooks can restore the view. Match animation time for stills and record a short moving pass too.
2. Compare one effect at a time at the same viewport and pixel ratio. Ask a player to identify the stairs from each entrance, anticipate a Watcher shot with audio muted and distinguish the crawler's awake state. Reject anything that obscures those cues or produces obvious flicker or light leaks.
3. On a physical integrated GPU, warm up each build, then record three 30-second runs on the same route. Report median and 95th-percentile frame times alongside resolution, GPU and browser. A proposed guardrail is at most a 10% increase in 95th-percentile frame time for the combined changes. Software WebGL is useful for correctness checks but cannot predict laptop performance.
4. Run the full build after every accepted change and again with all effects enabled. Compare actual ZIP bytes against the 13,312-byte target and reserve space for the [gameplay plan](gameplay.md). If space gets tight, drop the generated texture and decorative variations first. Retain readable combat cues and an unmistakable exit.

## Appendix — Reproducing the size experiments

The diff below records the temporary combined prototype against `63439ed`. For individual runs apply only the corresponding hunk, then run `npm run build`. The first hunk is relief, the second sheen and the third ribs. Compare the resulting `dist/game.zip` with a fresh control.

These snippets explore cost. The relief probe used a stronger slope than the recommended starting value and reused the altered normal for shadow offsets. Separate those normals before shipping. The sheen probe used a biased view vector and the existing gloss weight on all lit materials. A production trial should restrict it to wet floor pixels. The ribs use fixed world orientation and existing material codes.

```diff
--- a/index.html
+++ b/index.html
@@ -67,2 +67,4 @@
 vec2 f=fract(vec2(bu,P.y*4.)),t=abs(n.zx);float e=min(min(f.x,1.-f.x)*2.,min(f.y,1.-f.y));
+vec2 b=sign(.5-f)*(1.-smoothstep(vec2(.025),vec2(.09,.18),min(f,1.-f)));
+n=normalize(n+.55*(vec3(t.x,0,t.y)*b.x+vec3(0,b.y,0))*(1.-smoothstep(1.,5.,d)));
 col=uT*(.45+.4*hb)*(.55+.8*fb(vec2(u,P.y)*9.))*mix(.2,1.,smoothstep(.03,.1,e))
@@ -78,3 +80,3 @@
 else col=K.rgb;
-if(m<3.5){vec3 li=vec3(1,.94,.84)*min(uL.x*(.25+.75*max(dot(n,vd),0.))/(1.+d*d*uL.y),1.3);
+if(m<3.5){vec3 li=vec3(1,.94,.84)*min(uL.x*(.25+.75*max(dot(n,vd),0.)+w*.65*pow(max(dot(n,normalize(vd+vec3(0,1,0)+vec3(.001,0,0))),0.),24.))/(1.+d*d*uL.y),1.3);
 for(int i=0;i<10;i++){vec3 l=uP[i]-P;float q=dot(l,l),a=max(0.,1.-q/22.);
@@ -169,2 +171,7 @@
     if(solid(i,j+1))quad([i,0,j+1],[i+1,0,j+1],[i+1,1,j+1],[i,1,j+1],[0,0,-1],0);
+  }
+  for(const r of rooms)for(let i=r.x+1;i<r.x+r.w;i+=2){
+    const x=i+.12,z=r.z,q=z+r.h;
+    quad([i,.91,z],[i,.91,q],[x,.91,q],[x,.91,z],[0,-1,0],2);
+    for(const a of[i,x])quad([a,.91,z],[a,.91,q],[a,1,q],[a,1,z],[a==i?-1:1,0,0],0);
   }
```
