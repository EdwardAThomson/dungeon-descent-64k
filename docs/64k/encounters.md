# Regional encounters

The first two regions now end in required fights. A shield knight, a lunging lurker and a furnace golem replace every fifth ordinary spawn, starting with the second. Guardians use the first slot on floors 4, 9 and 13. Total enemy counts stay fixed. Kegs and healing crates use separate placement rolls and leave spawn and exit rooms clear.

The release ZIP grew from 26,197 to 28,501 bytes (+2,304). There are 37,035 bytes left under the 65,536-byte limit. Packing can vary slightly between builds.

## Full-run comparison

Baseline `86406d7` and the encounter build each ran the same 120 combinations of 20 seeds, three upgrade paths and two movement policies. Both start with no relic and all enemies enabled. Each row reports wins. Hunt requires 105 kills and a win.

| Group | Baseline | Encounters |
| --- | ---: | ---: |
| All runs | 80/120 | 79/120 |
| Hunt | 18/120 | 15/120 |
| Keep moving | 57/60 | 57/60 |
| Stop to fight | 23/60 | 22/60 |
| Multicast then Lifedrain | 30/40 | 29/40 |
| Multicast then Haste | 28/40 | 31/40 |
| Lifedrain only | 22/40 | 19/40 |

Median winning time went from 203.65 to 204.05 simulated seconds. Median finishing health stayed at 84 and median kills at 96. One run timed out on floor 13 in each build. **The overall median hides a pacing cost.** Among 57 moving pairs that won both versions, the median added time was 1.1 seconds. For the 13 stop-to-fight pairs that won both, it was 52.15 seconds. Ten baseline wins became losses or timeouts and nine runs changed in the other direction.

The bot killed 105 Bishops, 94 Leviathans and 79 Golden Eyes. Median elapsed time from first observed activation to defeat was 2.05, 3.7 and 4.5 seconds respectively. Those times can include losing sight of the boss. Six runs died on floor 4 and six on floor 9, including fights with ordinary enemies. The Bishop can fall before its follow-up shot. Before raising health, try having people play the same seeds and ask whether they saw and dodged the second shot. Also check whether a cautious player spends too long waiting for a distant enemy to come around a corner.

### Investigation

The first prototype won only 44 times. Treating the stationary Bishop like a strafing Watcher made the controller lead every shot, even while stationary. Removing that lead raised wins to 72. Separately, a shot starts 0.3 units in front of the player and could skip an overlapping enemy. A cast now explodes at the player's position when inside the enemy hit radius. That change brought wins to 79. Neither correction changed boss health. The baseline has no stationary Bishop so the aim correction does not affect it.

### Reproduction

Run from the repository root. Only use trusted local revisions because the harness evaluates their game code.

```sh
node tests/encounters.mjs 20 86406d7 > before.jsonl
node tests/encounters.mjs 20 > after.jsonl
npm test
npm run build
(cd tests && python3 -m unittest -v gameplay props)
python3 tests/encounter_views.py catacombs-views/encounters
python3 tests/compare_frames.py 86406d7
```

The Node driver calls the source update loop every 50 ms with graphics, audio and storage stubbed. It follows a shortest path with eight steering directions and aims at the closest visible enemy. The cautious policy stops within 6.5 units for up to the first 55 seconds on a floor. Runs time out after 100 seconds on one floor. Neither policy hunts deliberately, seeks healing, targets kegs or plans dodges. Seeds repeat across strategies. These results measure controller behaviour and cannot estimate human win rates.

## Graphics research

Eight staged High views use seed `ember`, a camera 2.2 units away, a 960 × 540 viewport and two 40 ms ticks. The capture script activates the subject, shortens its cooldown and hides the banner. Other actors remain in the world. Each count includes all dynamic geometry in the frame, including the hand.

| Scene | Dynamic vertices | Static triangles submitted |
| --- | ---: | ---: |
| Knight | 14,706 | 29,698 |
| Hollow Bishop | 14,634 | 15,090 |
| Lurker | 23,586 | 12,106 |
| Leviathan | 12,366 | 15,334 |
| Golem | 19,518 | 22,788 |
| Golden Eye | 48,582 | 6,098 |
| Keg | 21,906 | 18,506 |
| Supply crate | 10,506 | 13,716 |

The busiest sample used 20.4% of the 237,600 dynamic vertex slots. These are individual views and do not cover worst-case crowds or chain explosions. No buffer enlargement is warranted from these samples.

The knight's cross and golem's furnace grille stand out at this distance. The lurker is harder to find. Its eyes sit low against teal reflections, and a ghoul behind it dominates the view. The next experiment should compare a pale, widening wake during the 340 ms wind-up against the current fin on both graphics settings. Use identical approaches with and without a second enemy behind it. Measure whether players start sidestepping before the dash and whether the cue stays visible with a charged fireball.

## Frame benchmark

Chromium with SwiftShader, 320 × 180, matched poses on High. The script alternates build order, warms up five frames and measures ten frames per build with synchronous pixel readback. Times below are medians in milliseconds. Lower is better.

| Scene | Baseline | Encounters |
| --- | ---: | ---: |
| Ghoul | 280.3 | 253.1 |
| Chapel | 196.5 | 183.0 |
| Flooded passage | 211.6 | 204.6 |
| Furnace hall | 171.7 | 150.3 |
| Golden Eye | 184.3 | 180.7 |
| Fireball impact | 196.6 | 193.3 |

No sampled median regressed in this pass. The software renderer and short samples make the small differences noisy. This comparison does not establish a speedup on hardware or cover the worst case for a Leviathan volley combined with a chain reaction.

## Release consideration

This experiment leaves existing best-time keys intact. The extra gates change route timing. Version the record keys before releasing to an origin where earlier records exist, so players can keep their old times separately.
