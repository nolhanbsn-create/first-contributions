// 15c. « L'opportunité est *juste devant toi* » + « Pour moins de 30 € » — une porte lumineuse s'ouvre.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, lerp, pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {KineticText} from '../components/KineticText';
import {Logo, Sfx, Sparkles} from '../components/Objects';
import {StickFigure, walkPose} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const OPPORTUNITY_SUB = 'Pour moins de *30 €*';
const DOOR = {x: 420, y: 960, w: 280, h: 640};

export const Scene15cOpportunity: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const open = easeOut(f, 6, 18);
  const light = progress(f, 6, 14);
  const tag = pop(f, 30, 12, 2);
  const walk = progress(f, 40, 50);
  const {x, y, w, h} = DOOR;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1600} x2={1020} y2={1600} stroke="#3A3A3A" strokeWidth={3} />
        {/* rayons de lumière */}
        <g opacity={light} filter="url(#glowYellow)">
          <path d={`M${x},${y + h} L${x - 220},1760 L${x + w + 220},1760 L${x + w},${y + h} Z`} fill={C.yellow} opacity={0.12} />
          <circle cx={x + w / 2} cy={y + h / 2} r={300} fill="url(#goldHalo)" />
        </g>
        <rect x={x} y={y} width={w} height={h} fill={C.yellow} opacity={0.15 + 0.75 * light} filter="url(#glowStrong)" />
        <rect x={x} y={y} width={w} height={h} fill="#FFF3B0" opacity={0.6 * light} />
        {/* battant qui s'ouvre */}
        <g transform={`translate(${x} 0) scale(${1 - 0.85 * open} 1) translate(${-x} 0)`}>
          <rect x={x} y={y} width={w} height={h} fill="#1F1F1F" stroke="#D9D9D9" strokeWidth={4} />
          <circle cx={x + w - 32} cy={y + h / 2} r={9} fill="#D9D9D9" />
        </g>
        <rect x={x - 14} y={y - 14} width={w + 28} height={h + 14} fill="none" stroke="#E6E6E6" strokeWidth={6} filter="url(#glowSoft)" />
        <Sparkles frame={f} points={[[x - 60, y + 120, 14, 0], [x + w + 70, y + 200, 12, 1.5], [x + w + 40, y + 460, 15, 3], [x - 40, y + 420, 10, 4.2]]} opacity={light} />
        {/* étiquette prix */}
        {tag > 0 && (
          <g transform={`translate(840 1230) rotate(8) scale(${tag})`}>
            <rect x={-105} y={-46} width={210} height={92} rx={46} fill="#161616" stroke={C.yellow} strokeWidth={4} filter="url(#glowSoft)" />
            <text x={0} y={16} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={44} fill={C.yellow}>29,99 €</text>
          </g>
        )}
        <StickFigure x={lerp(170, 300, walk)} ground={1600} scale={1.15} pose={walkPose(f * 0.3, 1, walk > 0 && walk < 1 ? 1 : 0)} />
      </Stage>
      <Logo cx={x + w / 2} cy={850} width={130} scale={pop(f, 10, 12)} glow={1.2} />
      <KineticText text={OPPORTUNITY_SUB} top={480} fontSize={62} delay={16} color="#E6E6E6" />
      <Sfx at={6} name="whoosh" />
      <Sfx at={30} name="ding" volume={0.4} />
    </SceneLayout>
  );
};
