// 6b bis. « Puis il a suivi *tous les modules* » — les modules de la formation se cochent un par un, déclic.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {Burst, Laptop, LAPTOP, Sfx, Sparkles} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const MODULES = ['Module 1', 'Module 2', 'Module 3', 'Module 4', 'Module 5'];
const CHECK_AT = [8, 19, 30, 41, 52];
const CLICK = 62; // le déclic

export const Scene06bbModules: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const cy = LAPTOP.screenTop + LAPTOP.h / 2;
  const x0 = LAPTOP.cx - LAPTOP.w / 2 + 34;
  const nod = Math.max(0, Math.sin(f * 0.35)) * 10;
  const click = pop(f, CLICK, 12, 2.2);
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(520 1080) scale(1.22) translate(${-LAPTOP.cx} ${-cy})`}>
          <line x1={0} y1={1540} x2={1080} y2={1540} stroke="#3A3A3A" strokeWidth={3} />
          <Laptop screenGlow={click}>
            {MODULES.map((m, i) => {
              const done = pop(f, CHECK_AT[i], 8, 2.6);
              const y = LAPTOP.screenTop + 36 + i * 44;
              const current = f >= (CHECK_AT[i - 1] ?? 0) && f < CHECK_AT[i];
              return (
                <g key={m}>
                  <rect x={x0} y={y - 16} width={LAPTOP.w - 68} height={36} rx={8} fill={current ? '#2A2A2A' : '#181818'} stroke={done > 0.5 ? C.yellow : '#4A4A4A'} strokeWidth={2} />
                  <path d={`M${x0 + 16},${y - 7} L${x0 + 30},${y + 2} L${x0 + 16},${y + 11} Z`} fill={done > 0.5 ? C.yellow : '#9A9A9A'} />
                  <text x={x0 + 44} y={y + 9} fontFamily={FONT_SANS} fontWeight={600} fontSize={18} fill={done > 0.5 ? '#FFFFFF' : '#9A9A9A'}>{m}</text>
                  {current && <rect x={x0 + 150} y={y - 2} width={(LAPTOP.w - 260) * ((f - (CHECK_AT[i - 1] ?? 0)) / (CHECK_AT[i] - (CHECK_AT[i - 1] ?? 0)))} height={8} rx={4} fill={C.yellow} opacity={0.7} />}
                  {done > 0 && (
                    <g transform={`translate(${x0 + LAPTOP.w - 92} ${y + 2}) scale(${done})`}>
                      <circle r={13} fill={C.yellow} />
                      <path d="M-6,0 L-2,5 L7,-5" fill="none" stroke="#0A0A0A" strokeWidth={3.5} strokeLinecap="round" strokeLinejoin="round" />
                    </g>
                  )}
                </g>
              );
            })}
          </Laptop>
          <StickFigure x={350} ground={1540} pose={{...STAND, lean: 4, head: 6 + nod, rSh: 30, rEl: 30, lSh: -10, lEl: 40}} />
        </g>
        {/* déclic : étincelles autour de la tête */}
        {f >= CLICK && <Sparkles frame={f} speed={0.35} points={[[190, 860, 16, 0], [330, 820, 13, 1.4], [120, 960, 11, 2.6], [360, 930, 14, 3.8]]} opacity={click} />}
        <Burst frame={f - CLICK} x={250} y={900} count={12} radius={200} dur={28} />
      </Stage>
      {CHECK_AT.map((a) => <Sfx key={a} at={a} name="tic" volume={0.6} />)}
      <Sfx at={CLICK} name="ding" volume={0.55} />
    </SceneLayout>
  );
};
