// 6. « Il a appris le *MRR* » — devant l'ordi, des icônes (ebook, play, template) tombent dans l'écran.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Stage} from '../components/Defs';
import {Icon, Laptop, LAPTOP, Sfx} from '../components/Objects';
import {STAND, StickFigure} from '../components/StickFigure';
import {SceneLayout, SceneProps} from './SceneLayout';

type Kind = 'ebook' | 'play' | 'template';
export const DROPS: Array<{kind: Kind; start: number; x: number}> = [
  {kind: 'ebook', start: 8, x: 580},
  {kind: 'play', start: 20, x: 820},
  {kind: 'template', start: 32, x: 690},
  {kind: 'play', start: 42, x: 560},
  {kind: 'ebook', start: 51, x: 850},
  {kind: 'template', start: 60, x: 720},
];
const FALL = 16;
const TARGET = {x: LAPTOP.cx, y: LAPTOP.screenTop + LAPTOP.h / 2};

/** Mini-icônes « rangées » dans l'écran (grille 3x2). */
export const ScreenGrid: React.FC<{frame: number; all?: boolean}> = ({frame, all}) => (
  <g>
    {DROPS.map((d, i) => {
      const landed = all ? 1 : interpolate(frame, [d.start + FALL, d.start + FALL + 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(2))});
      if (landed <= 0) return null;
      const gx = LAPTOP.cx - 120 + (i % 3) * 120;
      const gy = LAPTOP.screenTop + 85 + Math.floor(i / 3) * 110;
      return <Icon key={i} kind={d.kind} x={gx} y={gy} scale={0.55 * landed} />;
    })}
  </g>
);

export const LaptopRig: React.FC<{frame: number}> = ({frame}) => {
  const type = Math.sin(frame * 0.9) * 5;
  return <StickFigure x={350} ground={1540} pose={{...STAND, lean: 6, head: 10, rSh: 64 + type, rEl: 28, lSh: 52 - type, lEl: 36}} />;
};

export const Scene06Learn: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  return (
    <SceneLayout text={text}>
      <Stage>
        <line x1={60} y1={1540} x2={1020} y2={1540} stroke="#3A3A3A" strokeWidth={3} />
        <Laptop screenGlow={Math.min(1, f / 70)}>
          <ScreenGrid frame={f} />
        </Laptop>
        <LaptopRig frame={f} />
        {DROPS.map((d, i) => {
          const t = interpolate(f, [d.start, d.start + FALL], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
          if (f < d.start || f > d.start + FALL) return null;
          return (
            <Icon key={i} kind={d.kind} x={d.x + (TARGET.x - d.x) * t} y={540 + (TARGET.y - 540) * t} scale={1.1 - 0.75 * t} rot={(1 - t) * (i % 2 ? 14 : -14)} opacity={t > 0.8 ? (1 - t) * 5 : 1} />
          );
        })}
      </Stage>
      {DROPS.map((d, i) => (
        <Sfx key={i} at={d.start + 2} name="whoosh" volume={0.25} />
      ))}
    </SceneLayout>
  );
};
