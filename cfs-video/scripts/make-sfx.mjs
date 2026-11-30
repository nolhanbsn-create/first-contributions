// Génère les effets sonores (WAV 44,1 kHz mono) dans public/sfx/.
import fs from 'node:fs';
const SR = 44100;
let seed = 12345;
const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff) * 2 - 1;

function writeWav(name, samples) {
  const buf = Buffer.alloc(44 + samples.length * 2);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + samples.length * 2, 4); buf.write('WAVE', 8);
  buf.write('fmt ', 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 2, 28); buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(samples.length * 2, 40);
  const peak = Math.max(...samples.map(Math.abs)) || 1;
  samples.forEach((s, i) => buf.writeInt16LE(Math.round((s / peak) * 0.89 * 32767), 44 + i * 2));
  fs.writeFileSync(`public/sfx/${name}.wav`, buf);
  console.log(`public/sfx/${name}.wav  ${(samples.length / SR).toFixed(2)}s`);
}
const gen = (dur, fn) => Array.from({length: Math.floor(dur * SR)}, (_, i) => fn(i / SR, i));

// DING : cloche claire (fondamentale + partiels inharmoniques), attaque rapide, décroissance exp.
writeWav('ding', gen(0.9, (t) => {
  const env = Math.min(1, t / 0.003) * Math.exp(-t * 5.5);
  const f = 1567.98; // Sol6
  return env * (Math.sin(2 * Math.PI * f * t) + 0.45 * Math.sin(2 * Math.PI * f * 2.01 * t) * Math.exp(-t * 6)
    + 0.25 * Math.sin(2 * Math.PI * f * 2.76 * t) * Math.exp(-t * 10) + 0.5 * Math.sin(2 * Math.PI * 1046.5 * t) * Math.exp(-t * 9));
}));

// WHOOSH : bruit filtré (passe-bande glissant) avec enveloppe en cloche.
{
  const dur = 0.55; let lp1 = 0, lp2 = 0;
  writeWav('whoosh', gen(dur, (t) => {
    const x = t / dur;
    const env = Math.pow(Math.sin(Math.PI * Math.pow(x, 0.7)), 2);
    const cutoff = 300 + 3200 * Math.sin(Math.PI * x);
    const a = 1 - Math.exp(-2 * Math.PI * cutoff / SR);
    lp1 += a * (rnd() - lp1);
    lp2 += (a * 0.25) * (lp1 - lp2);
    return env * (lp1 - lp2);
  }));
}

// BOOM / THUD : sinus grave en glissando descendant + clic bruité à l'attaque.
{
  let phase = 0, lp = 0;
  writeWav('boom', gen(0.8, (t) => {
    const f = 45 + 110 * Math.exp(-t * 18);
    phase += 2 * Math.PI * f / SR;
    lp += 0.15 * (rnd() - lp);
    const body = Math.sin(phase) * Math.exp(-t * 5) * Math.min(1, t / 0.002);
    const click = lp * Math.exp(-t * 60) * 1.4;
    return Math.tanh(1.6 * (body + click));
  }));
}

// TIC : petit clic sec (bruit + sinus aigu très court).
writeWav('tic', gen(0.05, (t) => {
  const env = Math.exp(-t * 160);
  return env * (0.6 * rnd() + Math.sin(2 * Math.PI * 3200 * t));
}));
