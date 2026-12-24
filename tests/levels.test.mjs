import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

// Run the game's own generator up to mesh construction without a GPU.
// Fail loudly if an edit moves the boundaries in the single-file source.
const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const start = html.indexOf('// ---------- seeded rng');
const end = html.indexOf('// mesh', start);
const constants = html.match(/const N=\d+,DEPTH=\d+;/);
assert.ok(constants && start >= 0 && end > start, 'Update generator boundaries in levels.test.mjs');
const { generate, depth } = new Function('location', 'history', `
  ${constants[0]}
  ${html.slice(start, end)}
    return { N, M, rooms, spawn: {...pl}, ya, exit, enemies, picks, lights, hit };
  }
  return {
    depth: DEPTH,
    generate(s, f) { setSeed(s); floor = f; return load(); }
  };
`)({hash:'#ember'}, {replaceState() {}});

const count = Number(process.env.SEEDS ?? 1000);
assert.ok(Number.isSafeInteger(count) && count > 0, 'SEEDS must be a positive integer');

test(`connectivity and placement across ${count} seeds and ${depth} floors`, () => {
  for (let i = 0; i < count; i++) {
    for (let f = 1; f <= depth; f++) {
      const seed = 'test' + i;
      const where = `seed ${seed}, floor ${f}`;
      const { N, M, rooms, spawn, exit, enemies, picks, hit } = generate(seed, f);
      const cell = ({ x, z }) => Math.floor(z) * N + Math.floor(x);
      assert.ok(!hit(spawn.x, spawn.z, .22), where);
      // Independent flood fill with explicit row boundaries.
      const dist = new Int16Array(M.length).fill(-1);
      const queue = [cell(spawn)];
      dist[queue[0]] = 0;
      for (const j of queue) {
        for (const k of [j-1, j+1, j-N, j+N]) {
          if (M[k] && dist[k] < 0 && Math.abs(j % N - k % N) <= 1) {
            dist[k] = dist[j] + 1;
            queue.push(k);
          }
        }
      }
      assert.equal(queue.length, M.reduce((a, b) => a + b, 0), where);
      const distance = r => dist[r.cz * N + r.cx];
      assert.ok(distance(exit) > 0, where);
      assert.equal(distance(exit), Math.max(...rooms.map(distance)), where);
      assert.equal(picks.length, 2, where);
      assert.ok(enemies.length > 0, where);
      for (const [i, e] of enemies.entries()) {
        const type = f < 5 ? 1 : f < 10 ? 2 : 3;
        assert.equal(e.variant, i % 5 === 1 ? type : undefined, where);
      }
      const court = [4, 9, 13].indexOf(f) + 1;
      assert.equal(enemies.filter(e => e.court).length, Number(!!court), where);
      if (court) {
        const { t, hp, x, z, court: region } = enemies[0];
        assert.deepEqual([t, hp, x, z, region],
          [1, [0, 9, 12, 18][court], exit.cx + .5, exit.cz + .5, court], where);
      }
      for (const p of [...enemies, ...picks]) assert.ok(!hit(p.x, p.z, .3), where);
      for (const e of enemies) assert.ok(dist[cell(e)] >= 7, where);
    }
  }
});

test('replaying a seed restores the map, spawn, enemies, pickups and lights', () => {
  for (let f = 1; f <= depth; f++) {
    const snapshot = () => JSON.stringify(generate('ember', f));
    const original = snapshot();
    generate('other', 1);
    assert.equal(snapshot(), original, `floor ${f}`);
  }
});
