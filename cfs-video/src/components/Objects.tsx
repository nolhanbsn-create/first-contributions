import React from 'react';
import {Audio, Img, Sequence, staticFile} from 'remotion';
import {C, FONT_SANS} from '../theme';

const STROKE = '#D9D9D9';
const BODY = '#1F1F1F';

/* ---------------- Vitrine / boutique ---------------- */
export const STORE = {x1: 420, x2: 940, top: 900, ground: 1540, door: {x: 445, w: 140, y: 1140}, win: {x: 615, y: 1060, w: 300, h: 380}, watch: {x: 765, y: 1235}};

export const Storefront: React.FC<{light?: number; doorGlow?: number; children?: React.ReactNode}> = ({light = 1, doorGlow = 0, children}) => {
  const {x1, x2, top, ground, door, win} = STORE;
  return (
    <g>
      {/* sol */}
      <line x1={60} y1={ground} x2={1020} y2={ground} stroke="#3A3A3A" strokeWidth={3} />
      {/* façade */}
      <rect x={x1} y={top} width={x2 - x1} height={ground - top} fill={BODY} stroke={STROKE} strokeWidth={3} filter="url(#glowSoft)" />
      {/* enseigne */}
      <rect x={x1 + 20} y={top + 25} width={x2 - x1 - 40} height={75} rx={6} fill="#141414" stroke={STROKE} strokeWidth={2} />
      <path d={`M${(x1 + x2) / 2} ${top + 42} l18 20 l-18 20 l-18 -20 Z`} fill="none" stroke={C.yellow} strokeWidth={3} filter="url(#glowYellow)" />
      <line x1={(x1 + x2) / 2 - 160} y1={top + 62} x2={(x1 + x2) / 2 - 40} y2={top + 62} stroke="#777" strokeWidth={4} strokeLinecap="round" />
      <line x1={(x1 + x2) / 2 + 40} y1={top + 62} x2={(x1 + x2) / 2 + 160} y2={top + 62} stroke="#777" strokeWidth={4} strokeLinecap="round" />
      {/* porte */}
      <rect x={door.x} y={door.y} width={door.w} height={ground - door.y} fill="#121212" stroke={STROKE} strokeWidth={3} />
      <rect x={door.x} y={door.y} width={door.w} height={ground - door.y} fill={C.yellow} opacity={doorGlow * 0.5} filter="url(#glowYellow)" />
      <circle cx={door.x + door.w - 22} cy={door.y + 210} r={6} fill={STROKE} />
      {/* vitrine lumineuse */}
      <rect x={win.x - 18} y={win.y - 18} width={win.w + 36} height={win.h + 36} fill="#FFFFFF" opacity={0.05 * light} filter="url(#glowStrong)" />
      <rect x={win.x} y={win.y} width={win.w} height={win.h} fill="#262626" stroke="#F0F0F0" strokeWidth={4} filter="url(#glowSoft)" />
      <rect x={win.x} y={win.y} width={win.w} height={win.h} fill="url(#windowLight)" opacity={light} />
      {/* reflets */}
      <line x1={win.x + 30} y1={win.y + 120} x2={win.x + 110} y2={win.y + 40} stroke="#FFFFFF" strokeOpacity={0.18} strokeWidth={6} strokeLinecap="round" />
      <line x1={win.x + 50} y1={win.y + 160} x2={win.x + 150} y2={win.y + 60} stroke="#FFFFFF" strokeOpacity={0.1} strokeWidth={3} strokeLinecap="round" />
      {/* socle */}
      <rect x={STORE.watch.x - 60} y={win.y + win.h - 95} width={120} height={95} fill="#303030" stroke="#9A9A9A" strokeWidth={2} />
      <rect x={STORE.watch.x - 75} y={win.y + win.h - 105} width={150} height={14} rx={3} fill="#3A3A3A" stroke="#BDBDBD" strokeWidth={2} />
      {children}
    </g>
  );
};

/* ---------------- Montre de luxe dorée ---------------- */
export const Watch: React.FC<{x: number; y: number; scale?: number; glow?: number}> = ({x, y, scale = 1, glow = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`}>
    <circle r={95} fill="url(#goldHalo)" opacity={0.55 * glow} />
    <g filter="url(#glowYellow)">
      <path d="M-22,-38 L-18,-95 L18,-95 L22,-38 Z" fill={C.gold} stroke="#FFE680" strokeWidth={2} />
      <path d="M-22,38 L-18,95 L18,95 L22,38 Z" fill={C.gold} stroke="#FFE680" strokeWidth={2} />
      {[-80, -64, -48, 52, 68, 84].map((yy) => (
        <line key={yy} x1={-17} y1={yy} x2={17} y2={yy} stroke="#8C6A12" strokeWidth={2} />
      ))}
      <rect x={44} y={-8} width={12} height={16} rx={3} fill={C.yellow} />
      <circle r={48} fill="url(#goldGrad)" stroke="#FFF3B0" strokeWidth={3} />
    </g>
    <circle r={37} fill="#0E0E0E" stroke="#8C6A12" strokeWidth={2} />
    {Array.from({length: 12}).map((_, i) => {
      const a = (i * Math.PI) / 6;
      return <line key={i} x1={Math.sin(a) * 30} y1={-Math.cos(a) * 30} x2={Math.sin(a) * (i % 3 === 0 ? 22 : 26)} y2={-Math.cos(a) * (i % 3 === 0 ? 22 : 26)} stroke={C.yellow} strokeWidth={i % 3 === 0 ? 3 : 1.5} />;
    })}
    <line x1={0} y1={0} x2={0} y2={-24} stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" />
    <line x1={0} y1={0} x2={16} y2={8} stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" />
    <circle r={3.5} fill={C.yellow} />
    <path d="M-30,-14 A33,33 0 0 1 -8,-32" stroke="#FFFFFF" strokeOpacity={0.35} strokeWidth={4} fill="none" strokeLinecap="round" />
  </g>
);

/* ---------------- Étincelles ---------------- */
const star = (r: number) => `M0,${-r} C${r * 0.12},${-r * 0.12} ${r * 0.12},${-r * 0.12} ${r},0 C${r * 0.12},${r * 0.12} ${r * 0.12},${r * 0.12} 0,${r} C${-r * 0.12},${r * 0.12} ${-r * 0.12},${r * 0.12} ${-r},0 C${-r * 0.12},${-r * 0.12} ${-r * 0.12},${-r * 0.12} 0,${-r} Z`;

export const Sparkles: React.FC<{frame: number; points: Array<[number, number, number, number]>; color?: string; speed?: number; opacity?: number}> = ({frame, points, color = C.yellow, speed = 0.2, opacity = 1}) => (
  <g filter="url(#glowYellow)" opacity={opacity}>
    {points.map(([x, y, r, ph], i) => {
      const s = Math.pow(Math.max(0, Math.sin(frame * speed + ph)), 2);
      return s > 0.01 ? <path key={i} d={star(r)} transform={`translate(${x} ${y}) scale(${s}) rotate(${frame * 2})`} fill={i % 3 === 0 ? '#FFFFFF' : color} /> : null;
    })}
  </g>
);

/** Explosion d'étincelles (frame relative au départ). */
export const Burst: React.FC<{frame: number; x: number; y: number; count?: number; radius?: number; dur?: number}> = ({frame, x, y, count = 16, radius = 320, dur = 40}) => {
  if (frame < 0 || frame > dur) return null;
  const t = frame / dur;
  return (
    <g filter="url(#glowYellow)">
      {Array.from({length: count}).map((_, i) => {
        const a = (i / count) * Math.PI * 2 + (i % 2) * 0.2;
        const d = radius * (1 - Math.pow(1 - t, 3)) * (0.6 + 0.4 * ((i * 7) % 5) / 4);
        const s = (1 - t) * (i % 2 ? 16 : 24);
        return <path key={i} d={star(s)} transform={`translate(${x + Math.cos(a) * d} ${y + Math.sin(a) * d + t * t * 80})`} fill={i % 3 === 0 ? '#FFFFFF' : C.yellow} />;
      })}
    </g>
  );
};

/* ---------------- Grand téléphone ---------------- */
export const PHONE_SCREEN_INSET = 18;
export const BigPhone: React.FC<{x: number; y: number; w: number; h: number; children?: React.ReactNode}> = ({x, y, w, h, children}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect width={w} height={h} rx={w * 0.14} fill="#151515" stroke="#EDEDED" strokeWidth={5} filter="url(#glowSoft)" />
    <rect x={PHONE_SCREEN_INSET} y={PHONE_SCREEN_INSET} width={w - 2 * PHONE_SCREEN_INSET} height={h - 2 * PHONE_SCREEN_INSET} rx={w * 0.11} fill="#0C0C0C" stroke="#333" strokeWidth={2} />
    <rect x={w / 2 - w * 0.15} y={PHONE_SCREEN_INSET + 16} width={w * 0.3} height={30} rx={15} fill="#000" stroke="#2A2A2A" strokeWidth={2} />
    <rect x={w + 2} y={h * 0.2} width={5} height={90} rx={2} fill="#BDBDBD" />
    {children}
  </g>
);

/* ---------------- Notification de vente ---------------- */
export const Notification: React.FC<{x: number; y: number; w: number; amount?: string; opacity?: number; scale?: number; highlight?: number}> = ({x, y, w, amount = '+29,99 €', opacity = 1, scale = 1, highlight = 0}) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} opacity={opacity}>
    <rect width={w} height={112} rx={26} fill="#262626" stroke={highlight > 0 ? C.yellow : '#5A5A5A'} strokeOpacity={0.4 + 0.6 * highlight} strokeWidth={2.5} filter={highlight > 0.5 ? 'url(#glowSoft)' : undefined} />
    <rect x={18} y={24} width={64} height={64} rx={16} fill="url(#goldGrad)" />
    <text x={50} y={70} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={34} fill="#0A0A0A">€</text>
    <text x={100} y={47} fontFamily={FONT_SANS} fontWeight={900} fontSize={24} fill="#FFFFFF">Nouvelle vente</text>
    <text x={w - 22} y={45} textAnchor="end" fontFamily={FONT_SANS} fontWeight={600} fontSize={18} fill="#8A8A8A">maint.</text>
    <text x={100} y={90} fontFamily={FONT_SANS} fontWeight={900} fontSize={34} fill={C.yellow} filter="url(#glowSoft)">{amount}</text>
  </g>
);

/* ---------------- Ordinateur portable ---------------- */
export const LAPTOP = {cx: 700, screenTop: 1030, w: 420, h: 280};
export const Laptop: React.FC<{children?: React.ReactNode; screenGlow?: number}> = ({children, screenGlow = 0}) => {
  const {cx, screenTop, w, h} = LAPTOP;
  const x = cx - w / 2;
  const by = screenTop + h;
  return (
    <g>
      {/* bureau */}
      <line x1={450} y1={by + 26} x2={960} y2={by + 26} stroke="#BDBDBD" strokeWidth={4} filter="url(#glowSoft)" />
      <line x1={490} y1={by + 26} x2={490} y2={1540} stroke="#5A5A5A" strokeWidth={6} />
      <line x1={920} y1={by + 26} x2={920} y2={1540} stroke="#5A5A5A" strokeWidth={6} />
      {/* écran */}
      <rect x={x} y={screenTop} width={w} height={h} rx={16} fill={BODY} stroke={STROKE} strokeWidth={4} filter="url(#glowSoft)" />
      <rect x={x + 16} y={screenTop + 16} width={w - 32} height={h - 32} rx={6} fill="#0F0F0F" />
      <rect x={x + 16} y={screenTop + 16} width={w - 32} height={h - 32} rx={6} fill={C.yellow} opacity={screenGlow * 0.18} filter="url(#glowYellow)" />
      <g>{children}</g>
      {/* base */}
      <path d={`M${x - 40},${by + 26} L${x + w + 40},${by + 26} L${x + w},${by} L${x},${by} Z`} fill="#2A2A2A" stroke={STROKE} strokeWidth={3} strokeLinejoin="round" />
      <line x1={cx - 50} y1={by + 14} x2={cx + 50} y2={by + 14} stroke="#777" strokeWidth={3} strokeLinecap="round" />
    </g>
  );
};

/* ---------------- Icônes (ebook, play, template) ---------------- */
export const Icon: React.FC<{kind: 'ebook' | 'play' | 'template'; x: number; y: number; scale?: number; opacity?: number; rot?: number}> = ({kind, x, y, scale = 1, opacity = 1, rot = 0}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${scale})`} opacity={opacity} filter="url(#glowSoft)">
    {kind === 'ebook' && (
      <g>
        <rect x={-42} y={-52} width={84} height={104} rx={8} fill="#232323" stroke="#FFFFFF" strokeWidth={4} />
        <line x1={-30} y1={-52} x2={-30} y2={52} stroke={C.yellow} strokeWidth={5} />
        <line x1={-16} y1={-22} x2={28} y2={-22} stroke="#BDBDBD" strokeWidth={5} strokeLinecap="round" />
        <line x1={-16} y1={-4} x2={20} y2={-4} stroke="#BDBDBD" strokeWidth={5} strokeLinecap="round" />
        <line x1={-16} y1={14} x2={28} y2={14} stroke="#BDBDBD" strokeWidth={5} strokeLinecap="round" />
      </g>
    )}
    {kind === 'play' && (
      <g>
        <rect x={-58} y={-42} width={116} height={84} rx={14} fill="#232323" stroke="#FFFFFF" strokeWidth={4} />
        <path d="M-12,-20 L22,0 L-12,20 Z" fill={C.yellow} stroke={C.yellow} strokeWidth={4} strokeLinejoin="round" />
      </g>
    )}
    {kind === 'template' && (
      <g>
        <rect x={-46} y={-50} width={92} height={100} rx={8} fill="#232323" stroke="#FFFFFF" strokeWidth={4} />
        <rect x={-34} y={-38} width={68} height={22} rx={3} fill={C.yellow} />
        <rect x={-34} y={-8} width={30} height={46} rx={3} fill="none" stroke="#BDBDBD" strokeWidth={4} />
        <line x1={6} y1={-4} x2={34} y2={-4} stroke="#BDBDBD" strokeWidth={4} strokeLinecap="round" />
        <line x1={6} y1={14} x2={34} y2={14} stroke="#BDBDBD" strokeWidth={4} strokeLinecap="round" />
        <line x1={6} y1={32} x2={26} y2={32} stroke="#BDBDBD" strokeWidth={4} strokeLinecap="round" />
      </g>
    )}
  </g>
);

/* ---------------- Logo CFS (fond transparent + glow doré) ---------------- */
export const Logo: React.FC<{cx: number; cy: number; width: number; scale?: number; opacity?: number; glow?: number}> = ({cx, cy, width, scale = 1, opacity = 1, glow = 1}) => (
  <Img
    src={staticFile('cfs-logo-transparent.png')}
    style={{
      position: 'absolute',
      left: cx - width / 2,
      top: cy,
      width,
      transform: `translateY(-50%) scale(${scale})`,
      opacity,
      filter: `drop-shadow(0 0 ${6 * glow}px ${C.yellow}) drop-shadow(0 0 ${22 * glow}px ${C.gold}) drop-shadow(0 0 ${48 * glow}px rgba(212,168,44,0.7))`,
    }}
  />
);

/* ---------------- Effets sonores ---------------- */
export type SfxName = 'ding' | 'whoosh' | 'boom' | 'tic';
/** Volume global des bruitages (sous la voix off). */
export const SFX_VOLUME = 0.55;
export const Sfx: React.FC<{at: number; name: SfxName; volume?: number}> = ({at, name, volume = 1}) => (
  <Sequence from={Math.max(0, Math.round(at))} durationInFrames={30} layout="none">
    <Audio src={staticFile(`sfx/${name}.wav`)} volume={volume * SFX_VOLUME} />
  </Sequence>
);
