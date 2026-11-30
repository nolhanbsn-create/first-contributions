// 8. « Il a posté. Chaque. *Jour.* » — il filme avec son téléphone, calendrier Jour 1 → Jour 90.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const START = 8, END = 76, LAST = 90;
export const dayAt = (f: number) => (f < START ? 1 : f >= END ? LAST : 1 + Math.floor((LAST - 1) * Math.pow((f - START) / (END - START), 2.1)));

const CAL = {x: 600, y: 930, w: 310, h: 360};

const Page: React.FC<{day: number; y?: number; rot?: number; opacity?: number; hot?: number}> = ({day, y = 0, rot = 0, opacity = 1, hot = 0}) => (
  <g transform={`translate(${CAL.x + CAL.w / 2} ${CAL.y + y}) rotate(${rot}) translate(${-CAL.w / 2} 0)`} opacity={opacity}>
    <rect width={CAL.w} height={CAL.h} rx={20} fill="#1F1F1F" stroke={hot ? C.yellow : '#D9D9D9'} strokeWidth={4} filter="url(#glowSoft)" />
    <path d={`M0,20 Q0,0 20,0 L${CAL.w - 20},0 Q${CAL.w},0 ${CAL.w},20 L${CAL.w},86 L0,86 Z`} fill={C.gold} />
    <text x={CAL.w / 2} y={60} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={34} fill="#0A0A0A" letterSpacing={4}>JOUR</text>
    <text x={CAL.w / 2} y={262} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={150} fill={hot ? C.yellow : '#FFFFFF'} filter={hot ? 'url(#glowYellow)' : undefined}>
      {day}
    </text>
    <text x={CAL.w / 2} y={325} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={24} fill="#8A8A8A">1 vidéo postée</text>
  </g>
);

export const Scene08Post: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const cal = pop(f, 0, 10);
  const day = dayAt(f);
  // dernière frame où le jour a changé → page qui s'envole
  let lastChange = -100;
  for (let k = f; k > START; k--) if (dayAt(k) !== dayAt(k - 1)) { lastChange = k; break; }
  const fly = progress(f, lastChange, 5);
  const prevDay = dayAt(lastChange - 1);
  const final = pop(f, END, 12, 2.5);
  const tics: number[] = [];
  for (let k = START + 1; k <= END; k++) if (dayAt(k) !== dayAt(k - 1)) tics.push(k);
  const sway = Math.sin(f * 0.3) * 3;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1540} x2={1020} y2={1540} stroke="#3A3A3A" strokeWidth={3} />
        <StickFigure x={300} ground={1540} pose={{...STAND, lean: -3, head: -6, rSh: 112 + sway, rEl: -22, lSh: 28, lEl: 40}} phone={1} recBlink={Math.floor(f / 8) % 2 === 0} />
        {/* mini-vidéos qui s'envolent du téléphone */}
        {Array.from({length: 7}).map((_, i) => {
          const t = progress(f, 6 + i * 10, 22);
          if (t <= 0 || t >= 1) return null;
          return <rect key={i} x={440 + Math.sin(i * 2.1) * 30 * t} y={1080 - t * 240} width={34} height={56} rx={6} fill="#1F1F1F" stroke={C.yellow} strokeWidth={3} opacity={1 - t} />;
        })}
        <g transform={`translate(${CAL.x + CAL.w / 2} ${CAL.y + CAL.h / 2}) scale(${cal * (1 + 0.12 * final - 0.12 * progress(f, END + 6, 8) * final)}) translate(${-CAL.x - CAL.w / 2} ${-CAL.y - CAL.h / 2})`}>
          {[24, 12].map((o) => (
            <rect key={o} x={CAL.x + o / 2} y={CAL.y + o} width={CAL.w - o} height={CAL.h} rx={20} fill="#161616" stroke="#4A4A4A" strokeWidth={3} />
          ))}
          <Page day={day} hot={day === LAST ? 1 : 0} />
          {fly < 1 && lastChange > 0 && <Page day={prevDay} y={-fly * 260} rot={-fly * 18} opacity={1 - fly} />}
          {[0.25, 0.5, 0.75].map((r) => (
            <rect key={r} x={CAL.x + CAL.w * r - 7} y={CAL.y - 20} width={14} height={40} rx={7} fill="#D9D9D9" />
          ))}
        </g>
      </Stage>
      {tics.map((k) => (
        <Sfx key={k} at={k} name="tic" volume={0.55} />
      ))}
      <Sfx at={END} name="whoosh" volume={0.6} />
    </SceneLayout>
  );
};
