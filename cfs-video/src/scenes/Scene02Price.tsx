// 2. « Une montre à *10 000 €* » — zoom sur la vitrine, étiquette de prix en pop.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeInOut, lerp, pop} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx, Sparkles, STORE, Storefront, Watch} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {WATCH_SPARKLES} from './Scene01Dream';
import {SceneLayout, SceneProps} from './SceneLayout';

export const Scene02Price: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const z = easeInOut(f, 0, 24);
  const s = lerp(1, 1.75, z) + f * 0.0015;
  const tx = lerp(STORE.watch.x, 520, z);
  const ty = lerp(STORE.watch.y, 1130, z);
  const tag = pop(f, 26, 14, 2.2);
  const swing = Math.sin((f - 26) * 0.22) * 6 * Math.exp(-(f - 26) * 0.05);
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(${tx} ${ty}) scale(${s}) translate(${-STORE.watch.x} ${-STORE.watch.y})`}>
          <Storefront />
          <Watch x={STORE.watch.x} y={STORE.watch.y} scale={0.85} />
          <Sparkles frame={f + 105} points={WATCH_SPARKLES} />
          <StickFigure x={290} ground={STORE.ground} pose={{...STAND, lean: 4, head: 14, rSh: 76, rEl: 12}} />
        </g>
        {tag > 0 && (
          <g transform={`translate(640 1370) rotate(${-8 + swing}) scale(${tag})`}>
            <line x1={-120} y1={-150} x2={-150} y2={-62} stroke="#E6E6E6" strokeWidth={3} />
            <g filter="url(#glowSoft)">
              <path d="M-190,-62 L150,-62 Q170,-62 170,-42 L170,42 Q170,62 150,62 L-190,62 L-230,0 Z" fill="#161616" stroke={C.yellow} strokeWidth={5} strokeLinejoin="round" />
              <circle cx={-188} cy={0} r={10} fill="none" stroke="#E6E6E6" strokeWidth={3} />
            </g>
            <text x={8} y={22} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={62} fill="#FFFFFF" filter="url(#glowSoft)">
              10 000 €
            </text>
          </g>
        )}
      </Stage>
      <Sfx at={26} name="whoosh" />
    </SceneLayout>
  );
};
