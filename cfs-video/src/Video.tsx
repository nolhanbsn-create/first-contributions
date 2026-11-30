import React from 'react';
import {AbsoluteFill, Audio, Sequence, Series, staticFile} from 'remotion';
import {C, FPS} from './theme';
import {SCENES, sceneFrames} from './timeline';
import voiceCfg from '../voice/lines.json';

export const VOICE_VOLUME = 1;
const VOICE_DELAY = Math.round(0.1 * FPS); // la voix démarre 0,1 s après la coupe
const voiceLines = (voiceCfg as {lines: Record<string, string>}).lines;

/** Enchaînement des scènes en coupes franches + voix off. */
export const CfsVideo: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <Series>
      {SCENES.map((s) => (
        <Series.Sequence key={s.id} durationInFrames={sceneFrames(s)} name={s.id}>
          <s.Component text={s.text} />
          {voiceLines[s.id] ? (
            <Sequence from={VOICE_DELAY} layout="none" name={`voix ${s.id}`}>
              <Audio src={staticFile(`voice/${s.id}.wav`)} volume={VOICE_VOLUME} />
            </Sequence>
          ) : null}
        </Series.Sequence>
      ))}
    </Series>
  </AbsoluteFill>
);
