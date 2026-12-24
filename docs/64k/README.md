# Where to spend the extra 52,424 bytes

Start with one room that changes a decision. A player racing for the stairs can run straight past it. A player chasing 105 kills can take a short detour and ring a bell to draw nearby enemies into a fight. The room gives us a way to test new visuals, sound and tactics together before we spend the rest of the budget.

These are proposals for the initial 64K build. See the [encounter report](encounters.md) for subsequent changes.

## Three investigations, one ZIP

| Study | First question to answer | Additional ZIP allowance |
| --- | --- | ---: |
| [Graphics](graphics.md) | Can players recognise the place and spot the bell while moving? | 22,000 B |
| [Gameplay](gameplay.md) | Does drawing enemies to a chosen location make a detour worth taking? | 16,000 B |
| [Audio](audio.md) | Can the player locate danger and hear an incoming attack over the bell? | 9,000 B |
| Integration and contingency | What do shared events, settings, compatibility and fixes cost? | 5,424 B |
| **Total available** | | **52,424 B** |

These allowances are planning limits. No subsystem needs to fill its share. Count a shared feature once by assigning its rules to gameplay, its rendering to graphics and its sounds to audio. Keep the reserve unassigned until the combined build has been measured.

The first release ZIP was 13,112 bytes against a 65,536-byte cap. Three fresh full builds of the same source produced 13,102, 13,106 and 13,095 bytes. The Roadroller search varies. Use the larger original measurement for planning. For each milestone run `npm run build` three times, measure `dist/game.zip` after each and report the largest size. Test the complete archive because separate compressed costs do not add reliably.

## What the trials established

- A floor 7 waterline shader added **123 bytes** in a matched build comparison. The graphics report includes the two screenshots. The more urgent lighting issue is that a busy spell volley can make a torch disappear.
- The room audit found a suitable detour on **365 of 365 daily seeds** sampled for 2027 when placement could move between floors. Live enemies may leave the room before the player arrives.
- A basic enemy charge warning added **52 bytes** in a separate trial. Three identical simultaneous impacts raised the measured peak by **9.54 dB**, so test the warning against Multicast before adding more instruments.

## First playtest

Use seed `20270101`, floor 2. The shortest route from spawn to stairs is **50 grid steps**. The room centre at zero-based tile **(14, 24)** is 14 steps from spawn without crossing the exit and 46 from the stairs. Going via that tile costs **60 steps**. A Watcher starts three steps from the centre. Two ghouls start one and five steps away. These are cardinal distances through open cells, before enemies move.

1. Record the ordinary route on this seed. Preserve its stairs, collision grid, enemies, pickups and victory requirements.
2. Add a visible, optional bell. Give it a clear resting state and a single activation cue that drives both animation and sound. Keep the cue readable with sound muted or graphics set to Low.
3. Compare a bypass, a detour without activation and a detour with activation. Record time, damage, kills, enemies still alive and whether players recognised the consequence before committing. Repeat with a different route and enemy mix.
4. If players trigger it accidentally, fix the interaction before adding more rooms. If the fight is over before anyone reaches the bell, move the activation point closer to the entrance. If every fast route benefits from ringing it, revisit the cost of drawing enemies.

## Protect the daily challenge

A cosmetic change can silently move monsters. In a temporary copy of `load()` I inserted one extra `R()` immediately before each successful wall-torch `lights.push`. I compared the original and modified generators using the extraction in [the level tests](../../tests/levels.test.mjs) on `test0` through `test999`, floors 1–13. Full enemy arrays changed on **12,572 of 13,000 floors**, pickup arrays on **12,360**, and exit rooms on **zero**. The torch loop runs before enemy and pickup placement.

- Preserve the existing generator sequence. Use separate random streams for new decoration, sound and combat. Today ambient drips, particles and Watcher cooldowns all consume `Math.random()`. Muting the game can change the sequence.
- Compare saved baseline snapshots across graphics and sound settings. Generating the same seed twice with the new code alone cannot detect a change from the previous version.
- If the rules change what counts as a comparable run, version the records and retain the earlier times. Keep the original daily and Hunt goals available for comparison.

## Before expanding to all 13 floors

Run `npm test` and `npm run test:gameplay`. Extend the [frame benchmark](../../tests/benchmark.py) with enemies and effects enabled. Its current scenes remove enemies. Test the busiest fight on an integrated GPU and listen on both headphones and laptop speakers. Verify that pause, focus loss and restart stop pending cues and leave no enemies acting while the clock is stopped.
