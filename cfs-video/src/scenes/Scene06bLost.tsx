// 6b. « Au début, il ne *comprenait* rien » — il se gratte la tête, des « ? » apparaissent.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {Laptop, LAPTOP, Sfx} from '../components/Objects';
import {SCRATCH, StickFigure} from '../components/StickFigure';
import {C, FONT_SERIF} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const MARKS = [{x: 250, y: 900, at: 6, s: 1}, {x: 380, y: 830, at: 16, s: 1.3}, {x: 470, y: 930, at: 26, s: 0.9}];

export const Scene06bLost: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const scratch = Math.sin(f * 1.2) * 6;
  const sx = LAPTOP.cx - LAPTOP.w / 2 + 40;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1540} x2={1020} y2={1540} stroke="#3A3A3A" strokeWidth={3} />
        <Laptop>
          {/* écran confus : lignes en désordre */}
          {[0, 1, 2, 3, 4].map((i) => (
            <line key={i} x1={sx} y1={LAPTOP.screenTop + 60 + i * 38} x2={sx + 120 + ((i * 97 + Math.floor(f / 6) * 41) % 200)} y2={LAPTOP.screenTop + 60 + i * 38} stroke="#5A5A5A" strokeWidth={10} strokeLinecap="round" />
          ))}
        </Laptop>
        <StickFigure x={350} ground={1540} pose={{...SCRATCH, rEl: SCRATCH.rEl + scratch}} />
        {MARKS.map((m, i) => {
          const p = pop(f, m.at, 12, 2.4);
          return p > 0 ? (
            <text key={i} x={m.x} y={m.y + Math.sin(f * 0.2 + i) * 8} textAnchor="middle" fontFamily={FONT_SERIF} fontStyle="italic" fontWeight={700} fontSize={120 * m.s * p} fill={i === 1 ? C.yellow : '#FFFFFF'} filter="url(#glowSoft)">
              ?
            </text>
          ) : null;
        })}
      </Stage>
      {MARKS.map((m) => <Sfx key={m.at} at={m.at} name="tic" volume={0.6} />)}
    </SceneLayout>
  );
};
