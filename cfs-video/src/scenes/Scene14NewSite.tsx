// 14. « Nouveau *site*. Nouvelles fonctionnalités. » — les modules s'allument un par un en jaune.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {pop} from '../anim';
import {Stage} from '../components/Defs';
import {Sfx} from '../components/Objects';
import {WebsiteLogo, WebsiteSvg} from '../components/Website';
import {SceneLayout, SceneProps} from './SceneLayout';

const LIGHT_AT = [8, 18, 26, 34, 44];

export const Scene14NewSite: React.FC<SceneProps> = ({text}) => {
  const f = useCurrentFrame();
  const lit = LIGHT_AT.map((s) => pop(f, s, 8, 2));
  return (
    <SceneLayout text={text}>
      <Stage>
        <WebsiteSvg build={[1, 1, 1, 1, 1, 1, 1]} lit={lit} />
      </Stage>
      <WebsiteLogo build={1} />
      {LIGHT_AT.map((s) => (
        <Sfx key={s} at={s} name="tic" volume={0.6} />
      ))}
    </SceneLayout>
  );
};
