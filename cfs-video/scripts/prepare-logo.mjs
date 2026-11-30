// Rend le fond doré de ./cfs-logo.png transparent : on ne garde que les lettres claires
// (alpha calculé à partir du canal le plus faible : blanc ≈ 255, doré ≈ 40-80).
// Résultat : public/cfs-logo-transparent.png (lettres blanches, recadré).
import sharp from 'sharp';
const LOW = 150, HIGH = 225; // seuils de transition (à ajuster si besoin)
const {data, info} = await sharp('cfs-logo.png').ensureAlpha().raw().toBuffer({resolveWithObject: true});
const out = Buffer.alloc(info.width * info.height * 4);
for (let i = 0; i < info.width * info.height; i++) {
  const r = data[i * 4], g = data[i * 4 + 1], b = data[i * 4 + 2], a = data[i * 4 + 3];
  const m = Math.min(r, g, b);
  let t = (m - LOW) / (HIGH - LOW);
  t = Math.max(0, Math.min(1, t));
  t = t * t * (3 - 2 * t);
  out[i * 4] = 255; out[i * 4 + 1] = 255; out[i * 4 + 2] = 255;
  out[i * 4 + 3] = Math.round(t * a);
}
await sharp(out, {raw: {width: info.width, height: info.height, channels: 4}})
  .trim({threshold: 1}).extend({top: 20, bottom: 20, left: 20, right: 20, background: {r: 0, g: 0, b: 0, alpha: 0}})
  .png().toFile('public/cfs-logo-transparent.png');
const meta = await sharp('public/cfs-logo-transparent.png').metadata();
console.log(`public/cfs-logo-transparent.png ${meta.width}x${meta.height}`);
