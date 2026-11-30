// 10. « sa première *VENTE* » — téléphone, notification « +29,99 € » + ding + gros zoom pop.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {lerp, pop} from '../anim';
import {Stage} from '../components/Defs';
import {BigPhone, Burst, Notification, Sfx} from '../components/Objects';
import {FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

export const PHONE = {x: 310, y: 620, w: 460, h: 940};
export const NOTIF_W = PHONE.w - 60;

export const LockScreen: React.FC = () => (
  <g>
    <text x={PHONE.w / 2} y={150} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={24} fill="#9A9A9A">lundi</text>
    <text x={PHONE.w / 2} y={240} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={96} fill="#E6E6E6">7:42</text>
  </g>
);

const DING = 16;

export const Scene10FirstSale: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const enter = pop(f, 0, 10, 1.4);
  const slide = interpolate(f, [DING - 6, DING], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const zoom = pop(f, DING + 2, 16, 2.2);
  const s = lerp(0.94, 1, enter) * (1 + 0.16 * zoom);
  const ny = lerp(-140, 300, slide);
  const pivot = {x: PHONE.x + PHONE.w / 2, y: PHONE.y + 360};
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(${pivot.x} ${pivot.y}) scale(${s}) translate(${-pivot.x} ${-pivot.y})`}>
          <BigPhone {...PHONE}>
            <LockScreen />
            <clipPath id="screenClip10"><rect x={18} y={18} width={PHONE.w - 36} height={PHONE.h - 36} rx={50} /></clipPath>
            <g clipPath="url(#screenClip10)">
              <Notification x={30} y={ny} w={NOTIF_W} highlight={zoom} />
            </g>
          </BigPhone>
        </g>
        <Burst frame={f - DING} x={pivot.x} y={PHONE.y + 360} count={14} radius={340} />
      </Stage>
      <Sfx at={DING} name="ding" />
      <Sfx at={DING - 6} name="whoosh" volume={0.4} />
    </SceneLayout>
  );
};
