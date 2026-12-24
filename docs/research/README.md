# Dungeon Descent under 13 KB

**The daily build has room for better lighting and a second way to compete on each seed.** A combined prototype fit with 555 bytes to spare using the current build process. With three small packing changes it left 801 bytes. These are research builds based on `84a8e16`. The game and build script are unchanged.

## What to try first

1. [Rendering and matched screenshots](rendering.md) — Give the mage's hand and monsters softer shading by tilting the normals at each corner. This added 17 bytes in one comparison. Watch the wrist and the Watcher's brow under moving light. Leave the floor bevel out unless players can see it in motion.
2. [Replayability and daily maps](gameplay.md) — Offer an optional timed Hunt with a separate record for winning with at least 105 kills. Keep the ordinary speedrun intact. Try split times at spell choices. The 105 threshold comes from prior automated wins. Test whether humans enjoy planning detours before fixing the target.
3. [Build size and reproduction steps](size.md) — Clean shader text and inline known WebGL constants at build time. Together these saved 243 bytes at the median. Keep the original source readable and check the final ZIP on every release.

## Combined measurements

The cap is 13 × 1,024 = **13,312 bytes** including ZIP headers. Each row measures a complete archive. The control is the median of three full builds (12,681–12,687 bytes). The other rows are single full builds. Roadroller's search varies between runs.

| Trial | ZIP bytes | Spare bytes |
| --- | ---: | ---: |
| Daily control | 12,687 | 625 |
| Softer boxes, floor bevel, Hunt and splits | 12,757 | 555 |
| Same four changes plus shader, constant and attribute cleanup | 12,511 | 801 |
| Daily control with CSS and body markup packed alongside JavaScript | 12,412 | 900 |
| Same markup packing plus all three cleanup steps, without new features | 12,149 | 1,163 |

The four-feature trial includes the lower-priority bevel to test the budget with both lighting changes. The 12,511-byte variant passed all 13 existing Chromium gameplay tests and both generator checks covering 1,000 seeds across 13 floors. The suite exercises source gameplay and selected packed paths. It does not establish whether Hunt is fun, verify every new record in a browser or measure frame times on a physical GPU.

## A further packing experiment

In a temporary copy, keep the document metadata, open the body and place the script there. At the start of the script assign a fixed template literal containing the style block and original body elements to `document.body.innerHTML`. This lets Roadroller compress CSS, interface text and code together. The 12,149-byte trial passed the controls and daily UTC/shared-link tests in Chromium.

Keep this option in reserve. It delays the appearance of the interface until the decoder runs. A build transform would need to escape template literals, preserve the document structure and use only static game markup. Compare first paint, startup errors and packed output across browsers before adopting it. The best measured saving on the unchanged game was 538 bytes. Do not budget for a 1–2 KB saving or assume the same savings will carry over to new features.
