// 15. « Aujourd'hui : *29,99 €* » — prix jaune, barré en rouge, le nouveau prix tombe dessus, date + compte à rebours.
import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {easeOut, pop, progress, shake} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const STRIKE = 26, DROP = 38, LAND = 48, INFO = 54;
export const NEW_PRICE = '44,99 €';
const COUNTDOWN_START = 2 * 86400 + 4 * 3600 + 12 * 60 + 36; // 2 j 04:12:36
const pad = (n: number) => String(n).padStart(2, '0');

export const Scene15Price: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const priceIn = pop(f, 2, 12, 2);
  const strike = progress(f, STRIKE, 7);
  const moveUp = easeOut(f, DROP - 4, 12);
  const fall = interpolate(f, [DROP, LAND], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
  const squash = f >= LAND && f < LAND + 6 ? Math.sin(((f - LAND) / 6) * Math.PI) : 0;
  const sh = shake(f, LAND, 12, 20);
  const info = pop(f, INFO, 10);
  const cd = pop(f, INFO + 6, 10);
  const remaining = COUNTDOWN_START - Math.max(0, f - INFO - 6) * 3; // défile vite
  const d = Math.floor(remaining / 86400), h = Math.floor((remaining % 86400) / 3600), m = Math.floor((remaining % 3600) / 60), s = remaining % 60;
  const cdText = `${pad(d)}j ${pad(h)}:${pad(m)}:${pad(s)}`;
  const shine = 0.75 + 0.25 * Math.sin(f * 0.2);
  const py = 1010 - 170 * moveUp;
  const ps = 1 - 0.38 * moveUp;
  return (
    <SceneLayout text={text}>
      <Stage>
        <g transform={`translate(${sh.x} ${sh.y})`}>
          {/* ancien prix 29,99 € */}
          <g transform={`translate(520 ${py}) scale(${priceIn * ps})`} opacity={1 - 0.35 * moveUp}>
            <text x={0} y={60} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={170} fill={C.yellow} filter="url(#glowYellow)" opacity={shine + 0.25 * (1 - moveUp)}>
              29,99 €
            </text>
            {strike > 0 && (
              <line x1={-380} y1={30} x2={-380 + 760 * strike} y2={30 - 60 * strike} stroke={C.red} strokeWidth={18} strokeLinecap="round" style={{filter: `drop-shadow(0 0 10px ${C.red})`}} />
            )}
          </g>
          {/* nouveau prix qui tombe */}
          {f >= DROP && (
            <g transform={`translate(520 ${560 + (1110 - 560) * fall}) scale(${1 + 0.18 * squash} ${1 - 0.2 * squash})`} opacity={Math.min(1, fall * 4)}>
              <text x={0} y={0} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={160} fill="#FFFFFF" filter="url(#glowSoft)">
                {NEW_PRICE}
              </text>
            </g>
          )}
          {f >= LAND && f < LAND + 14 && (
            <g opacity={1 - progress(f, LAND, 14)} stroke="#FFFFFF" strokeWidth={5} strokeLinecap="round">
              {[-1, 1].map((dir) => [0, 1, 2].map((i) => {
                const t = progress(f, LAND, 14);
                const x = 520 + dir * (370 + t * 50 + i * 10);
                const y = 1110 - 20 - i * 40;
                return <line key={`${dir}${i}`} x1={x} y1={y} x2={x + dir * 50} y2={y - 20 + i * 20} />;
              }))}
            </g>
          )}
          {/* date + compte à rebours */}
          <g transform={`translate(520 1260) scale(${info})`} opacity={Math.min(1, info * 1.5)}>
            <text x={0} y={0} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={50} fill="#FFFFFF">
              Mardi 1er décembre · 20h
            </text>
          </g>
          <g transform={`translate(520 1390) scale(${cd})`} opacity={Math.min(1, cd * 1.5)}>
            <rect x={-320} y={-62} width={640} height={124} rx={62} fill="#161616" stroke={C.yellow} strokeWidth={4} filter="url(#glowSoft)" />
            <text x={-280} y={14} fontFamily={FONT_SANS} fontWeight={600} fontSize={26} fill="#9A9A9A">FIN DANS</text>
            {cdText.split('').map((ch, i) => (
              <text key={i} x={-110 + i * 32} y={20} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={54} fill={C.yellow}>
                {ch}
              </text>
            ))}
          </g>
        </g>
      </Stage>
      <Sfx at={2} name="whoosh" />
      <Sfx at={STRIKE} name="whoosh" volume={0.5} />
      <Sfx at={LAND} name="boom" />
    </SceneLayout>
  );
};
