// 6c. « Alors il a *réessayé* » — il retape, la barre se remplit, ✓, poing levé.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeInOut, pop} from '../anim';
import {Stage} from '../components/Defs';
import {Burst, Laptop, LAPTOP, Sfx} from '../components/Objects';
import {FIST, mixPose, STAND, StickFigure} from '../components/StickFigure';
import {C} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const DONE = 48;

export const Scene06cRetry: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const fill = easeInOut(f, 4, DONE - 4);
  const check = pop(f, DONE, 12, 2.4);
  const fist = pop(f, DONE + 2, 10, 1.8);
  const type = Math.sin(f * 1.6) * 7;
  const typing = {...STAND, lean: 8, head: 10, rSh: 64 + type, rEl: 28, lSh: 52 - type, lEl: 36};
  const pose = mixPose(typing, FIST, fist);
  const cy = LAPTOP.screenTop + LAPTOP.h / 2;
  const bx = LAPTOP.cx - 150;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1540} x2={1020} y2={1540} stroke="#3A3A3A" strokeWidth={3} />
        <Laptop screenGlow={check}>
          <rect x={bx} y={cy + 50} width={300} height={26} rx={13} fill="#1A1A1A" stroke="#6A6A6A" strokeWidth={2} />
          <rect x={bx} y={cy + 50} width={300 * fill} height={26} rx={13} fill={C.yellow} filter="url(#glowYellow)" />
          {check > 0 && (
            <g transform={`translate(${LAPTOP.cx} ${cy - 30}) scale(${check})`} filter="url(#glowYellow)">
              <circle r={52} fill={C.yellow} />
              <path d="M-24,0 L-7,18 L26,-18" fill="none" stroke="#0A0A0A" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
            </g>
          )}
        </Laptop>
        <StickFigure x={350} ground={1540} pose={pose} lift={fist > 0.5 ? Math.max(0, Math.sin((f - DONE - 4) * 0.3)) * 18 : 0} />
        <Burst frame={f - DONE} x={LAPTOP.cx} y={cy - 30} count={12} radius={220} dur={30} />
      </Stage>
      {[6, 12, 18, 24, 30, 36, 42].map((a) => <Sfx key={a} at={a} name="tic" volume={0.35} />)}
      <Sfx at={DONE} name="ding" volume={0.6} />
    </SceneLayout>
  );
};
