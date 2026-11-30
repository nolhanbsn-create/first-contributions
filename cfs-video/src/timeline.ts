/**
 * ✏️ TIMELINE — modifie ici les textes et les durées de chaque scène.
 * Syntaxe du texte : *mot* = mot-clé en serif italique jaune. "\n" = retour à la ligne forcé.
 * Les animations internes de chaque scène sont exprimées en frames (30 fps) dans src/scenes/.
 */
import React from 'react';
import {FPS} from './theme';
import {SceneProps} from './scenes/SceneLayout';
import {Scene01Dream} from './scenes/Scene01Dream';
import {Scene02Price} from './scenes/Scene02Price';
import {Scene03Empty} from './scenes/Scene03Empty';
import {Scene04Leave} from './scenes/Scene04Leave';
import {Scene04bTried} from './scenes/Scene04bTried';
import {Scene04cFail} from './scenes/Scene04cFail';
import {Scene06bLost} from './scenes/Scene06bLost';
import {Scene06bbModules} from './scenes/Scene06bbModules';
import {Scene06dVideos} from './scenes/Scene06dVideos';
import {Scene06eDms} from './scenes/Scene06eDms';
import {Scene06cRetry} from './scenes/Scene06cRetry';
import {Scene15bWait} from './scenes/Scene15bWait';
import {Scene15cOpportunity} from './scenes/Scene15cOpportunity';
import {Scene05Discover} from './scenes/Scene05Discover';
import {Scene06Learn} from './scenes/Scene06Learn';
import {Scene07Rights} from './scenes/Scene07Rights';
import {Scene08Post} from './scenes/Scene08Post';
import {Scene09Morning} from './scenes/Scene09Morning';
import {Scene10FirstSale} from './scenes/Scene10FirstSale';
import {Scene11MoreSales} from './scenes/Scene11MoreSales';
import {Scene12Success} from './scenes/Scene12Success';
import {Scene13Change} from './scenes/Scene13Change';
import {Scene14NewSite} from './scenes/Scene14NewSite';
import {Scene15Price} from './scenes/Scene15Price';
import {Scene16Bio} from './scenes/Scene16Bio';

export type SceneDef = {id: string; seconds: number; text: string; Component: React.FC<SceneProps>};

export const SCENES: SceneDef[] = [
  // PARTIE 1 – LE MANQUE
  {id: '01-reve', seconds: 3.5, text: 'Il en *rêvait*', Component: Scene01Dream},
  {id: '02-prix', seconds: 3, text: 'Une montre à *10 000 €*', Component: Scene02Price},
  {id: '03-rien', seconds: 3, text: "Mais il n'avait *rien*", Component: Scene03Empty},
  {id: '04-reparti', seconds: 2, text: 'Alors il est *reparti*', Component: Scene04Leave},
  {id: '04b-essaye', seconds: 3.3, text: 'Il a tout *essayé*', Component: Scene04bTried},
  {id: '04c-echec', seconds: 2.5, text: 'Rien ne *marchait*', Component: Scene04cFail},
  // PARTIE 2 – LE DÉCLIC
  {id: '05-cfs', seconds: 3, text: 'Puis il a découvert la *CFS*', Component: Scene05Discover},
  {id: '06-mrr', seconds: 3, text: 'Il a appris le *MRR*', Component: Scene06Learn},
  {id: '07-droits', seconds: 3, text: "Des produits qu'il a le *droit* de revendre", Component: Scene07Rights},
  {id: '06b-perdu', seconds: 2.5, text: 'Au début, il ne *comprenait* rien', Component: Scene06bLost},
  {id: '06bb-modules', seconds: 3, text: 'Puis il a suivi *tous les modules*', Component: Scene06bbModules},
  {id: '06c-reessaye', seconds: 2.5, text: 'Alors il a *réessayé*', Component: Scene06cRetry},
  {id: '06d-videos', seconds: 3.5, text: 'Face cam ou *faceless*', Component: Scene06dVideos},
  {id: '06e-dm', seconds: 3, text: 'Il a envoyé des *DM*', Component: Scene06eDms},
  {id: '08-poste', seconds: 3, text: 'Il a posté. Chaque. *Jour.*', Component: Scene08Post},
  // PARTIE 3 – LE RÉSULTAT
  {id: '09-matin', seconds: 1.5, text: 'Et un matin…', Component: Scene09Morning},
  {id: '10-vente', seconds: 3, text: 'sa première *VENTE*', Component: Scene10FirstSale},
  {id: '11-autres', seconds: 3.5, text: 'Puis une autre. Et une *autre.*', Component: Scene11MoreSales},
  {id: '12-fait', seconds: 3.5, text: "Cette fois, il l'a *fait*", Component: Scene12Success},
  // PARTIE 4 – L'OFFRE
  {id: '13-change', seconds: 3, text: 'La CFS *change*', Component: Scene13Change},
  {id: '14-site', seconds: 2.5, text: 'Nouveau *site.* Nouvelles fonctionnalités.', Component: Scene14NewSite},
  {id: '15-prix', seconds: 3.5, text: "Aujourd'hui : *29,99 €*", Component: Scene15Price},
  {id: '15b-toi', seconds: 3, text: 'Et toi, pourquoi *attendre* ?', Component: Scene15bWait},
  {id: '15c-opportunite', seconds: 3, text: "L'opportunité est *juste devant toi*", Component: Scene15cOpportunity},
  {id: '16-bio', seconds: 4.5, text: 'Lien en *bio*', Component: Scene16Bio},
];

export const sceneFrames = (s: SceneDef) => Math.round(s.seconds * FPS);
export const TOTAL_FRAMES = SCENES.reduce((a, s) => a + sceneFrames(s), 0);
/** Frame de début de chaque scène (utile pour les images fixes). */
export const sceneStart = (id: string) => {
  let acc = 0;
  for (const s of SCENES) {
    if (s.id === id) return acc;
    acc += sceneFrames(s);
  }
  throw new Error(`Scène inconnue : ${id}`);
};
