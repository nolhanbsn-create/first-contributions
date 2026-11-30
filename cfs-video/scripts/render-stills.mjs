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

// Durées lues depuis src/timeline.ts (30 fps)
const tl = fs.readFileSync('src/timeline.ts', 'utf8');
const scenes = [...tl.matchAll(/id: '([^']+)', seconds: ([\d.]+)/g)].map((m) => ({id: m[1], frames: Math.round(Number(m[2]) * 30)}));
const startOf = {};
let acc = 0;
for (const s of scenes) { startOf[s.id] = acc; acc += s.frames; }
const at = (id, offset) => ({name: `scene-${id}`, frame: startOf[id] + offset});

const arg = process.argv.slice(2);
let shots;
if (arg[0] === 'all') shots = scenes.map((s) => at(s.id, s.frames - 4));
else if (arg.length) shots = arg.map((f) => ({name: `frame${f}`, frame: Number(f)}));
else shots = [at('03-rien', 86), at('11-autres', 100), at('12-fait', 80), at('15-prix', 86)];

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
