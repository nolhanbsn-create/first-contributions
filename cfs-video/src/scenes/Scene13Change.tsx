// 13. « La CFS *change* » — carte « Skool » (icône générique) qui se fissure, puis site construit bloc par bloc.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeInOut, pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {WebsiteLogo, WebsiteSvg} from '../components/Website';
import {FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const CARD = {cx: 520, cy: 1100, w: 560, h: 340};
const x1 = CARD.cx - CARD.w / 2, x2 = CARD.cx + CARD.w / 2, y1 = CARD.cy - CARD.h / 2, y2 = CARD.cy + CARD.h / 2;
const CRACK: Array<[number, number]> = [[535, y1], [500, 990], [548, 1045], [503, 1105], [552, 1165], [508, 1225], [530, y2]];
const crackStr = CRACK.map((p) => p.join(',')).join(' ');
export const CRACK_AT = 18, SPLIT_AT = 34, BUILD_AT = 50;

const Card: React.FC = () => (
  <g>
    <rect x={x1} y={y1} width={CARD.w} height={CARD.h} rx={30} fill="#2A2A2A" stroke="#8A8A8A" strokeWidth={4} />
    {/* icône communauté générique : 3 personnes */}
    {[-70, 0, 70].map((dx, i) => (
      <g key={i} transform={`translate(${CARD.cx + dx} ${1035 + (i === 1 ? -8 : 0)})`} opacity={i === 1 ? 1 : 0.75}>
        <circle r={i === 1 ? 26 : 21} fill="#BDBDBD" />
        <path d={i === 1 ? 'M-44,72 Q-44,30 0,30 Q44,30 44,72 Z' : 'M-36,62 Q-36,26 0,26 Q36,26 36,62 Z'} fill="#BDBDBD" />
      </g>
    ))}
    <text x={CARD.cx} y={1205} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={64} fill="#E6E6E6">Skool</text>
  </g>
);

export const Scene13Change: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const cardIn = pop(f, 0, 10);
  const crack = progress(f, CRACK_AT, 10);
  const split = easeInOut(f, SPLIT_AT, 18);
  const b = (k: number) => pop(f, BUILD_AT + k * 5, 10, 1.6);
  const build = [b(0), b(1), b(2), b(3), b(3.6), b(4.2), b(5)];
  return (
    <SceneLayout text={text}>
      <Stage>
        <defs>
          <clipPath id="leftHalf"><polygon points={`${x1 - 10},${y1 - 10} ${crackStr} ${x1 - 10},${y2 + 10}`} /></clipPath>
          <clipPath id="rightHalf"><polygon points={`${x2 + 10},${y1 - 10} ${crackStr} ${x2 + 10},${y2 + 10}`} /></clipPath>
        </defs>
        {f < SPLIT_AT ? (
          <g transform={`translate(${CARD.cx} ${CARD.cy}) scale(${cardIn}) translate(${-CARD.cx} ${-CARD.cy}) translate(${f >= CRACK_AT ? Math.sin(f * 3) * 4 : 0} 0)`}>
            <Card />
            <polyline points={crackStr} fill="none" stroke="#FFFFFF" strokeWidth={5} strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - crack} filter="url(#glowSoft)" />
          </g>
        ) : split < 1 ? (
          <g opacity={1 - split}>
            <g clipPath="url(#leftHalf)" transform={`translate(${-90 * split} ${260 * split * split}) rotate(${-14 * split} ${x1} ${y2})`}><Card /></g>
            <g clipPath="url(#rightHalf)" transform={`translate(${90 * split} ${260 * split * split}) rotate(${14 * split} ${x2} ${y2})`}><Card /></g>
          </g>
        ) : null}
        <WebsiteSvg build={build} />
      </Stage>
      <WebsiteLogo build={build[1]} />
      <Sfx at={CRACK_AT} name="tic" volume={0.8} />
      <Sfx at={SPLIT_AT} name="whoosh" volume={0.7} />
      <Sfx at={BUILD_AT} name="whoosh" volume={0.5} />
    </SceneLayout>
  );
};
