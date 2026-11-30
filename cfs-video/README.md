# Vidéo TikTok CFS (Remotion)

1080×1920 · 30 fps · H.264 · 47 s → `out/cfs-mrr-tiktok.mp4`

## Commandes
```bash
npm install
npm run logo      # rend transparent le fond doré de ./cfs-logo.png → public/cfs-logo-transparent.png
npm run sfx       # régénère les effets sonores (public/sfx/*.wav)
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
