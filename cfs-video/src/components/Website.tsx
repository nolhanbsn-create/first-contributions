import React from 'react';
import {C, FONT_SANS} from '../theme';
import {Logo} from './Objects';

/** Site web CFS construit bloc par bloc. build[i] / lit[i] ∈ [0..1]. */
export const SITE = {x: 110, y: 760, w: 820, h: 800};

// Blocs : 0 = cadre navigateur, 1 = header, 2 = hero, 3-5 = cartes, 6 = section
const BLOCKS = {
  header: {x: 140, y: 830, w: 760, h: 80},
  hero: {x: 140, y: 930, w: 760, h: 220},
  cards: [0, 1, 2].map((i) => ({x: 140 + i * 260, y: 1170, w: 240, h: 190})),
  section: {x: 140, y: 1380, w: 760, h: 150},
};

const Block: React.FC<{b: {x: number; y: number; w: number; h: number}; build: number; lit: number; children?: React.ReactNode}> = ({b, build, lit, children}) => {
  if (build <= 0) return null;
  const cx = b.x + b.w / 2, cy = b.y + b.h / 2;
  return (
    <g transform={`translate(${cx} ${cy}) scale(${build}) translate(${-cx} ${-cy})`} opacity={Math.min(1, build * 1.5)}>
      <rect x={b.x} y={b.y} width={b.w} height={b.h} rx={14} fill="#1C1C1C" stroke={lit > 0 ? C.yellow : '#6A6A6A'} strokeWidth={2.5 + lit * 1.5} />
      {lit > 0 && <rect x={b.x} y={b.y} width={b.w} height={b.h} rx={14} fill={C.yellow} fillOpacity={0.1 * lit} stroke={C.yellow} strokeOpacity={lit} strokeWidth={4} filter="url(#glowYellow)" />}
      {children}
    </g>
  );
};

const bar = (x: number, y: number, w: number, h: number, color: string, key?: React.Key) => (
  <rect key={key} x={x} y={y} width={w} height={h} rx={h / 2} fill={color} />
);

export const WebsiteSvg: React.FC<{build: number[]; lit?: number[]}> = ({build, lit = []}) => {
  const L = (i: number) => lit[i] ?? 0;
  const accent = (i: number) => (L(i) > 0.5 ? C.yellow : '#BDBDBD');
  const {x, y, w, h} = SITE;
  const f = build[0] ?? 0;
  return (
    <g>
      {f > 0 && (
        <g transform={`translate(${x + w / 2} ${y + h / 2}) scale(${f}) translate(${-x - w / 2} ${-y - h / 2})`} opacity={Math.min(1, f * 1.5)}>
          <rect x={x} y={y} width={w} height={h} rx={22} fill="#121212" stroke="#E6E6E6" strokeWidth={4} filter="url(#glowSoft)" />
          <line x1={x} y1={y + 52} x2={x + w} y2={y + 52} stroke="#3A3A3A" strokeWidth={2} />
          {[0, 1, 2].map((i) => <circle key={i} cx={x + 30 + i * 26} cy={y + 26} r={8} fill={i === 0 ? C.yellow : '#555'} />)}
          <rect x={x + 130} y={y + 12} width={420} height={28} rx={14} fill="#222" stroke="#444" />
          <text x={x + 150} y={y + 32} fontFamily={FONT_SANS} fontWeight={600} fontSize={18} fill="#9A9A9A">cfs-formation.fr</text>
        </g>
      )}
      <Block b={BLOCKS.header} build={build[1] ?? 0} lit={0}>
        {[0, 1, 2].map((i) => bar(560 + i * 90, 864, 64, 10, '#777', i))}
        <rect x={810} y={850} width={74} height={40} rx={20} fill="none" stroke={C.yellow} strokeWidth={3} />
      </Block>
      <Block b={BLOCKS.hero} build={build[2] ?? 0} lit={L(0)}>
        {bar(180, 975, 460, 30, '#FFFFFF')}
        {bar(180, 1022, 340, 30, '#FFFFFF')}
        {bar(180, 1072, 300, 14, '#777')}
        <rect x={680} y={990} width={190} height={64} rx={32} fill={C.yellow} filter={L(0) > 0.5 ? 'url(#glowYellow)' : undefined} />
        <text x={775} y={1031} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={21} fill="#0A0A0A">REJOINDRE</text>
      </Block>
      {BLOCKS.cards.map((b, i) => (
        <Block key={i} b={b} build={build[3 + i] ?? 0} lit={L(1 + i)}>
          <circle cx={b.x + 50} cy={b.y + 52} r={26} fill="none" stroke={accent(1 + i)} strokeWidth={4} />
          {i === 0 && <path d={`M${b.x + 42},${b.y + 40} L${b.x + 64},${b.y + 52} L${b.x + 42},${b.y + 64} Z`} fill={accent(1)} />}
          {i === 1 && <path d={`M${b.x + 38},${b.y + 52} l9,10 l17,-20`} fill="none" stroke={accent(2)} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />}
          {i === 2 && <path d={`M${b.x + 36},${b.y + 62} l10,-10 l8,6 l14,-16`} fill="none" stroke={accent(3)} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />}
          {bar(b.x + 26, b.y + 104, 170, 14, '#E6E6E6')}
          {bar(b.x + 26, b.y + 132, 130, 10, '#6A6A6A')}
          {bar(b.x + 26, b.y + 154, 150, 10, '#6A6A6A')}
        </Block>
      ))}
      <Block b={BLOCKS.section} build={build[6] ?? 0} lit={L(4)}>
        <rect x={170} y={1405} width={200} height={100} rx={10} fill="#262626" stroke={accent(4)} strokeWidth={3} />
        <path d="M185,1490 l50,-45 l35,30 l25,-20 l60,35 Z" fill={accent(4)} opacity={0.7} />
        {bar(400, 1420, 380, 18, '#E6E6E6')}
        {bar(400, 1455, 440, 10, '#6A6A6A')}
        {bar(400, 1478, 320, 10, '#6A6A6A')}
      </Block>
    </g>
  );
};

/** Logo HTML du header (à placer hors du <svg>). */
export const WebsiteLogo: React.FC<{build: number}> = ({build}) =>
  build > 0 ? <Logo cx={240} cy={870} width={150} scale={build} opacity={Math.min(1, build * 1.5)} glow={0.6} /> : null;
