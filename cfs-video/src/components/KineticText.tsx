import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {C, FONT_SANS, FONT_SERIF, FPS, SAFE} from '../theme';

/**
 * Texte cinétique. Syntaxe : "Il en *rêvait*"  → *…* = mot-clé en serif italique.
 * Un segment *…* reste un seul bloc (ex. "*10 000 €*"). "\n" force un retour à la ligne.
 */
type Token = {text: string; key: boolean} | 'br';

const parse = (s: string): Token[] => {
  const out: Token[] = [];
  s.split('\n').forEach((line, li) => {
    if (li > 0) out.push('br');
    line.split(/(\*[^*]+\*)/).forEach((seg) => {
      if (!seg) return;
      if (seg.startsWith('*') && seg.endsWith('*')) out.push({text: seg.slice(1, -1), key: true});
      else seg.split(/\s+/).filter(Boolean).forEach((w) => out.push({text: w, key: false}));
    });
  });
  return out;
};

const autoSize = (s: string) => {
  const n = s.replace(/\*/g, '').length;
  if (n <= 14) return 112;
  if (n <= 20) return 98;
  if (n <= 28) return 86;
  return 70;
};

export const KineticText: React.FC<{
  text: string;
  delay?: number; // frames avant le 1er mot
  top?: number;
  fontSize?: number;
  keyColor?: string;
  color?: string;
  stagger?: number; // secondes entre les mots
}> = ({text, delay = 2, top = 250, fontSize, keyColor = C.yellow, color = C.white, stagger = 0.12}) => {
  const frame = useCurrentFrame();
  const size = fontSize ?? autoSize(text);
  const tokens = parse(text);
  let idx = 0;
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: SAFE.left,
        width: SAFE.right - SAFE.left,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        alignItems: 'baseline',
        columnGap: size * 0.26,
        rowGap: size * 0.02,
        lineHeight: 1.08,
      }}
    >
      {tokens.map((t, i) => {
        if (t === 'br') return <div key={i} style={{flexBasis: '100%', height: 0}} />;
        const start = delay + idx * stagger * FPS;
        idx++;
        const p = interpolate(frame, [start, start + 8], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: Easing.out(Easing.cubic),
        });
        const c = t.key ? keyColor : color;
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              whiteSpace: 'nowrap',
              opacity: p,
              transform: `translateY(${(1 - p) * 34}px)`,
              fontFamily: t.key ? FONT_SERIF : FONT_SANS,
              fontWeight: t.key ? 700 : 900,
              fontStyle: t.key ? 'italic' : 'normal',
              fontSize: t.key ? size * 1.14 : size,
              letterSpacing: t.key ? 0 : -size * 0.02,
              color: c,
              textShadow: t.key
                ? `0 0 18px ${c}88, 0 0 40px ${c}44`
                : '0 0 16px rgba(255,255,255,0.35), 0 0 34px rgba(255,255,255,0.12)',
            }}
          >
            {t.text}
          </span>
        );
      })}
    </div>
  );
};
