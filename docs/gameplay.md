# Dungeon Descent gameplay plan

## Playable now

At the stairs after floors 3, 6, 9 and 12, combat pauses. Press a number to learn one spell or increase its rank, then descend and recover 15 HP. Ranks reset with each run. Bracketed numbers in the menu show current ranks.

| Key | Spell | Effect per rank |
| --- | --- | --- |
| 1 | Inferno | Add 0.15 tiles to the one-tile blast radius. The three-damage core stays at half a tile. |
| 2 | Haste | Reduce the 0.60-second cooldown by 0.05 seconds, down to 0.40 at rank four. |
| 3 | Multicast | Launch two side fireballs at ±0.21 radians. Learn once. Each enemy takes at most one three-damage core hit per cast. All other overlapping hits deal one damage each, for a maximum of five. A splash hit never consumes the core hit. |
| 4 | Lifedrain | Restore 2, 3, 4 or 5 HP per enemy killed at ranks 1–4. Health caps at 100. |
| 5 | Frost | Halve surviving enemies' movement speed for one second per rank. A fresh hit refreshes the duration. |

![Spell choice at the third staircase](spells.png)

### Floor 13 — The Golden Eye

A gold Watcher replaces one enemy and starts at the exit with 18 HP. The red stairs stay locked while it lives. Watch the iris brighten for 0.6 seconds before a three-bolt spread. The volley interval drops from two seconds to 1.5 seconds below 9 HP, and the orbiting lights turn red. Check the HUD for remaining health. Defeat the guardian and reach the green stairs to win.

![The guardian above the locked stairs](guardian.png)

See the [338-run balance comparison](balance.md) for the effect of the Multicast cap and revised Lifedrain ranks.

### What still needs playtesting

- Compare four Haste ranks against Multicast plus three Haste ranks on the same seeds. Count casts, damage taken, completion time and deaths. Close-range overlapping blasts could make Multicast too strong.
- Compare Lifedrain against Frost in crowded rooms. Check whether healing makes pickups redundant or slow effects make ghouls trivial.
- Verify the warning in small and open rooms with sound muted. Check that attacking from the stairwell does not obscure the iris.
- The automated walk uses seed `ember` with ordinary enemies removed. It follows the distance field, casts automatically from the stairs and kills the full-health guardian. This validates progression. It leaves difficulty and survivability in a normal run unmeasured.

## Stage 2 — Make returning to a dungeon rewarding

### 3. Completion time and personal best

The clock measures real elapsed time with `performance.now()`, independent of simulation speed. Pauses and spell selection are excluded. A new run resets elapsed time. Only a victory can set a record. A tie or slower run leaves it intact. The HUD shows whole seconds and the victory screen shows hundredths.

A local record is stored in milliseconds under `dd1:<seed>`. Change this prefix when rules changes make times incomparable. Runs remain playable if the browser blocks storage or runs out of space.

### 4. Daily dungeon

Press Y on a title or result screen to select the current UTC date. Click to start the timer. Today's challenge uses the ordinary seed system with an eight-digit date such as `20261222`. The game reads the date when Y is pressed. A shared URL or retry keeps the selected date even across midnight.

Valid calendar dates in the URL display the daily title and local best. Other seeds retain their normal labels. Dungeon generation and starting spawns repeat, while Watcher shot intervals can vary. Attempts are unlimited. There is no online leaderboard.

The remaining features are proposals.

## Stage 3 — Try one environmental feature at a time

### 5. Locked doors and keys

Prototype a locked gate on the stairs on floors 5 and 10. Place one gold key in a reachable side room using the existing distance field. Prefer a short detour off the direct route. If no suitable room exists, leave the gate open. Collect and unlock automatically. Mark a discovered key on the minimap. Gating the stairs avoids rebuilding the wall mesh and enemy paths for moving doors.

**Check** across generated seeds that the player can reach the key before unlocking, reach the exit afterwards, and never carry a key to another floor. Drop the gate if it mostly creates backtracking.

### 6. Explosive barrels

Place up to two red barrels per floor from floor 4 onward, clear of the start, stairs and pickups. A direct shot detonates the nearest visible barrel if it is the first object hit. Deal 3 damage to enemies and 20 HP to the player within two tiles and line of sight. Reuse the existing box model, particles and sound. Start without chain reactions.

**Check** that walls block blasts, victims count once toward kills, and a lethal blast ends the run even on the stairs.

## Release checks and size budget

The build with daily challenges used 12,687 of 13,312 ZIP bytes in the measured build. Rebuild after each experiment. Preserve readable warnings and distinct stair colours if space runs short.
