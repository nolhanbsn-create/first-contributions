// Exporte des images fixes de vérification dans out/stills/.
// Usage : npm run stills                → scènes 3, 11, 12, 15 (moment le plus chargé)
//         npm run stills -- all         → une image par scène (fin de scène)
//         npm run stills -- 120 450     → frames précises
import path from 'node:path';
import fs from 'node:fs';
import sharp from 'sharp';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const browserExecutable = process.env.REMOTION_BROWSER || undefined;
const outDir = path.resolve('out/stills');
fs.mkdirSync(outDir, {recursive: true});

// Début des scènes (frames à 30 fps) — doit correspondre à src/timeline.ts
const durations = [3.5, 3, 3, 2, 3, 3, 3, 3, 1.5, 3, 3.5, 3.5, 3, 2.5, 3, 3.5].map((s) => Math.round(s * 30));
const starts = durations.reduce((a, d, i) => (a.push(i ? a[i - 1] + durations[i - 1] : 0), a), []);
const at = (scene, offset) => ({name: `scene${String(scene).padStart(2, '0')}`, frame: starts[scene - 1] + offset});

const arg = process.argv.slice(2);
let shots;
if (arg[0] === 'all') shots = durations.map((d, i) => at(i + 1, d - 4));
else if (arg.length) shots = arg.map((f) => ({name: `frame${f}`, frame: Number(f)}));
else shots = [at(3, 86), at(11, 100), at(12, 80), at(15, 86)];

const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id: 'CfsTiktok', browserExecutable});

const overlay = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">
  <rect x="0" y="1770" width="1080" height="150" fill="#00AEEF" fill-opacity="0.28"/>
  <rect x="960" y="0" width="120" height="1920" fill="#00AEEF" fill-opacity="0.28"/>
  <line x1="0" y1="1770" x2="1080" y2="1770" stroke="#00AEEF" stroke-width="3" stroke-dasharray="14 10"/>
  <line x1="960" y1="0" x2="960" y2="1920" stroke="#00AEEF" stroke-width="3" stroke-dasharray="14 10"/>
</svg>`);

for (const s of shots) {
  const output = path.join(outDir, `${s.name}.png`);
  await renderStill({serveUrl, composition, frame: s.frame, output, imageFormat: 'png', browserExecutable});
  await sharp(output).composite([{input: overlay}]).toFile(path.join(outDir, `${s.name}-safezone.png`));
  console.log(`✓ ${s.name} (frame ${s.frame}) → ${output}`);
}
