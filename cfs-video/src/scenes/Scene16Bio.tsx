// 16. « Lien en *bio* » + « Avant mardi 20h » — il pointe vers le haut, logo CFS au centre.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {KineticText} from '../components/KineticText';
import {Logo, Sfx, Sparkles} from '../components/Objects';
import {mixPose, POINT_UP, STAND, StickFigure} from '../components/StickFigure';
import {SceneLayout, SceneProps} from './SceneLayout';

export const INSTA = 'sur Insta *@nlhn.cfs*';
export const SUBTITLE = 'Avant mardi 20h';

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
      </Stage>
      <Logo cx={540} cy={900} width={360} scale={logo} glow={1.3 * pulse} />
      <KineticText text={INSTA} top={395} fontSize={60} delay={10} color="#E6E6E6" />
      <KineticText text={SUBTITLE} top={495} fontSize={46} delay={24} color="#BDBDBD" />
      <Sfx at={4} name="whoosh" />
      <Sfx at={14} name="tic" volume={0.6} />
    </SceneLayout>
  );
};
