// 9. « Et un matin… » — écran presque noir, texte seul, petite pause.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {progress} from '../anim';
import {SceneLayout, SceneProps} from './SceneLayout';

export const Scene09Morning: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const dawn = progress(f, 5, 40);
  return (
    <SceneLayout text={text} dim={0.75} textProps={{delay: 4, stagger: 0.16}}>
      {/* lueur d'aube très discrète en bas */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 18% at 50% 100%, rgba(212,168,44,0.35), transparent 70%)', opacity: dawn * 0.6}} />
    </SceneLayout>
  );
};
