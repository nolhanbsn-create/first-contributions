// 4c. « Rien ne *marchait* » — les cartes sont barrées et tombent, il se prend la tête.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {DESPAIR, mixPose, STAND, StickFigure} from '../components/StickFigure';
import {SceneLayout, SceneProps} from './SceneLayout';
import {TRIES, TryCard} from './Scene04bTried';

const CROSS_AT = [2, 9, 16];
const FALL_AT = 34;

export const Scene04cFail: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const despair = pop(f, 18, 12, 1.4);
  const pose = mixPose(STAND, DESPAIR, despair);
  pose.lean = Math.sin(f * 0.5) * 3 * despair;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1600} x2={1020} y2={1600} stroke="#3A3A3A" strokeWidth={3} />
        {/* courbe qui chute */}
        <polyline points="140,1180 300,1150 420,1230 560,1210 700,1330 900,1420" fill="none" stroke="#6E6E6E" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - easeOut(f, 4, 30)} />
        {TRIES.map((t, i) => {
          const fall = progress(f, FALL_AT + i * 4, 18);
          return (
            <g key={t.label} transform={`translate(${t.x} ${t.y + fall * fall * 900}) rotate(${(i - 1) * 25 * fall + (i === 1 ? 12 : 0) * fall})`}>
              <TryCard label={t.label} icon={t.icon} crossed={progress(f, CROSS_AT[i], 6)} opacity={1 - fall * 0.6} />
            </g>
          );
        })}
        <StickFigure x={520} ground={1600} scale={1.25} pose={pose} nod={despair} />
      </Stage>
      {CROSS_AT.map((a) => <Sfx key={a} at={a} name="boom" volume={0.35} />)}
      <Sfx at={FALL_AT} name="whoosh" volume={0.5} />
    </SceneLayout>
  );
};
