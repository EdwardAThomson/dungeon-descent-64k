# Gameplay for Dungeon Descent 64K

For the implemented regional enemies, bosses and props, see the [encounter tests and rendering measurements](encounters.md). The proposal below predates these changes.

**Build an optional ambush the player can start.** The current game asks how fast you can get to the stairs. In Hunt, you also have to decide where to collect enough kills along the way. A bell in a side room lets you choose when and where to draw enemies out. Test one bell before adding an enemy or changing spell damage.

## Why start with routes?

In the [earlier all-enemy trials](../hunt.md), the moving controller won 113 of 120 runs and qualified for Hunt 12 times. The controller that stopped to fight won 36 of 120 and qualified 20 times. Only five of 20 extra attempts that tried to stay on pace for Hunt succeeded. Those controllers followed the shortest path and sometimes fired into walls. The numbers suggest a useful experiment with detours. They do not predict human difficulty.

The [balance study](../balance.md) also found all 20 moving runs won with Multicast followed by three Lifedrain ranks, and all 20 won with Multicast followed by three Haste ranks. A new choice should change where a player stands or when they cast. Avoid stacking more automatic healing or extra projectiles on those builds.

## Ranked investment

These **additional ZIP allowances** are planning estimates. The game at `cb7b215` is the baseline. Gameplay owns simulation, controls, records and basic HUD cues. The graphics and audio budgets cover finished presentation. Measure the whole ZIP after each combination because compression changes across features.

| Priority | Addition | Bytes reserved | First decision to test |
| --- | --- | ---: | --- |
| 1 | Bells, room selection, target tracking and ward reward | 3,200 | Take the detour or chase a split? |
| 2 | Four spell checkpoints, Hunt progress and versioned records | 1,800 | Where did this route gain time or kills? |
| 3 | A timed defensive spell and two mutually exclusive upgrades | 2,800 | Block now or save the cast? |
| 4 | One new enemy and rules for placing mixed groups | 3,000 | Interrupt the support enemy or dodge the Watcher? |
| 5 | Golden Eye second attack pattern | 2,200 | Strafe through a gap or retreat behind cover? |
| 6 | Optional weekly challenge with a fixed rule and separate records | 1,500 | How does one constraint change a familiar seed? |
| | Integration and tuning reserve | 1,500 | Return unused bytes to the shared budget |
| | **Total** | **16,000** | |

## 1. Ring the bell

Try seed `#20270101`, floor 2. The stairs are 50 cardinal steps from spawn. Going via cell (14, 24) takes 60. Two enemies satisfy the placement test at distances 3 and 5. A third starts just one step away and can also respond at activation. At three tiles per second that is about 3.3 seconds of extra straight-line travel before turns, collisions or combat. The bell is a proposal. These coordinates and enemy counts come from the current map.

- Mark an eligible room with a hollow bell on the map. At its centre show **F · Ring bell · Draw two enemies**. Use a fresh key press while playing. The bell never blocks movement or triggers from splash damage.
- At activation find the nearest two living enemies within six walkable steps. Break ties by spawn order. Mark and wake them using the existing pursuit field. Let them keep their normal attacks. Give a short visible pulse and a bell strike with a distant answering scrape, with separate marks for the targets. The player can retreat and fight in the doorway.
- If too few remain, show the reduced count. With one target, offer the pull for Hunt only. With none, dim the bell. Every kill counts once under the current 105-kill rule. No bonus kills or added enemies.
- Killing both marked targets before leaving grants one ward that absorbs up to eight damage on the next hit. A ward survives stairs, cannot stack and resets on retry. Try a variant without the ward to learn whether choosing the fight is enough.
- Spend the bell on activation. Clear marks on descent. Keep the stairs open throughout, and never count a missed encounter as a failure. A player racing the clock can ignore the entire system.

### New measurement using the actual generator

I ran the generator from [index.html](../../index.html) at `cb7b215` for all 365 UTC date seeds in 2027, floors 2 through 12, covering 4,015 maps. I varied when the game offers a bell and how far out of the way it may be. The table counts **dates** by number of eligible offers.

| Schedule | Extra steps | None | One | Two | Three | Four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed floors 2, 5, 8, 11 | 6–12 | 35 | 111 | 141 | 67 | 11 |
| First eligible floor in each interval | 6–12 | 0 | 6 | 70 | 187 | 102 |
| First eligible floor in each interval | 6–16 | 0 | 1 | 19 | 166 | 179 |

**Use the middle schedule.** It gave at least one offer on every sampled date and three or more on 289 dates. The longer limit mostly buys more fourth offers. Reserve floor 1 for learning and floor 13 for the guardian. Allow one offer in each of floors 2–3, 4–6, 7–9 and 10–12. Mark the interval used when a bell is placed, even if skipped.

To reproduce the audit, extract `load()` up to mesh generation as in [the level tests](../../tests/levels.test.mjs). Expose the existing `bfs` helper and use a fresh map per seed and floor.

1. Use eight-digit date strings from `20270101` to `20271231`. Record distances from the exit centre to all open tiles. Save the direct distance to spawn.
2. Temporarily block the exit tile on the audit copy. Compute distances from spawn so reaching a bell cannot force descent. Exclude the start and exit rooms, unreachable centres and centres containing a health pickup.
3. Compute extra steps as distance from spawn to centre plus original distance from centre to stairs minus direct distance. Keep candidates inside the inclusive range.
4. From each centre run a cardinal flood fill with the exit still blocked. Require at least two enemies whose starting cells are at distances 2 through 6. Choose the smallest detour, breaking ties by room order. In production use a scratch grid to protect collision and route data.
5. Count eligible floors under the fixed schedule, or count intervals containing an eligible floor. No random numbers are needed. For a regression fixture the middle schedule offers floors 2, 5 and 8 on `20270101`.

These are placement opportunities. Enemies move and can die before the player arrives. Measure live target availability and time spent backtracking before committing to this reward.

## 2–6. Follow-up experiments

**Checkpoints.** At the existing paused choices after floors 3, 6, 9 and 12 show elapsed time, remaining Hunt kills and the difference from the same checkpoint in the player's fastest completed run. Store the four cumulative splits alongside a winning time. Keep separate standard and Hunt histories. A first attempt shows no delta. Use a new ruleset prefix for changed combat, keep existing records readable, and allow all runs with storage blocked.

**Defensive spell.** Teach Shift on floor 4. A 0.3-second guard cancels the first incoming bolt, then cools down for five seconds of play time. Resolve guard before ward. At floor 6 offer a free choice between reflecting that bolt for one damage and slowing nearby enemies for one second after a block. Reflections cannot trigger another reflection. Credit a lethal hit once. Keep all four existing spell selections. Check whether the extra choice breaks the pace before adding another menu.

**Support enemy.** From floor 7 replace one ordinary Watcher in a room at least five tiles wide and deep with a bell keeper. It tethers one visible Ghoul, granting a one-hit shield after a one-second wind-up. Hitting the keeper interrupts casting. Breaking line of sight breaks the tether. Start with one keeper per floor, no guardian tether, no new spawns. Show a broken-chain symbol and cut the sustained tone immediately on interruption.

**Golden Eye.** The 18 HP boss already fires faster below nine HP. Alternate its three-bolt volley with a fan that leaves one visibly marked safe lane. Lock aim for 0.7 seconds before firing. Fall back to the original volley in narrow corridors. Test the lane against walls and player radius. Preserve the current health, stairs unlock and damage cap while evaluating this pattern.

**Weekly replay.** Only after the core changes settle, offer a UTC Monday seed with one published rule, such as no Lifedrain and a ward at each descent. Show the rule before play, encode the mode and week in shared links and isolate records. Keep ordinary daily runs unchanged. Watcher cooldowns currently use `Math.random()`. If exact replay matters, give combat a separate seeded stream independent of particles and audio, and test it under fixed simulation steps.

## Decision before expanding scope

Compare the baseline, bells alone and bells with wards on the same ten dates. Alternate order between testers. Log offers reached, live targets, extra travel, Hunt wins, ordinary wins, damage, ward use, voluntary retries and time spent on floor 13. Ask players to describe the route choice they made. If bells frequently arrive empty, try revealing targets earlier. If everyone feels compelled to take the ward, remove it.

Run generator and browser checks on every iteration. Add fixtures for a missing room, one surviving target, simultaneous Multicast kills, pausing during a pull, a same-seed retry, a ward crossing stairs and a guardian kill at 105. Skipping bells must preserve map geometry, ordinary enemy placements, pickups and stair access. Repeat with sound muted and low graphics to check whether cues remain readable.
