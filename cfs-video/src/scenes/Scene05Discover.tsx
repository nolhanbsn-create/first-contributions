// 5. « Puis il a découvert la *CFS* » — flash jaune, logo au-dessus de la tête (ampoule), il relève la tête.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {easeOut, pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Logo, Sfx} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {C} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const Scene05Discover: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const flash = 1 - progress(f, 0, 9);
  // l'« ampoule » : clignote puis s'allume franchement
  const flicker = f < 10 ? (f % 4 < 2 ? 0.25 : 0.05) : 1;
  const on = pop(f, 10, 14, 2);
  const lookUp = easeOut(f, 16, 14);
  const rays = progress(f, 10, 20);
  const pulse = 1 + Math.sin(f * 0.15) * 0.05;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1600} x2={1020} y2={1600} stroke="#3A3A3A" strokeWidth={3} />
        <g opacity={rays} transform={`translate(520 860) rotate(${f * 0.6})`}>
          <circle r={260 * pulse} fill="url(#goldHalo)" />
          {Array.from({length: 12}).map((_, i) => (
            <line key={i} x1={0} y1={-200} x2={0} y2={-260 - (i % 2) * 40} stroke={C.yellow} strokeWidth={6} strokeLinecap="round" transform={`rotate(${i * 30})`} filter="url(#glowYellow)" opacity={0.8} />
          ))}
        </g>
        <StickFigure
          x={520}
          ground={1600}
          scale={1.35}
          nod={1 - lookUp}
          pose={{...STAND, lSh: -14 - 18 * lookUp, rSh: 14 + 18 * lookUp}}
        />
      </Stage>
      <Logo cx={520} cy={860} width={360} scale={f < 10 ? 0.9 : 0.6 + 0.4 * on} opacity={f < 10 ? flicker : 1} glow={f < 10 ? 0.2 : 1.2 * pulse} />
      <AbsoluteFill style={{background: C.yellow, opacity: flash * 0.85}} />
      <Sfx at={0} name="whoosh" />
      <Sfx at={10} name="ding" volume={0.35} />
    </SceneLayout>
  );
};
