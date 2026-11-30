// 1. « Il en *rêvait* » — devant la vitrine, montre dorée qui scintille.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop, easeInOut} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx, Sparkles, STORE, Storefront, Watch} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {SceneLayout, SceneProps} from './SceneLayout';

export const WATCH_SPARKLES: Array<[number, number, number, number]> = [
  [STORE.watch.x - 70, STORE.watch.y - 90, 14, 0], [STORE.watch.x + 80, STORE.watch.y - 50, 11, 1.7],
  [STORE.watch.x + 60, STORE.watch.y + 80, 13, 3.1], [STORE.watch.x - 85, STORE.watch.y + 40, 9, 4.4],
  [STORE.watch.x + 5, STORE.watch.y - 125, 10, 2.4], [STORE.watch.x - 40, STORE.watch.y + 115, 8, 5.2],
];

export const Scene01Dream: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const store = pop(f, 0, 10, 1.4);
  const watch = pop(f, 6, 12);
  const reach = easeInOut(f, 40, 30);
  const breathe = Math.sin(f * 0.12) * 2;
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(680 1220) scale(${0.92 + 0.08 * store}) translate(-680 -1220)`} opacity={Math.min(1, store * 1.4)}>
          <Storefront />
          <Watch x={STORE.watch.x} y={STORE.watch.y} scale={0.85 * watch} />
          <Sparkles frame={f} points={WATCH_SPARKLES} opacity={watch} />
        </g>
        <StickFigure x={290} ground={STORE.ground} lift={breathe} pose={{...STAND, lean: 4, head: 14, rSh: 14 + 62 * reach, rEl: -6 + 18 * reach}} />
      </Stage>
      <Sfx at={2} name="whoosh" volume={0.7} />
    </SceneLayout>
  );
};
