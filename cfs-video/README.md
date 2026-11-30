# Vidéo TikTok CFS (Remotion)

1080×1920 · 30 fps · H.264 · 47 s → `out/cfs-mrr-tiktok.mp4`

## Commandes
```bash
npm install
npm run logo      # rend transparent le fond doré de ./cfs-logo.png → public/cfs-logo-transparent.png
npm run sfx       # régénère les effets sonores (public/sfx/*.wav)
npm run voice     # régénère la voix off (public/voice/*.wav) depuis voice/lines.json
npm run studio    # prévisualisation interactive
npm run stills    # images de contrôle scènes 3, 11, 12, 15 (out/stills/, + versions *-safezone)
npm run stills -- all   # une image par scène
npm run render    # rendu final → out/cfs-mrr-tiktok.mp4
```

## Modifier
- **Textes et durées** : `src/timeline.ts` (`*mot*` = mot-clé en serif italique jaune).
  Si tu changes une durée, mets aussi à jour la liste `durations` dans `scripts/render-stills.mjs`.
- **Une scène** : `src/scenes/SceneXX*.tsx` (un composant par scène, timings internes en frames).
- **Logo** : remplace `cfs-logo.png` puis `npm run logo`.
- Couleurs / zone de sécurité : `src/theme.ts`.

## Voix off
- Textes lus : `voice/lines.json`. Ils peuvent être plus longs que les textes affichés. Écris les nombres et sigles comme ils se prononcent (« C.F.S. », « vingt-neuf quatre-vingt-dix-neuf »).
- Voix : `fr-FR-VivienneMultilingualNeural` (voix neuronale Microsoft Edge, féminine). Autres voix FR : `fr-FR-DeniseNeural`, `fr-FR-EloiseNeural` (femmes), `fr-FR-RemyMultilingualNeural`, `fr-FR-HenriNeural` (hommes).
- Installation (une fois) : `python3 -m venv .venv && .venv/bin/pip install edge-tts` (accès internet à `speech.platform.bing.com` requis).
- `npm run voice` ajuste la vitesse de chaque phrase (+5 % à +45 %) pour remplir sa scène, et raccourcit les pauses internes : la narration est continue.
  Le script signale « ⚠ blanc » (ajoute du texte) ou « ⚠ TROP LONG » (raccourcis).
- Volumes : `VOICE_VOLUME` dans `src/Video.tsx`, `SFX_VOLUME` dans `src/components/Objects.tsx`.
- Service non officiel et sans garantie : s'il cesse de fonctionner, les fichiers déjà générés (`public/voice/*.wav`) restent utilisables.
