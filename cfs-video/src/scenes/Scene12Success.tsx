// 12. « Cette fois, il l'a *fait* » — il entre dans la boutique, ressort avec la montre et lève les bras.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, lerp, pop, progress} from '../anim';
import {Stage} from '../components/Defs';
import {Burst, Sfx, Sparkles, STORE, Storefront, Watch} from '../components/Objects';
import {JOY, mixPose, StickFigure, walkPose} from '../components/StickFigure';
import {WATCH_SPARKLES} from './Scene01Dream';
import {SceneLayout, SceneProps} from './SceneLayout';

const DOOR_X = STORE.door.x + STORE.door.w / 2;
const T = {arrive: 24, gone: 30, back: 42, out: 50, joy: 62};

export const Scene12Success: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  let x: number, pose, opacity = 1, lift = 0;
  if (f < T.arrive) {
    x = lerp(200, DOOR_X, progress(f, 0, T.arrive));
    pose = walkPose(f * 0.38, 1, 1);
  } else if (f < T.back) {
    x = DOOR_X;
    pose = walkPose(f * 0.38, 1, 1);
    opacity = 1 - progress(f, T.arrive, T.gone - T.arrive);
  } else if (f < T.joy) {
    x = lerp(DOOR_X, 280, easeOut(f, T.out, T.joy - T.out));
    pose = walkPose(f * 0.38, -1, f < T.out ? 0.3 : 1);
    opacity = progress(f, T.back, 6);
  } else {
    x = 280;
    const j = pop(f, T.joy, 8, 1.6);
    pose = mixPose(walkPose(0, -1, 0), JOY, j);
    const hop = f - T.joy - 4;
    lift = hop > 0 && hop < 36 ? Math.abs(Math.sin(hop * 0.26)) * 46 * (1 - hop / 36) : 0;
    pose.lSh += Math.sin(f * 0.5) * 8;
    pose.rSh -= Math.sin(f * 0.5) * 8;
  }
  const doorGlow = f >= T.arrive - 2 && f < T.back + 8 ? Math.sin(progress(f, T.arrive - 2, T.back + 8 - T.arrive + 2) * Math.PI) : 0;
  const watchInWindow = f < 36;
  const wristWatch = f >= T.back ? pop(f, T.back, 10, 2) : 0;
  return (
    <SceneLayout text={text}>
      <Stage>
        <Storefront doorGlow={doorGlow} />
        {watchInWindow && <Watch x={STORE.watch.x} y={STORE.watch.y} scale={0.85} />}
        {watchInWindow && <Sparkles frame={f} points={WATCH_SPARKLES} />}
        <StickFigure x={x} ground={STORE.ground} pose={pose} opacity={opacity} lift={lift} watch={wristWatch * 1.3} />
        <Burst frame={f - T.joy} x={280} y={1100} count={20} radius={360} dur={46} />
        {f > T.joy && <Sparkles frame={f} speed={0.3} points={[[150, 980, 16, 0], [420, 960, 13, 1.2], [110, 1200, 11, 2.3], [460, 1180, 15, 3.4], [280, 880, 12, 4.1]]} />}
      </Stage>
      <Sfx at={T.arrive} name="whoosh" volume={0.4} />
      <Sfx at={T.back} name="ding" volume={0.4} />
      <Sfx at={T.joy} name="whoosh" />
    </SceneLayout>
  );
};
