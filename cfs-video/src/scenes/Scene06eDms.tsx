// 6e. « Il a envoyé des *DM* » — conversation avec un client potentiel, comme appris dans les modules.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, pop} from '../anim';
import {Stage} from '../components/Defs';
import {BigPhone, Sfx} from '../components/Objects';
import {StickFigure, STAND} from '../components/StickFigure';
import {C, FONT_SANS} from '../theme';
import {SceneLayout, SceneProps} from './SceneLayout';

const PHONE = {x: 440, y: 640, w: 460, h: 900};
const BW = PHONE.w - 80;
export const MESSAGES: Array<{me: boolean; text: string[]; at: number}> = [
  {me: true, text: ['Salut ! Tu veux lancer ton', 'business en ligne ?'], at: 6},
  {me: false, text: ['Oui ! Mais je débute…'], at: 22},
  {me: true, text: ['Tout est expliqué étape', 'par étape, je t\'envoie ça !'], at: 38},
  {me: false, text: ['Top, merci ! Je prends'], at: 56},
];

export const Scene06eDms: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  let y = 150;
  const typing = Math.sin(f * 1.4) * 6;
  return (
    <SceneLayout text={text} textProps={{fontSize: 84}}>
      <Stage>
        <line x1={60} y1={1600} x2={1020} y2={1600} stroke="#3A3A3A" strokeWidth={3} />
        <StickFigure x={230} ground={1600} scale={1.15} pose={{...STAND, lean: 4, head: 22, rSh: 34, rEl: 96 + typing, lSh: -20, lEl: 12}} phone={1} />
        <BigPhone {...PHONE}>
          {/* en-tête de conversation */}
          <circle cx={70} cy={100} r={22} fill="#3A3A3A" stroke="#9A9A9A" strokeWidth={2} />
          <text x={104} y={95} fontFamily={FONT_SANS} fontWeight={900} fontSize={22} fill="#FFFFFF">Client potentiel</text>
          <text x={104} y={120} fontFamily={FONT_SANS} fontWeight={600} fontSize={17} fill="#8A8A8A">en ligne</text>
          <line x1={24} y1={140} x2={PHONE.w - 24} y2={140} stroke="#2A2A2A" strokeWidth={2} />
          {MESSAGES.map((m, i) => {
            const p = pop(f, m.at, 10, 1.8);
            const h = 26 + m.text.length * 30;
            const w = Math.min(BW, 30 + Math.max(...m.text.map((t) => t.length)) * 12.4);
            const top = y + 18;
            y = top + h;
            if (p <= 0) return null;
            const x = m.me ? PHONE.w - 40 - w : 40;
            return (
              <g key={i} transform={`translate(${x + (m.me ? w : 0)} ${top}) scale(${p}) translate(${-(m.me ? w : 0)} 0)`}>
                <rect width={w} height={h} rx={20} fill={m.me ? C.yellow : '#2E2E2E'} />
                {m.text.map((t, j) => (
                  <text key={j} x={16} y={36 + j * 30} fontFamily={FONT_SANS} fontWeight={600} fontSize={21} fill={m.me ? '#0A0A0A' : '#F0F0F0'}>{t}</text>
                ))}
              </g>
            );
          })}
          {/* indicateur « en train d'écrire » */}
          {f > 46 && f < 56 && (
            <g transform={`translate(70 ${y + 40})`}>
              {[0, 1, 2].map((i) => <circle key={i} cx={i * 18} cy={0} r={6} fill="#9A9A9A" opacity={0.4 + 0.6 * Math.max(0, Math.sin(f * 0.6 - i))} />)}
            </g>
          )}
        </BigPhone>
        {/* avions en papier qui partent */}
        {[8, 40].map((a, i) => {
          const t = easeOut(f, a, 22);
          if (t <= 0 || t >= 1) return null;
          return (
            <g key={i} transform={`translate(${PHONE.x + PHONE.w - 40 + t * 60} ${PHONE.y + 260 - t * 340}) rotate(-25)`} opacity={1 - t}>
              <path d="M-22,0 L26,-14 L6,16 L0,4 Z" fill="none" stroke={C.yellow} strokeWidth={4} strokeLinejoin="round" filter="url(#glowSoft)" />
            </g>
          );
        })}
      </Stage>
      {MESSAGES.map((m) => <Sfx key={m.at} at={m.at} name={m.me ? 'whoosh' : 'ding'} volume={m.me ? 0.35 : 0.35} />)}
    </SceneLayout>
  );
};
