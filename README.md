# Dungeon Descent 64K

A tiny first-person dungeon crawler in raw WebGL2. You're a mage: throw fireballs and burn your way down 13 procedurally generated floors to reach the bottom.

![The Hollow Bishop guards the stairs beneath stained glass in Sunfall Abbey](docs/64k/screenshots/bishop.jpg)

*Sunfall Abbey, floor 4. The guardian screenshots use staged camera positions on High with seed `ember`.*

This edition starts from Dungeon Descent with a **64 KiB (65,536-byte) ZIP budget**. The original game keeps its 13 KiB limit. The game generates its levels, textures, monsters, lighting and sound at runtime.

This public repository starts with a single snapshot. Historical commit IDs in research notes and comparison scripts refer to earlier development builds outside this history. Supply a locally available revision when running comparisons.

**[64K development proposals](docs/64k/README.md)** cover [graphics](docs/64k/graphics.md), [gameplay](docs/64k/gameplay.md) and [audio](docs/64k/audio.md), with a shared ZIP budget and a first playtest.

The earlier [research](docs/research/README.md) and [balance reports](docs/balance.md) describe the original 13 KiB game.

## Three regions

High graphics gives each region its own architecture and materials. The floor banner and the label below the map name the region. On floors 4, 9 and 13 the banner names the guardian. The HUD shows its remaining health.

| Floors | Region | Landmarks |
|---|---|---|
| 1–4 | Sunfall Abbey | Pointed vaults, banks of candles, gold sunbursts in marble and stained glass |
| 5–9 | Drowned Cistern | Round sluices, damp stone, hanging plants, luminous growths and rippling water |
| 10–13 | Iron Crucible | Riveted walls, barred furnaces, overhead steel gantries and glowing floor grates |

The water and hot metal are decorative. Walking, damage, collision and the seeded layouts are unchanged. **G** switches to Low, which keeps the simpler original materials and floor colours.

The renderer draws wet reflections at one-third width and height with simplified lighting. Dry floors skip this pass. It caches visible cells by camera tile, view direction in 15-degree increments and aspect ratio. The culling margin accounts for movement within a tile and the reach of overhead ribs.

A shader estimates how far each visible ray travels through up to six nearby light beams. Abbey windows project stained-glass patterns. Up to six enemies within eight units cast soft shadows from the first three active lights. Each shadow approximates the body with an ellipsoid. Beam selection can change at doorways.

Ghouls have tapered limbs and hooked claws. Watchers have articulated tentacles and animated iris fibres. Dust drifts through the upper floors and rising embers replace it from floor 10. All of these effects use the High setting and leave combat and seeded randomness unchanged.

The Gothic pass adds pointed passage arches, raised chamber roofs and diagonal ribs anchored at pillars. Banners, chains, stone fragments and bones use independent seeded placement and stay outside the collision system. A 256 × 256 tile stores surface slopes, mineral colour and weathering. The renderer generates the tile once at startup and uses mipmaps to filter distant detail.

High mode uses the scene depth to darken creases and the highlight mask to spread light from bright areas. Screen-space effects only see visible surfaces, so occlusion can change near screen edges. Short light paths need fewer grid samples and wall shadow boundaries use two extra side samples. The reflection pass skips dynamic enemy shadows. Low mode bypasses the extra framebuffer and uses the original geometry and materials.

The creatures and magic pass adds sculpted monster meshes and an articulated casting glove. At close range, the hips, spine and shoulders respond to breathing, attacks and hits. The body can keep falling for 0.83 seconds after a kill. Up to four falling bodies are visible at once. They have no collision, and rewards and stairs update on the killing hit. Projectile trails, shockwaves, flames on survivors and cooling cinders are visual effects. Burning adds no damage.

Standard runs start without a relic. On the title screen press **6** for Nova or **7** for Phoenix. Press the same key again to clear the selection. It stays selected on retries. Each choice has separate local records for both regular and Hunt times. Share the relic choice along with the seed since the URL only identifies the dungeon.

* **Nova** adds 0.7 units to the blast radius of every third cast, including all Multicast projectiles. The HUD counts down the casts until Nova.
* **Phoenix** restores you to 25 HP on the first lethal hit of a run. A new floor does not refresh it.

Run `python3 tests/compare.py` with the gameplay test dependencies and Git history available to generate `catacombs-views/compare.html`. The slider pairs eight camera positions with the same views from commit `a411c1f`. The capture script places the player, advances two simulation frames and hides the floor banner. The timer and random effects may differ. These files stay outside the deployment directory.

For a comparison against the first Catacombs build, run `python3 tests/compare.py catacombs-views/lighting b34ef46` and open `catacombs-views/lighting/compare.html`.

For the Gothic pass, run `python3 tests/compare.py catacombs-views/gothic 8664970` to compare with the preceding lighting build. Open `catacombs-views/gothic/compare.html` and use the slider to inspect the same view in both versions.

Run `python3 tests/compare.py catacombs-views/creatures 2cb8439` for the creatures and magic comparison against Gothic Vaults. The impact scene places one 9 HP ghoul in a corridor so it survives the blast.

With FFmpeg installed (including drawtext and libx264), `python3 tests/compare_motion.py` creates `catacombs-views/duel.mp4`. Each side uses the same staged 6 HP ghoul, particle seed and two casts. The clip shows the WebGL canvas without the interface or audio. It plays at half speed to make the hand movement and impact easier to inspect.

For the three regions, run `python3 tests/compare.py catacombs-views/regions 11334d3` and open `catacombs-views/regions/compare.html`. Move the slider left for the new artwork or right for the previous build.

Run `python3 tests/compare_frames.py 11334d3` separately from other browser tests. The script alternates which build renders first, advances the same simulation and waits for GPU readback. It reports median frame time from ten samples per build after five warm-up frames in each scene. The viewport is 320 × 180. Software rendering times are useful for regression checks and depend on the machine and browser.

## Regional sound

Click to start audio. Press **B** to hear just the room and game effects, or **M** to mute everything. The score shares a four-bar pattern across the descent, with a different instrument palette and pace in each region.

| Region | Score | Room and footfalls |
|---|---|---|
| Sunfall Abbey | Slow organ chords and plucked strings | Candle crackle, stone taps and long stereo reverb |
| Drowned Cistern | Overlapping glass harmonics | Panned water drops, splashes and a hollow wash |
| Iron Crucible | Syncopated metallic notes and low percussion | Furnace air, hammer strikes and short iron resonances |

An alerted enemy in sight within eight units or a hostile projectile brings in a bass pulse and percussion. Once the threat passes, those layers hold for four eighth notes and fade. A living guardian adds a harmony during danger. Pausing silences the room and stops the beat counter. Resuming continues the phrase. The score, ambience and noise use independent seeded generators.

Run `python3 tests/compare_audio.py` with the gameplay test dependencies and Git history to render six 48 kHz stereo WAV files in `catacombs-views/audio`. Chromium renders the actual Web Audio graph with a controlled clock. Each 16-second take uses seed `ember` on floor 2, 7 or 12. A ghoul appears at 5.2 seconds and the player casts at 6.6 seconds. The reference is commit `0f26317`. The script checks for a kill, signal peaks and the return to calm. It applies short edge fades and preserves the game levels. Listening comparisons can be loudness-matched separately.

## Play

Open `index.html` in a browser that supports WebGL2. There's nothing to install and no build step needed to play.

Click to start. If the cursor disappears, move the mouse **without pressing a button** to look around. Hold the left button to keep firing. If the cursor stays visible, **drag with the left button to turn** and release it before moving the mouse back. A stationary click fires once. Right-click to try capturing the mouse again.

Each run uses a seed shown in the URL hash (for example `index.html#ember`), so you can replay or share a dungeon. Dying restarts the same seed.

The timer starts when you begin a run. Press P or Escape to pause it. Choosing spells also stops the clock. Victory shows your time to the hundredth of a second and your best local time for that seed. Records stay in the current browser and site. If storage is unavailable, you still get a finish time. Local file storage can vary by browser.

**Optional Hunt** — Win with at least 105 kills on any seed, including the daily dungeon. The Golden Eye counts. A check mark by your kill count means you have enough kills. Reach the final stairs alive to earn a separate Hunt time. Every win still qualifies for your regular best time.

| Key | Action |
|---|---|
| W A S D | Move |
| Mouse, Q/E or ← → | Turn. Tap a key for fine aim or hold to turn faster. |
| Left click or Space | Throw a fireball. Hold Space to keep firing. |
| Right click | Recapture the mouse during play |
| P or Escape | Open the pause menu or resume |
| B | Toggle music while keeping ambience and effects |
| M | Mute all sound |
| G | Toggle High and Low graphics |
| 6 / 7 | Toggle Nova or Phoenix at the title |
| 1–5 | Choose a spell at the upgrade screen |
| Y | Select the daily dungeon on the title, death or victory screen |
| N | New random seed |

### Pause menu

During play, losing window focus, hiding the tab or losing mouse capture pauses the run. Returning to the window leaves the game paused. The menu shows your seed, floor, time, HP, kills and controls. Click a button or use its shortcut.

- **P or Escape** resumes and requests mouse capture.
- **R** restarts the same dungeon on floor 1 with a fresh timer.
- **S** cycles mouse sensitivity through 1×, 1.5×, 2× and 0.5× for captured and drag turning.
- **G** switches graphics quality. **M** toggles all sound. **B** toggles music.
- **T** ends the run and returns to the title for the same seed.

Settings last until you reload the page. Restarting or returning to the title leaves your saved records intact.

### Playing a run

Find the green stairs to go down. Choose an upgrade after floors 3, 6, 9 and 12. On floors 4, 9 and 13, defeat the guardian to turn the red stairs green. Health pickups (red crosses) restore 25 HP, and each new floor restores 15.

A fireball grows in your raised hand, flies until it hits a wall, a monster, a powder keg or a supply crate, and bursts. The blast hurts enemies close by that it can see, and hits hardest at the centre. The fire in your hand, each fireball and each blast are real lights, so they light up the corridor as they go.

## Daily dungeon

Press **Y** on the title screen, then click to begin. Everyone gets the same 13 floors and starting enemy positions for the UTC date. The challenge is to beat the Golden Eye and reach the bottom as fast as you can. Your fastest win for each date is saved locally when browser storage is available.

Share the game URL including its date, for example `index.html#20261222`. Opening it later replays that day. If you play from a local file, share the eight digits and append them after `#` on another copy of the game. Watcher attack timing can vary between attempts.

Retry as often as you like. A run and its retries keep the selected date across midnight. Press **Y** again on a title or result screen to select the latest challenge, or **N** for a random dungeon.

![Daily dungeon title screen](docs/64k/screenshots/daily.jpg)

## What's in the dungeon

- **Ghoul (red):** a hunched melee brute that hunts you down. Its jaw drops open as it swings its claws.
- **Watcher (purple):** a floating eye that keeps its distance and fires glowing bolts. The iris brightens just before it shoots.
- **Crawler (green, from floor 2):** looks like a pile of rubble until you get close, then wakes up as a fast six-legged spider.

| Region | Regional enemy | Stair guardian |
| --- | --- | --- |
| Sunfall Abbey, 1–4 | A shield knight blocks most of the first frontal hit, then moves faster. | The Hollow Bishop fires a pair of bolts followed by one through the gap. |
| Drowned Cistern, 5–9 | Sidestep as the lurker lines up its lunge. | Leviathan alternates two eight-way rings. The gaps shift after each volley. |
| Iron Crucible, 10–13 | Back out of the furnace golem’s ring before the slam. | Below half health the Golden Eye fires faster and swings its fan left and right. |

![Leviathan above the flooded floor of the Drowned Cistern](docs/64k/screenshots/leviathan.jpg)

*Drowned Cistern, floor 9. Watch for the gaps between Leviathan’s bolts.*

Fire at a red keg to set off a chain reaction. The blast hits monsters within sight and leaves you unharmed. Break a marked crate for a 10 HP pickup. You can leave it for later on the same floor.

See the [regional encounter playtests and graphics findings](docs/64k/encounters.md).

Deeper floors have more monsters and fewer torches. The stone and fog shift from warm amber through cold teal to a dull red as you descend.

![The Golden Eye flanked by a Watcher and a ghoul in the Iron Crucible](docs/64k/screenshots/eye.jpg)

*Iron Crucible, floor 13. Defeat the Golden Eye to open the final stairs.*

See the [graphics study](docs/graphics.md) for matched screenshots, performance measurements and architectural experiments.

## How it fits in so few bytes

Nothing is stored as data. The game keeps the recipe for each thing and rebuilds it at runtime:

- **Levels:** a seeded generator places rooms, joins them with corridors and adds pillars. The result is extruded into wall, floor and ceiling quads. The exit is put in the room furthest from the start.
- **Textures:** bricks, flagstones, moss and damp patches are computed in the fragment shader from hash noise. There are no image files.
- **Lighting:** your own torch plus up to ten more lights (the fire in your hand, fireballs and blasts first, then the nearest flickering wall torches and the exit glow), all lit per pixel. The level grid is uploaded as a 40x40 texture, and the shader marches through it to cast shadows and to darken corners.
- **Models:** every monster, and the mage's hand, is a few dozen boxes. Angled corner normals give the hand and monsters softer highlights without extra triangles. Fireballs are tumbling boxes of flame. Their limbs are jointed and animated with sine waves rather than keyframes.
- **Audio** uses Web Audio oscillators, seeded noise, stereo panning and procedurally generated impulse responses. The scheduler follows the audio clock independently of rendering.
- **Enemy pathfinding:** a breadth-first flow field from the player's cell, recomputed when you move into a new cell.

It's plain JavaScript in a single HTML file: no libraries, frameworks or assets.

## Building the packed version

The readable `index.html` is the source. To produce the size-optimised build:

```sh
npm install
npm run build        # full Roadroller search: slower, smallest output
npm run build:fast   # skip the search
```

This writes `dist/index.html` and `dist/game.zip` and prints the size at each stage:

```
source         41914 bytes  40.93 KB
minified       28816 bytes  28.14 KB
packed html    18024 bytes  17.60 KB
zipped         13112 bytes  12.80 KB

52424 bytes left of the 65536-byte (64 KB) budget
```

The pipeline:

1. Strip the debug hooks (`window._dbg`, used for testing from the console).
2. Strip shader comments, inline known WebGL2 constants and minify with [Terser](https://terser.org).
3. Pack with [Roadroller](https://github.com/lifthrasiir/roadroller), which turns the JavaScript into a smaller self-decompressing script.
4. Remove quotes around simple attributes and collapse whitespace in the surrounding HTML and CSS.
5. Zip at maximum compression.

Full builds fail if the ZIP exceeds 65,536 bytes. Roadroller search results can vary between builds. Fast builds report the size without enforcing the limit.

## Cloudflare Workers

The Worker name is `dungeon-descent-64k`. Wrangler runs `npm run build` and serves the static assets in `dist/`. Use `npx wrangler deploy --dry-run` to validate the build without publishing.

## Automated checks

Run `npm test` with Node.js 20 or newer. It checks connectivity and placement on all 13 floors for 1,000 seeds and verifies replay consistency for `ember`. Use `SEEDS=5000 npm test` for a larger sample. The test extracts the generator from `index.html` before mesh creation. Update the boundaries in `tests/levels.test.mjs` if you reorganise that code.

For browser tests, run these commands from the project root in a Python virtual environment.

```sh
npm ci
python3 -m pip install playwright
python3 -m playwright install chromium
npm run test:gameplay
```

The harness uses `CHROMIUM_PATH` if set, then system `chromium`, then Playwright's browser. Skip the browser download if you already have Chromium. The command builds the game, checks the ZIP against the 64 KiB target and tests controls, seed navigation and daily challenges in both versions. Source-only checks use debug hooks to trigger death, retry and all 13 floor transitions through victory. One check skips to each exit. A second walks all 13 floors without ordinary enemies, and fights all three full-health guardians with automated aiming. Combat fixtures check hand motion, cast timing, flight, wall impacts, splash damage, per-target Multicast limits and all four Lifedrain ranks. Additional fixtures check regional attack timing, point-blank shots, keg chains and supply drops. The Hunt fixture checks 104, 105 and 106 kills and independent record updates. See the [all-enemy playtest results](docs/hunt.md) for the balance comparison.

To reuse the harness in another Python script under `tests/`, import `game` from `gameplay` and supply a Playwright Chromium browser.

```python
with game(browser, seed="ember") as page:
    page.mouse.click(240, 160)
    page.keyboard.down("w")
    page.evaluate("tick(5)")  # five 40 ms frames
    page.keyboard.up("w")
    print(page.evaluate("_dbg.s()"))
```

Use `packed=True` to load the ZIP with debug hooks stripped. Frame stepping controls input timing. Random combat events and audio still use their own timing or randomness.

Run `python3 tests/benchmark.py` to measure frame times and static triangle counts in three fixed scenes and one walking route. See the [rendering study](docs/graphics.md) for the method and limitations.

## Project layout

```
index.html    the whole game, readable
build.mjs     minify, pack, zip and report sizes
package.json  build dependencies (Terser, Roadroller, JSZip)
docs/         screenshots for this README
```

## Known issues and ideas

See the [spell guide and gameplay plan](docs/gameplay.md) for upgrade values, the final encounter and playtest criteria.

- Low graphics uses a contact shadow beneath each nearby monster.
- The shadow tracing is heavy per-pixel work and hasn't been profiled on low-end GPUs.
- Monsters are flat-coloured. A skin texture would need an extra vertex attribute.
