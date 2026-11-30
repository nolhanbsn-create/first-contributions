// 11. « Puis une autre. Et une *autre.* » — notifications qui s'empilent, compteur Total jusqu'à 10 017,66 €.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {euros, pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {BigPhone, Burst, Notification, Sfx} from '../components/Objects';
import {C, FONT_SANS} from '../theme';
import {LockScreen, NOTIF_W, PHONE} from './Scene10FirstSale';
import {SceneLayout, SceneProps} from './SceneLayout';

const PRICE = 29.99;
const FINAL_TOTAL = 10017.66; // valeur finale affichée
const MAX_SALES = 334;
const RAMP_END = 84; // frame où le compteur atteint le total final
const K = 5.2; // accélération (plus grand = démarrage plus lent, fin plus rapide)

/** Nombre de ventes (continu) à la frame f. Commence à 1 (la 1re vente de la scène 10). */
const salesAt = (f: number) => {
  const x = Math.min(1, Math.max(0, f / RAMP_END));
  return 1 + (MAX_SALES - 1) * ((Math.exp(K * x) - 1) / (Math.exp(K) - 1));
};

export const Scene11MoreSales: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const n = salesAt(f);
  const count = Math.floor(n);
  const done = f >= RAMP_END;
  const total = done ? FINAL_TOTAL : count * PRICE;
  const finalPop = pop(f, RAMP_END, 14, 2.5);
  const subtitle = progress(f, 30, 10);

  // dings : à chaque nouvelle vente, au plus un toutes les 3 frames
  const dings: number[] = [];
  let last = -10;
  for (let k = 1; k <= RAMP_END; k++) {
    if (Math.floor(salesAt(k)) !== Math.floor(salesAt(k - 1)) && k - last >= 3) {
      dings.push(k);
      last = k;
    }
  }
  const SPACING = 124;
  const visible: number[] = [];
  for (let k = count; k >= Math.max(1, count - 5); k--) visible.push(k);

  return (
    <SceneLayout text={text}>
      <Stage>
        <BigPhone {...PHONE}>
          <LockScreen />
          <clipPath id="screenClip11"><rect x={18} y={290} width={PHONE.w - 36} height={520} /></clipPath>
          <g clipPath="url(#screenClip11)">
            {visible.map((k) => {
              const pos = n - k; // 0 = la plus récente (en haut)
              const enter = Math.min(1, pos * 1.4 + 0.25);
              return <Notification key={k} x={30} y={300 + (pos - 0.0) * SPACING - (1 - enter) * 40} w={NOTIF_W} opacity={Math.min(1, enter) * (pos > 3.6 ? Math.max(0, 1 - (pos - 3.6)) : 1)} highlight={pos < 1 ? 1 - pos : 0} />;
            })}
          </g>
        </BigPhone>
        {/* compteur Total */}
        <g transform={`translate(540 1250) scale(${1 + 0.12 * finalPop - 0.12 * progress(f, RAMP_END + 8, 8) * finalPop})`}>
          <rect x={-310} y={-105} width={620} height={210} rx={34} fill="#141414" fillOpacity={0.96} stroke={done ? C.yellow : '#BDBDBD'} strokeWidth={4} filter="url(#glowSoft)" />
          <text x={0} y={-42} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={30} fill="#9A9A9A" letterSpacing={6}>TOTAL</text>
          <text x={0} y={52} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={900} fontSize={82} fill={done ? C.yellow : '#FFFFFF'} filter={done ? 'url(#glowYellow)' : 'url(#glowSoft)'}>
            {euros(total)}
          </text>
        </g>
        <Burst frame={f - RAMP_END} x={540} y={1250} count={18} radius={380} />
        <text x={510} y={1712} textAnchor="middle" fontFamily={FONT_SANS} fontWeight={600} fontSize={34} fill="#A0A0A0" opacity={subtitle}>
          Quelques mois plus tard
        </text>
      </Stage>
      {dings.map((k, i) => (
        <Sfx key={k} at={k} name="ding" volume={Math.max(0.35, 0.9 - i * 0.025)} />
      ))}
      <Sfx at={RAMP_END} name="whoosh" />
    </SceneLayout>
  );
};
