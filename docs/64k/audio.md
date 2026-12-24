# Audio for Dungeon Descent 64K

The [regional score and ambience](../../README.md#regional-sound) are now playable. The notes below describe the original baseline and design proposals. To reproduce the comparison, see [the Web Audio harness](../../tests/compare_audio.py).

**Start with a warning the player can act on.** Hear a Watcher charging on the left, dodge its bolt, then hear the impact behind you. Let the Golden Eye announce its three-shot volley with a distinct chord. Once these sounds survive a crowded fight, build the score and the rooms around them.

## Budget and order

The audio allocation is **9,000 additional ZIP bytes** of the 52,424 available at [cb7b215](../../index.html). These are planning allowances including code and parameters. Only the small cue trial below has a measured build delta.

| Order | Work | ZIP allowance | First acceptance check |
| --- | --- | ---: | --- |
| 1 | Mix controls, envelopes, pause and voice limits | 1,600 | Multicast does not bury a warning |
| 2 | Directional combat, distinct enemies and spell feedback | 2,300 | Tell an ordinary bolt from the guardian volley in mono |
| 3 | Room reflections, footsteps, ambient sources and optional Hunt bell | 1,700 | Identify a hall versus a tunnel on the same route |
| 4 | Seeded adaptive score and transitions | 2,400 | Same seed and actions reproduce the same musical phrases |
| 5 | Accessibility controls and tuning reserve | 1,000 | Finish muted with all essential cues visible |

The combined game must fit 65,536 bytes. Compare complete builds with the same packing settings. If tight, drop the second reflection and extra instruments first. Preserve combat warnings, mute and input responsiveness.

## Original audio before the regional score

In [index.html](../../index.html), `audio()` starts one Web Audio context on mouse input. A one-second mono noise buffer feeds a looping drone and every `hiss()`. Each `tone()` creates an oscillator and gain. All sounds feed one master gain directly or through their own gain. No pan or room processing distinguishes event locations. The 230 ms interval advances a floor-seeded melody, with a 16-step bass cycle of 3.68 seconds. Pause stops new music ticks, but the looping drone and already scheduled sounds continue.

The Watcher and guardian currently share the same 700 → 200 Hz release tone. The renderer already brightens their eyes over the last 450 and 600 ms respectively. Those windows give audio a precise starting point.

### Two measurements

**Impact stacking.** I rendered the existing `tone()` and `hiss()` functions in Chromium 156 using a mono `OfflineAudioContext` at 48 kHz. I scheduled one or three copies of the sound pair from `boom()` at time zero with master gain 0.5. No music, environmental sounds or device processing were included.

| Simultaneous impacts | Absolute sample peak | RMS over first 500 ms |
| --- | ---: | ---: |
| One | 0.197 | 0.0326 |
| Three | 0.590 | 0.0978 |

The identical waveforms add coherently, a 9.54 dB increase. Neither isolated render clipped. For reproduction, fill 48,000 noise samples with the generator below, then repeat the pair before calling `startRendering()`.

```js
let s = 1
for (let i = 0; i < d.length; i++)
  d[i] = ((s = (Math.imul(s,1664525) + 1013904223) >>> 0) / 2**31) - 1
// Repeat the following pair once per impact
hiss(.5, .45, 500)
tone(150, 32, .45, 'triangle', .4)
```

**Charge cue.** In a temporary copy I moved the guardian identity check above the visible ranged enemy's firing condition in `update()` and inserted this trial. The existing firing branch resets `e.warned` on release.

```js
const boss = e === guardian, lead = boss ? .6 : .45
if (e.cd > 0 && e.cd <= lead && !e.warned) {
  e.warned = 1
  tone(boss ? 180 : 430, boss ? 360 : 860, e.cd, 'triangle', .11)
  if (boss) tone(270, 540, e.cd, 'triangle', .08)
}
```

One full build per copy produced **13,107 bytes control and 13,159 bytes trial (+52)**. For both runs, preload a CommonJS file with `node -r` before the repository's `build.mjs`. Set `let s=1` and override the build process's `Math.random` with the same recurrence above divided by `2**32` without subtracting one. This fixes Roadroller's search stream. The result is one comparison. It excludes positioning, cancellation, mixing and playtesting. The existing envelope decays rapidly, so try a rising gain for the final design.

## First playable pass

1. **Control the mix.** Keep the master gain first for [the browser harness](../../tests/gameplay.py). Route warnings, effects, ambience and music through separate gains. Start short sounds with a 3 ms fade and ramp mute over 10 ms. Reduce the music by 6 dB during a warning and recover over 250 ms. Merge near-simultaneous nearby blasts sharing a cast's `cores` reference into one low thump, preserving distinct debris sounds for distant impacts. Keep damage calculations untouched.
2. **Locate enemies.** Project the source offset onto the player's right vector `(cos(ya), sin(ya))`, divide by distance with a small lower bound and clamp pan to ±0.85. Use `StereoPannerNode` with a centred fallback. Smooth distance gain and soften occluded sources with a low-pass filter. Reuse enemy visibility where available. Update only active, sustained sources at about 15 Hz. A Ghoul gets a rough inhale before a close swing. A Crawler gets two dry pebble clicks on waking, leaving its dormant disguise intact.
3. **Tie charge to simulation.** Start a voice on entering the visible charge window. Fade it on death, lost sight, release or floor change. On reacquisition use the remaining cooldown. A Watcher can already be ready to shoot behind cover, so use only the release cue when time has expired. Give the guardian a two-note rising fifth and a single three-part release. Its faster cadence below 9 HP follows the existing timer. Preserve the iris flash and add a matching visual warning for off-screen threats.
4. **Give upgrades a sound.** Add a glass tick on the first Frost hit per cast and a soft upward pulse only when Lifedrain actually restores HP. Reserve the strongest resolving chord for the exit opening after the guardian dies.

## A musical identity for the descent

Use one four-note figure over the existing floor root, for example semitone offsets **0, 7, 3, 2** on steps **0, 5, 8, 14**. Let players hear it change with the amber, teal and red stone tint. Amber rooms use a plucked triangle with a short filtered noise attack. Teal rooms stretch the same figure into overlapping bell partials. Red rooms drop the last note and bring in a low uneven drum. Resolve the missing note at the open stairs. Add drums on the next beat when enemies engage, then wait two quiet bars before removing them.

Schedule music against `AudioContext.currentTime` with an initial 25 ms polling interval and 100 ms lookahead. Trigger danger cues immediately. Keep separate seeded random streams for the score, drips and noise so audio cannot perturb Watcher cooldowns via `Math.random()`. Track musical steps independently of mute. On pause, fade and cancel queued voices, silence the drone and freeze the beat. Resume from that beat after user interaction without replaying missed events.

**Room sound.** Use the current room dimensions to choose a short tunnel echo or two quiet hall reflections around 45 and 83 ms. Share delay lines across sources. Keep warnings dry. Pan drips and torch crackles to a few stable positions and alternate stone and grit footsteps. If the [gameplay proposal](gameplay.md) adds a Hunt bell, strike partials at 220, 443 and 617 Hz with staggered decays. Answer with a distant scrape from an actually alerted enemy. Flash the bell and show the alert even when muted. The simulation decides which enemies respond.

## Verification before release

- Start with a cap of 24 simultaneous transient sources, reserving four for threats. Retire the quietest low-priority sound first. Check that source counts return to idle through 20 retries and that one context and scheduler remain. Profile on a low-power device with both graphics modes.
- Render isolated and crowded mixes at 44.1 and 48 kHz. Check for non-finite samples, peaks above 0.95 and missing warnings during Multicast. Compare headphones, mono and laptop speakers. Ask listeners to identify threat type and direction separately.
- Exercise master mute, independent music level and reduced dynamic range. Test pause during a guardian charge, focus loss, blocked audio, restart and floor changes. Allow gain ramps to settle before browser assertions. Verify no stale shots or delayed music on resume.
- Replay fixed seeds with identical simulated inputs and a fixed combat random stream, muted and audible. Compare enemy shots, health and kills. Run `npm test` and `npm run test:gameplay` on the integrated build. These are proposed checks for implementation. The trials above measured signal levels and ZIP sizes only.
