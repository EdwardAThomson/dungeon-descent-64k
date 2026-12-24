# Recovering space under the 13,312-byte ZIP limit

I recommend two build-only changes. Remove comments and redundant newlines from the two shaders and inline the standard WebGL constants before Terser runs. Keep readable names and shader formatting in the source. Use the actual ZIP length to gate releases and fail the build if it exceeds 13,312 bytes.

## Full builds at 84a8e16

| Build | Seed 1 | Seed 2 | Seed 3 | Median ZIP bytes | Saved vs control median | Minimum spare bytes |
|---|---:|---:|---:|---:|---:|---:|
| Control | 12,683 | 12,687 | 12,687 | 12,687 | 0 | 625 |
| Shaders | 12,588 | 12,588 | 12,588 | 12,588 | 99 | 724 |
| Enums | 12,546 | 12,546 | 12,546 | 12,546 | 141 | 766 |
| Markup | 12,666 | 12,670 | 12,670 | 12,670 | 17 | 642 |
| Shaders + enums | 12,443 | 12,444 | 12,444 | 12,444 | 243 | 868 |
| All three | 12,426 | 12,427 | 12,427 | 12,427 | 260 | 885 |

The ZIP includes the archive headers and the single index.html entry. Roadroller searches for compression parameters using randomness. Keep the same search seeds across alternatives and measure combinations directly. The savings can change as the game changes.

## How to repeat the comparison

Check out 84a8e16, run `npm ci` and use Node 24.22.3. In separate temporary directories, start each trial with the original index.html and apply the indicated edits.

- **Shaders** — Inside the VS and FS template literals, preserve the first line including the newline after `#version 300 es`. Strip `//` comments through the end of each line, then remove the remaining line breaks. This works for these two shaders. Guard against future token merges and preprocessor directives, and keep source shader line numbers available for debugging.
- **Enums** — Replace the 24 distinct `gl.CONSTANT` references with their decimal WebGL2 values, for example `gl.ARRAY_BUFFER` becomes `34962`. Obtain the values from a WebGL2 context. For production use an explicit, tested allowlist limited to member expressions on the game's WebGL context. Leave unknown names untouched.
- **Markup** — Only in the HTML preceding the script, replace `="([a-z0-9]+)"` with `=$1`. The small saving makes this optional. Restrict any production transformation to attribute values.

Save this as seed.cjs outside the game. It controls the packing search in the build process only.

```js
let s = Number(process.env.SEED)
Math.random = () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 2**32)
```

From each trial directory run `SEED=1 node -r /absolute/path/seed.cjs /absolute/path/to/repo/build.mjs` and record `wc -c < dist/game.zip`. Repeat with seeds 2 and 3. Use the full optimizer for release comparisons.

## Correctness check

Using the repository's Playwright harness with Chromium and SwiftShader, I loaded the control and both combined ZIPs from packing seed 1. I checked all 24 constants against the browser, started dungeon `ember` and advanced two 40 ms frames after clicking. The 480 × 320 screenshots were byte-identical. There were no page or WebGL errors. This covers one opening view. Run the full gameplay suite and compare additional floors and graphics settings before shipping.
