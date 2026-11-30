import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Background} from '../components/Background';
import {KineticText} from '../components/KineticText';

export type SceneProps = {text: string};

/** Fond + visuels + texte cinétique (toujours au-dessus). */
export const SceneLayout: React.FC<{text: string; dim?: number; textProps?: Partial<React.ComponentProps<typeof KineticText>>; children?: React.ReactNode}> = ({text, dim, textProps, children}) => (
  <AbsoluteFill>
    <Background dim={dim} />
    {children}
    <KineticText text={text} {...textProps} />
  </AbsoluteFill>
);
