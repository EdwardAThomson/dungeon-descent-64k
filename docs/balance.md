# Multicast and Lifedrain balance comparison

**Healing fell without changing who won.** The same 222 runs won and the same 116 died on the same floors in the original build and the adjusted build. All ordinary enemies and the guardian were active. The 338 matched runs reuse seeds and controllers, so the aggregate count is a consistency check, not a prediction of human success.

## Changes

- Each Multicast volley can deal at most five damage per target, down from nine. The first core hit deals three and each additional hit deals one. A prior splash does not consume the core hit. Killing the 18 HP guardian now requires at least four casts instead of two.
- Lifedrain heals 2, 3, 4 and 5 HP per kill at ranks one through four, down from 2, 4, 6 and 8. The health cap remains 100.

## Main comparison

Each row covers 20 matched seeds. Win counts apply to both builds. HP is mean health at victory. The same seeds won before and after in each row.

| Movement | Spell choices | Wins | HP before | HP after |
| --- | --- | ---: | ---: | ---: |
| Keep moving | Multicast + Lifedrain ×3 | 20 | 94.6 | 90.8 |
| Keep moving | Multicast + Haste ×3 | 20 | 83.7 | 82.9 |
| Keep moving | Lifedrain ×4 | 17 | 89.3 | 83.9 |
| Stop to fight | Multicast + Lifedrain ×3 | 8 | 89.2 | 83.5 |
| Stop to fight | Multicast + Haste ×3 | 8 | 62.1 | 61.1 |
| Stop to fight | Lifedrain ×4 | 6 | 90.7 | 82.8 |

The other three builds used four ranks of Haste, Inferno or Frost. Their moving win counts were 20, 17 and 19. Their stop-to-fight counts were 3, 6 and 5. Every recorded field matched in these controls.

Movement still mattered most. Across all six builds, moving won 113/120 and stopping won 36/120. Moving with Multicast and Lifedrain took 198.7 seconds on average before and 199.2 after. The change limits burst damage in close encounters, but these runs provide little evidence of a change to overall difficulty.

## Test design and limitations

The main Node comparison used 20 seeds (ember, torch, frost, dawn, onyx and mage5 through mage19), six upgrade orders and two tactics. The driver ran game logic at 50 ms per update with seeded combat randomness, no rendering and no audio. It knew the shortest route and aimed at the nearest unobstructed enemy within ten tiles in any direction. The stationary tactic stopped for nearby enemies within 6.5 tiles during the first 55 seconds of each floor. It could repeatedly hit walls while leading a Watcher. Neither tactic deliberately sought healing or dodged.

Three additional comparisons used the same settings before and after.

- A forward view of about 124° gave 32/40 wins across two moving builds.
- Changing the combat random stream gave 40/40 wins for those builds.
- The Chromium controller won 1/18. It used a narrower view, slower turn speed, no predictive aim and 40 or 200 ms targeting intervals. It ran the source simulation with most draws skipped. Its only win was on torch1 with Multicast and Lifedrain, ending at 96 HP instead of 98.

The controllers differ in several ways. A human playtest should measure boss encounter duration, incoming damage and pickup use before another balance change. These results do not establish that the player has too much health in normal play.
