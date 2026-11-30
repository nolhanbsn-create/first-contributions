// Génère un logo PROVISOIRE ./cfs-logo.png (lettres blanches "CFS" sur fond doré).
// Remplace ce fichier par ton vrai logo, puis lance `npm run logo`.
import sharp from 'sharp';
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#E8BE3E"/><stop offset="1" stop-color="#C29420"/></linearGradient></defs>
  <rect width="800" height="800" rx="90" fill="url(#g)"/>
  <text x="400" y="480" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold"
        font-size="270" letter-spacing="-8" fill="#FFFFFF">CFS</text>
</svg>`;
await sharp(Buffer.from(svg)).png().toFile('cfs-logo.png');
console.log('cfs-logo.png (provisoire) créé');
