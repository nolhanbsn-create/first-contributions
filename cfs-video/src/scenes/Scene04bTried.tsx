// 4b. « Il a tout *essayé* » — des cartes « Dropshipping / Trading / Freelance » apparaissent autour de lui.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const TRIES = [
  {label: 'Dropshipping', icon: 'cart', x: 230, y: 930},
  {label: 'Trading', icon: 'chart', x: 520, y: 790},
  {label: 'Freelance', icon: 'case', x: 810, y: 930},
] as const;
export const TRY_AT = [6, 22, 38];

const TryIcon: React.FC<{icon: string}> = ({icon}) => (
  <g stroke="#FFFFFF" strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round">
    {icon === 'cart' && (<><path d="M-34,-26 L-24,-26 L-14,12 L26,12 L34,-14 L-20,-14" /><circle cx={-8} cy={24} r={5} fill="#FFF" /><circle cx={20} cy={24} r={5} fill="#FFF" /></>)}
    {icon === 'chart' && (<><line x1={-24} y1={-26} x2={-24} y2={26} /><rect x={-31} y={-12} width={14} height={24} fill={C.yellow} stroke={C.yellow} /><line x1={2} y1={-30} x2={2} y2={22} /><rect x={-5} y={-22} width={14} height={30} fill="#FFF" /><line x1={28} y1={-20} x2={28} y2={28} /><rect x={21} y={-6} width={14} height={22} fill={C.yellow} stroke={C.yellow} /></>)}
    {icon === 'case' && (<><rect x={-34} y={-16} width={68} height={44} rx={6} /><path d="M-12,-16 L-12,-28 L12,-28 L12,-16" /><line x1={-34} y1={2} x2={34} y2={2} stroke={C.yellow} /></>)}
  </g>
);

export const TryCard: React.FC<{label: string; icon: string; scale?: number; crossed?: number; opacity?: number}> = ({label, icon, scale = 1, crossed = 0, opacity = 1}) => (
  <g transform={`scale(${scale})`} opacity={opacity}>
    <rect x={-115} y={-85} width={230} height={170} rx={22} fill="#1F1F1F" stroke="#D9D9D9" strokeWidth={3} filter="url(#glowSoft)" />
    <g transform="translate(0 -22)"><TryIcon icon={icon} /></g>
    <text x={0} y={52} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={24} fill="#E6E6E6">{label}</text>
    {crossed > 0 && (
      <g stroke="#9A9A9A" strokeWidth={12} strokeLinecap="round" opacity={0.95}>
        <line x1={-80} y1={-60} x2={-80 + 160 * Math.min(1, crossed * 2)} y2={-60 + 120 * Math.min(1, crossed * 2)} />
        {crossed > 0.5 && <line x1={80} y1={-60} x2={80 - 160 * (crossed - 0.5) * 2} y2={-60 + 120 * (crossed - 0.5) * 2} />}
      </g>
    )}
  </g>
);

export const Scene04bTried: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const look = f < TRY_AT[1] ? -18 : f < TRY_AT[2] ? 0 : 18;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1600} x2={1020} y2={1600} stroke="#3A3A3A" strokeWidth={3} />
        {TRIES.map((t, i) => {
          const p = pop(f, TRY_AT[i], 12, 2);
          return p > 0 ? (
            <g key={t.label} transform={`translate(${t.x} ${t.y + Math.sin(f * 0.12 + i) * 6})`}>
              <TryCard label={t.label} icon={t.icon} scale={p} />
            </g>
          ) : null;
        })}
        <StickFigure x={520} ground={1600} scale={1.25} pose={{...STAND, head: look, lean: look * 0.15}} />
      </Stage>
      {TRY_AT.map((a) => <Sfx key={a} at={a} name="whoosh" volume={0.35} />)}
    </SceneLayout>
  );
};
