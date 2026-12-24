# Replayability within 13,312 bytes

**Try an optional Hunt first.** Give each seed a second race to finish with at least 105 kills. A player who knows the fastest route now has a reason to learn which side rooms hold groups worth fighting. Anyone can still take the stairs at once. The ordinary clock, daily seed, boss and fastest-win record keep their current rules.

This study used daily build `84a8e16`. All changes described below were isolated experiments.

## Ranked choices

1. **Hunt.** Show “Optional hunt · win with 105 kills” on the title and count progress in the existing kill display. Mark the goal complete at 105, including the Golden Eye. A qualifying win can improve both the standard record and a separate `dd1:<seed>:h` time. Death earns neither. No extra menu or stat bonus is needed.
2. **Split times at the four spell choices.** Show elapsed time and the fastest time to reach that selection screen for this seed, using the existing paused clock. Save independent cumulative records under suffixes `:3`, `:6`, `:9` and `:12`, even if the player later dies. This gives a player struggling with the guardian an earlier success to beat. Label these as best splits so players know they may come from separate runs. Watch for players abandoning promising runs after one slow split.
3. **Short key detours.** The [existing proposal](../gameplay.md) would change everyone's route on floors 5 and 10. If tested, choose the shortest eligible room detour of 6–12 grid steps, keep stairs open when none qualifies and version the record key because routing changes. This adds map, discovery and soft-lock checks. Defer until players demonstrate a preference for compulsory exploration. No size measurement for this option.

## Why 105 kills?

The [balance comparison](../balance.md) found 113 moving wins and 36 stop-to-fight wins across 120 runs per tactic. The controller knew the shortest route and sometimes fired into walls while stationary. Increasing global difficulty based on those results would be premature. Instead, I counted how many of the adjusted build's existing wins would earn an extra record.

| Minimum kills | Moving wins eligible | Stop-to-fight wins eligible |
| ---: | ---: | ---: |
| 100 | 26 of 113 | 31 of 36 |
| 105 | 12 of 113 | 20 of 36 |
| 110 | 4 of 113 | 9 of 36 |

Median kills were 94 and 105 respectively. At 105, moving winners already qualified on four of the 20 seeds. At 110 only two seeds qualified that way. Start at 105 to reward extra fights without requiring every enemy. These are counts from earlier runs with no Hunt instructions. They cannot predict how often a player deliberately hunting would succeed.

## What the daily maps allow

I generated every UTC date from 2026-01-01 through 2026-12-31 using the game's date seed and level code. The sample covered 4,745 floors. Each 13-floor run spawned 234 enemies including the guardian. The shortest cardinal routes from start to stairs totalled 493–727 grid steps per run, with a median of 599.

For a tile, compute the shortest distance from spawn to that tile, add its shortest distance to the stairs and subtract the direct spawn-to-stairs distance. Two breadth-first searches per floor supply all three distances. Across 85,410 spawns, 51,373 occupied tiles requiring at least six extra steps to visit. The median was 141 such spawns per run. Monsters can follow the player and fireballs travel, so visiting a spawn tile is unnecessary for a kill. This measures room for route choices. Actual walking time depends on enemy movement and attack range.

On the proposed key floors, 631 of 730 maps had a room centre with 6–12 extra steps. Of the 365 dates, 273 qualified on both floors, 85 on one and seven on neither. The fallback matters. A production check should also verify that the route to the key can avoid locked stairs.

## Measured size

One full build per isolated copy used the repository's Terser, Roadroller search and ZIP pipeline. Each ZIP must stay at or below 13,312 bytes.

| Experiment | ZIP bytes | Remaining bytes |
| --- | ---: | ---: |
| Unchanged daily game | 12,673 | 639 |
| Hunt | 12,712 | 600 |
| Splits | 12,676 | 636 |
| Both | 12,721 | 591 |

The README reports 12,687 bytes for the daily build. The search can vary, so the three-byte difference for splits is too small to treat as a reliable cost. Rebuild the combined release and check the actual ZIP before accepting it. The combination reuses a single record helper with optional suffixes. The prototype repeats the elapsed time on the Hunt result line. Remove that repetition if it obscures the two record labels.

## Validation before release

- Extracted scoring functions passed isolated checks at 104, 105 and 106 kills, with slower and faster times, a separate floor-3 split, a different seed and unavailable storage. These checks used a mock clock state and storage. Browser playtesting remains open.
- Exercise both source and packed versions. Check the 105th kill on the guardian, death after reaching 105, retry, midnight rollover, ties, blocked writes, old records and double-digit floors. Check narrow displays for overlap with health, the map and guardian HP.
- On ten fixed dates alternate ordinary and Hunt attempts, reversing the order for half the testers. Record detours, kills entering floor 13, wins, time, damage taken and voluntary retries. Ask whether the target prompted an earlier route decision. If most attempts end in a last-floor search for stragglers, retest 100. If ordinary wins routinely qualify, retest 110. Keep Hunt optional throughout.
