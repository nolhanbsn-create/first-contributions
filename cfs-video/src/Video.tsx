import React from 'react';
import {AbsoluteFill, Series} from 'remotion';
import {C} from './theme';
import {SCENES, sceneFrames} from './timeline';

/** Enchaînement des scènes en coupes franches. */
export const CfsVideo: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <Series>
      {SCENES.map((s) => (
        <Series.Sequence key={s.id} durationInFrames={sceneFrames(s)} name={s.id}>
          <s.Component text={s.text} />
        </Series.Sequence>
      ))}
    </Series>
  </AbsoluteFill>
);
