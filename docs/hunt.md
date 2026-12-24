# Hunt playtest results

The 12,520-byte release candidate leaves 792 bytes under the 13,312-byte cap. It includes softer lighting on the mage's hand and enemies, shader and markup cleanup, WebGL constant inlining and an optional Hunt record on each seed.

## All enemies enabled

All 338 recorded outcomes matched the [post-balance results](balance.md) exactly, including kills, health and floor reached. The table counts a Hunt only when a run won with at least 105 kills. The original controllers pursued the stairs without a kill target.

| Controller | Runs | Wins | Hunt wins |
| --- | ---: | ---: | ---: |
| Keep moving | 120 | 113 | 12 |
| Stop to fight | 120 | 36 | 20 |
| Restricted forward view | 40 | 32 | 0 |
| Alternate combat randomness | 40 | 40 | 5 |
| Chromium | 18 | 1 | 0 |
| Total | 338 | 222 | 37 |

## Trying to earn a Hunt record

An extra 20 runs used Multicast followed by three Lifedrain ranks on the original 20 seeds. The controller stopped for visible enemies within 6.5 tiles when below eight kills per floor reached, up to 104 on floor 13. After 55 seconds on a floor it kept moving. The guardian could provide the final kill. Eight runs won and five qualified for Hunt.

This controller still followed the shortest path. Stopping exposed it to attacks and it could waste shots against walls. The results demonstrate that the target is attainable. Human playtests should check whether choosing side rooms is more rewarding than waiting on the main route.

## Regression checks

- Both generator checks passed, including 13,000 generated floors.
- All 14 Chromium tests passed. Source and packed runs checked Hunt instructions and the starting counter. The source scoring fixture placed enemies at the final stairs and checked 104, 105 and 106 kills, retries, separate standard and Hunt times and persistence after reload.
- The 320 Node replays used source game logic without drawing. The 18 Chromium replays skipped most draws. These runs do not measure physical GPU performance.
