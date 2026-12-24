// Builds the packed version of the game and reports its size.
//   index.html  ->  dist/index.html  ->  dist/game.zip
// Usage: npm run build            (full Roadroller search, slower, smallest)
//        npm run build -- --fast   (skip the Roadroller search)

import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { minify } from 'terser';
import { Packer } from 'roadroller';
import JSZip from 'jszip';

const LIMIT = 64 * 1024; // Maximum release ZIP size, including archive headers
const fast = process.argv.includes('--fast');

const src = await readFile('index.html', 'utf8');
const open = src.indexOf('<script>'), close = src.lastIndexOf('</script>');
if (open < 0 || close < 0) throw new Error('index.html needs one inline <script> block');

// Only inline WebGL2 constants used by the game's gl context.
const enums = {
  ARRAY_BUFFER: 34962, CLAMP_TO_EDGE: 33071, COLOR_BUFFER_BIT: 16384,
  COMPILE_STATUS: 35713, DEPTH_BUFFER_BIT: 256, DEPTH_TEST: 2929,
  DYNAMIC_DRAW: 35048, ELEMENT_ARRAY_BUFFER: 34963, FLOAT: 5126,
  FRAGMENT_SHADER: 35632, NEAREST: 9728, R8: 33321, RED: 6403,
  STATIC_DRAW: 35044, TEXTURE_2D: 3553, TEXTURE_MAG_FILTER: 10240,
  TEXTURE_MIN_FILTER: 10241, TEXTURE_WRAP_S: 10242, TEXTURE_WRAP_T: 10243,
  TRIANGLES: 4, UNPACK_ALIGNMENT: 3317, UNSIGNED_BYTE: 5121,
  UNSIGNED_INT: 5125, VERTEX_SHADER: 35633,
};

// Preserve the version line. Leave more complex shaders alone.
function compactShader(source, header, body) {
  if (/#|\/\*|\$\{/.test(body)) return source;
  return header + body.replace(/\/\/[^\n]*/g, '').replace(/\n/g, ' ') + '`';
}

// 1. Strip debug hooks and compact the two GLSL literals before minifying.
const js = src.slice(open + 8, close).replace(/\n\/\/ debug hooks[^\n]*\nwindow\._dbg=\{[\s\S]*?\};\n/, '\n');
const compact = js
  .replace(/(const [VF]S=`#version 300 es\n)([^`]*)`/g, compactShader)
  .replace(/\bgl\.([A-Z][A-Z_0-9]*)\b/g, (expr, name) => enums[name] ?? expr);
const { code } = await minify(compact, {
  compress: { passes: 3, unsafe: true },
  mangle: true,
  toplevel: true,
});

// 2. Pack with Roadroller.
const packer = new Packer([{ data: code, type: 'js', action: 'eval' }], {});
if (!fast) await packer.optimize(1);
const { firstLine, secondLine } = packer.makeDecoder();
const packed = firstLine + secondLine;

// 3. Collapse whitespace in the HTML and CSS around the script.
const head = src.slice(0, open)
  .replace(/<[^>]+>/g, tag => tag.replace(/="([a-z0-9]+)"/g, '=$1'))
  .replace(/\s+/g, ' ').replace(/ ?([{};:,>]) ?/g, '$1');
const html = `${head}<script>${packed}</script>`;

// 4. Zip at maximum compression.
const zip = new JSZip();
zip.file('index.html', html);
const buf = await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE', compressionOptions: { level: 9 } });

await mkdir('dist', { recursive: true });
await writeFile('dist/index.html', html);
await writeFile('dist/game.zip', buf);

const kb = n => (n / 1024).toFixed(2) + ' KB';
console.log(`source        ${src.length.toString().padStart(6)} bytes  ${kb(src.length)}`);
console.log(`minified      ${code.length.toString().padStart(6)} bytes  ${kb(code.length)}`);
console.log(`packed html   ${html.length.toString().padStart(6)} bytes  ${kb(html.length)}`);
console.log(`zipped        ${buf.length.toString().padStart(6)} bytes  ${kb(buf.length)}`);
const left = LIMIT - buf.length;
console.log(left >= 0
  ? `\n${left} bytes left of the ${LIMIT}-byte (${LIMIT / 1024} KB) budget`
  : `\nOVER the ${LIMIT}-byte (${LIMIT / 1024} KB) budget by ${-left} bytes`);

if (!fast && left < 0) process.exitCode = 1;
