// 15b. « Et toi, pourquoi *attendre* ? » — sablier qui s'écoule, il pointe vers le spectateur.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {mixPose, POINT_VIEWER, STAND, StickFigure} from '../components/StickFigure';
import {C} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const Hourglass: React.FC<{t: number; frame: number}> = ({t, frame}) => {
  const top = 1 - t, bottom = t;
  return (
    <g>
      <g filter="url(#glowSoft)">
        <rect x={-130} y={-230} width={260} height={24} rx={8} fill="#2A2A2A" stroke="#E6E6E6" strokeWidth={3} />
        <rect x={-130} y={206} width={260} height={24} rx={8} fill="#2A2A2A" stroke="#E6E6E6" strokeWidth={3} />
        <path d="M-100,-206 C-100,-80 -14,-40 -14,0 C-14,40 -100,80 -100,206 L100,206 C100,80 14,40 14,0 C14,-40 100,-80 100,-206 Z" fill="#161616" stroke="#E6E6E6" strokeWidth={4} />
      </g>
      <clipPath id="hgTop"><path d="M-96,-200 C-96,-80 -12,-40 -12,0 L12,0 C12,-40 96,-80 96,-200 Z" /></clipPath>
      <clipPath id="hgBot"><path d="M-12,0 C-12,40 -96,80 -96,202 L96,202 C96,80 12,40 12,0 Z" /></clipPath>
      <g filter="url(#glowYellow)">
        <rect x={-110} y={-200 + 200 * (1 - top * 0.85)} width={220} height={210} fill={C.yellow} clipPath="url(#hgTop)" />
        <path d={`M-100,202 L100,202 L${20 + 80 * bottom},${202 - 150 * bottom} L0,${200 - 175 * bottom} L${-20 - 80 * bottom},${202 - 150 * bottom} Z`} fill={C.gold} clipPath="url(#hgBot)" />
        {t < 1 && <line x1={0} y1={0} x2={0} y2={200 - 170 * bottom} stroke={C.yellow} strokeWidth={5} strokeDasharray="10 8" strokeDashoffset={-frame * 3} />}
      </g>
    </g>
  );
};

export const Scene15bWait: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const hg = pop(f, 0, 12, 1.6);
  const point = pop(f, 14, 10, 2);
  const zoom = 1 + progress(f, 0, 90) * 0.06;
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(540 1200) scale(${zoom}) translate(-540 -1200)`}>
          <line x1={60} y1={1600} x2={1020} y2={1600} stroke="#3A3A3A" strokeWidth={3} />
          <g transform={`translate(720 1090) scale(${hg * 0.95}) rotate(${(1 - hg) * 40})`}>
            <Hourglass t={0.15 + progress(f, 0, 90) * 0.7} frame={f} />
          </g>
          <StickFigure x={300} ground={1600} scale={1.3} pose={mixPose(STAND, POINT_VIEWER, point)} />
          {point > 0.5 && <circle cx={300 + 112} cy={1158} r={14 * point} fill={C.yellow} opacity={0.0} />}
        </g>
      </Stage>
      {[0, 15, 30, 45, 60, 75].map((a) => <Sfx key={a} at={a} name="tic" volume={0.45} />)}
      <Sfx at={14} name="whoosh" volume={0.5} />
    </SceneLayout>
  );
};
