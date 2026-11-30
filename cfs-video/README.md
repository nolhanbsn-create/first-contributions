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
- Textes lus : `voice/lines.json` (écris nombres et sigles comme ils se prononcent, ex. « C F S », « 20 heures »).
- Moteur : [Piper](https://github.com/rhasspy/piper), hors-ligne. Installation (une fois) :
  ```bash
  python3 -m venv .venv && .venv/bin/pip install piper-tts
  cd voice && for v in siwis tom; do for e in onnx onnx.json; do
    curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/$v/medium/fr_FR-$v-medium.$e; done; done
  ```
- Voix utilisée : `fr_FR-siwis-medium` (féminine). Pour une voix masculine, mets `"voice": "fr_FR-tom-medium"` dans `voice/lines.json`, puis `npm run voice` et `npm run render`.
- Une phrase trop longue pour sa scène est accélérée automatiquement.
- Volumes : `VOICE_VOLUME` dans `src/Video.tsx`, `SFX_VOLUME` dans `src/components/Objects.tsx`.
