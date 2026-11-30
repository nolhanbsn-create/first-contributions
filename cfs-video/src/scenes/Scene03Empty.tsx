// 3. « Mais il n'avait *rien* » — poches retournées + téléphone « Solde : 3,12 € » en rouge.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {BigPhone, Sfx} from '../components/Objects';
import {mixPose, POCKETS, STAND, StickFigure} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const Scene03Empty: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const shrug = pop(f, 4, 12, 1.5);
  const pockets = pop(f, 8, 12, 2.4);
  const phone = pop(f, 24, 14, 1.7);
  const pose = mixPose(STAND, POCKETS, shrug);
  pose.head += Math.sin(f * 0.25) * 6 * shrug;
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1560} x2={1020} y2={1560} stroke="#3A3A3A" strokeWidth={3} />
        <StickFigure x={330} ground={1560} scale={1.35} pose={pose} pockets={pockets} />
        {phone > 0 && (
          <g transform={`translate(745 1270) scale(${phone}) translate(-745 -1270)`}>
            <BigPhone x={600} y={980} w={290} h={580}>
              <text x={145} y={150} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={24} fill="#9A9A9A">Mon compte</text>
              <rect x={40} y={180} width={210} height={2} fill="#333" />
              <text x={145} y={250} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={40} fill="#FFFFFF">Solde :</text>
              <text x={145} y={330} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={66} fill={C.red} style={{filter: `drop-shadow(0 0 12px ${C.red}99)`}}>
                3,12 €
              </text>
              <polyline points="50,430 90,410 120,445 160,430 200,480 240,500" fill="none" stroke={C.red} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" opacity={0.85} />
            </BigPhone>
          </g>
        )}
      </Stage>
      <Sfx at={24} name="whoosh" volume={0.6} />
    </SceneLayout>
  );
};
