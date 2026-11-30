import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C} from '../theme';

export const Background: React.FC<{dim?: number}> = ({dim = 0}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse 75% 55% at 50% 50%, ${C.bgCenter} 0%, ${C.bg} 100%)`,
    }}
  >
    {dim > 0 ? <AbsoluteFill style={{background: C.bg, opacity: dim}} /> : null}
  </AbsoluteFill>
);
