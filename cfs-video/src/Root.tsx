import React from 'react';
import {Composition} from 'remotion';
import './fonts';
import {FPS, H, W} from './theme';
import {TOTAL_FRAMES} from './timeline';
import {CfsVideo} from './Video';

export const RemotionRoot: React.FC = () => (
  <Composition id="CfsTiktok" component={CfsVideo} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} />
);
