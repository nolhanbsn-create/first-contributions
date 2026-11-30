// 4. « Alors il est *reparti* » — tête baissée, il s'éloigne lentement de la vitrine.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerp, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Sparkles, STORE, Storefront, Watch} from '../components/Objects';
import {StickFigure, walkPose} from '../components/StickFigure';
import {WATCH_SPARKLES} from './Scene01Dream';
import {SceneLayout, SceneProps} from './SceneLayout';

export const Scene04Leave: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const x = lerp(340, 150, progress(f, 0, 60));
  return (
    <SceneLayout text={text}>
      <Stage>
        <g opacity={0.75}>
          <Storefront light={0.7} />
          <Watch x={STORE.watch.x} y={STORE.watch.y} scale={0.85} glow={0.6} />
          <Sparkles frame={f} points={WATCH_SPARKLES} opacity={0.5} speed={0.12} />
        </g>
        <StickFigure x={x} ground={STORE.ground} pose={walkPose(f * 0.2, -1, 0.7, 1)} />
      </Stage>
    </SceneLayout>
  );
};
