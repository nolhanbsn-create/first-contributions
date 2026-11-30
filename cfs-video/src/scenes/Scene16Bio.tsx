// 16. « Lien en *bio* » + « Avant mardi 20h » — il pointe vers le haut, logo CFS au centre, mention légale.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {KineticText} from '../components/KineticText';
import {Logo, Sfx, Sparkles} from '../components/Objects';
import {mixPose, POINT_UP, STAND, StickFigure} from '../components/StickFigure';
import {FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const SUBTITLE = 'Avant mardi 20h';
export const DISCLAIMER = 'Histoire illustrative. Résultats non garantis.';

export const Scene16Bio: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const logo = pop(f, 4, 14, 1.8);
  const point = pop(f, 8, 10, 1.6);
  const pulse = 1 + 0.18 * Math.sin(f * 0.18);
  const bob = Math.sin(f * 0.3) * 6 * point;
  const pose = mixPose(STAND, POINT_UP, point);
  pose.rSh += Math.sin(f * 0.3) * 3;
  return (
    <SceneLayout text={text}>
      <Stage>
        <circle cx={540} cy={930} r={300} fill="url(#goldHalo)" opacity={0.5 * logo * pulse} />
        <Sparkles frame={f} points={[[300, 800, 14, 0], [780, 760, 12, 1.6], [820, 1060, 15, 3.0], [270, 1080, 10, 4.2], [540, 690, 11, 5.1]]} opacity={logo} />
        <line x1={60} y1={1620} x2={1020} y2={1620} stroke="#3A3A3A" strokeWidth={3} />
        <StickFigure x={540} ground={1620} scale={1.15} pose={pose} lift={bob > 0 ? bob : 0} />
        <text x={510} y={1745} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={25} fill="#7A7A7A" opacity={progress(f, 10, 10)}>
          {DISCLAIMER}
        </text>
      </Stage>
      <Logo cx={540} cy={930} width={440} scale={logo} glow={1.3 * pulse} />
      <KineticText text={SUBTITLE} top={410} fontSize={60} delay={14} color="#E6E6E6" />
      <Sfx at={4} name="whoosh" />
      <Sfx at={14} name="tic" volume={0.6} />
    </SceneLayout>
  );
};
