// 7. « Des produits qu'il a le *droit* de revendre » — tampon « DROITS DE REVENTE ✓ » + tremblement.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {shake} from '../anim';
import {Stage} from '../components/Defs';
import {Laptop, LAPTOP, Sfx} from '../components/Objects';
import {C, FONT_SANS} from '../theme';
import {LaptopRig, ScreenGrid} from './Scene06Learn';
import {SceneLayout, SceneProps} from './SceneLayout';

const HIT = 16;

export const Scene07Rights: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const cy = LAPTOP.screenTop + LAPTOP.h / 2;
  const sh = shake(f, HIT, 12, 22);
  const s = interpolate(f, [HIT - 7, HIT], [2.8, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  const op = interpolate(f, [HIT - 7, HIT - 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const squash = f >= HIT && f < HIT + 4 ? 1 - 0.06 * Math.sin(((f - HIT) / 4) * Math.PI) : 1;
  const dust = interpolate(f, [HIT, HIT + 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(${sh.x} ${sh.y})`}>
          <g transform={`translate(520 1080) scale(1.22) translate(${-LAPTOP.cx} ${-cy})`}>
            <line x1={0} y1={1540} x2={1080} y2={1540} stroke="#3A3A3A" strokeWidth={3} />
            <Laptop screenGlow={1}>
              <ScreenGrid frame={f} all />
            </Laptop>
            <LaptopRig frame={f + 90} />
          </g>
          {f >= HIT && dust < 1 && (
            <g opacity={1 - dust} stroke="#FFFFFF" strokeWidth={4} strokeLinecap="round">
              {Array.from({length: 10}).map((_, i) => {
                const a = (i / 10) * Math.PI * 2;
                const r1 = 270 + dust * 60, r2 = r1 + 40;
                return <line key={i} x1={520 + Math.cos(a) * r1} y1={1080 + Math.sin(a) * r1 * 0.45} x2={520 + Math.cos(a) * r2} y2={1080 + Math.sin(a) * r2 * 0.45} />;
              })}
            </g>
          )}
          {op > 0 && (
            <g transform={`translate(520 1080) rotate(-10) scale(${s * squash})`} opacity={op}>
              <g filter="url(#glowYellow)">
                <rect x={-300} y={-80} width={600} height={160} rx={18} fill="#0A0A0A" fillOpacity={0.85} stroke={C.yellow} strokeWidth={8} />
                <rect x={-284} y={-64} width={568} height={128} rx={10} fill="none" stroke={C.yellow} strokeWidth={3} />
              </g>
              <text x={-46} y={14} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={38} fill={C.yellow} letterSpacing={1}>
                DROITS DE REVENTE
              </text>
              <g transform="translate(226 0)" filter="url(#glowYellow)">
                <circle r={38} fill={C.yellow} />
                <path d="M-18,0 L-5,14 L19,-13" fill="none" stroke="#0A0A0A" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
              </g>
            </g>
          )}
        </g>
      </Stage>
      <Sfx at={HIT - 6} name="whoosh" volume={0.5} />
      <Sfx at={HIT} name="boom" />
    </SceneLayout>
  );
};
