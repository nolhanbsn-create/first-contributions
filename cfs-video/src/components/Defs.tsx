import React from 'react';
import {C} from '../theme';

/** Filtres de glow SVG partagés. À placer une fois dans chaque <svg> de scène. */
export const GlowDefs: React.FC = () => (
  <defs>
    <filter id="glowYellow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="7" result="b1" />
      <feGaussianBlur in="SourceGraphic" stdDeviation="20" result="b2" />
      <feMerge>
        <feMergeNode in="b2" />
        <feMergeNode in="b1" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <filter id="glowSoft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b1" />
      <feComponentTransfer in="b1" result="b1d">
        <feFuncA type="linear" slope="0.55" />
      </feComponentTransfer>
      <feMerge>
        <feMergeNode in="b1d" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <filter id="glowStrong" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="10" result="b1" />
      <feGaussianBlur in="SourceGraphic" stdDeviation="30" result="b2" />
      <feMerge>
        <feMergeNode in="b2" />
        <feMergeNode in="b2" />
        <feMergeNode in="b1" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <linearGradient id="goldGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stopColor="#FFE680" />
      <stop offset="0.45" stopColor={C.yellow} />
      <stop offset="1" stopColor={C.gold} />
    </linearGradient>
    <radialGradient id="windowLight" cx="0.5" cy="0.45" r="0.7">
      <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.30" />
      <stop offset="0.6" stopColor="#FFFFFF" stopOpacity="0.08" />
      <stop offset="1" stopColor="#FFFFFF" stopOpacity="0.02" />
    </radialGradient>
    <radialGradient id="goldHalo" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stopColor={C.yellow} stopOpacity="0.55" />
      <stop offset="1" stopColor={C.yellow} stopOpacity="0" />
    </radialGradient>
  </defs>
);

/** <svg> plein écran 1080x1920 avec les filtres. */
export const Stage: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute', inset: 0, ...style}}>
    <GlowDefs />
    {children}
  </svg>
);
