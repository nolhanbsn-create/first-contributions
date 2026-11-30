# Kévin le Kiwi – Épisode 1 : Jour 1

Pipeline automatisé : génération IA (fal.ai) → montage cinéma (ffmpeg) → MP4 vertical prêt pour TikTok.

## Installation

```bash
cd kevin-le-kiwi
pip install -r requirements.txt        # + ffmpeg installé sur la machine
cp .env.example .env                   # puis mets ta clé : FAL_KEY=...
python generate.py --estimate          # coût total estimé, sans rien lancer
```

`.env` est ignoré par git. La clé n'est lue que depuis ce fichier.

## Utilisation

| Commande | Ce que ça fait |
|---|---|
| `python generate.py` | Tout, dans l'ordre. Le script affiche le coût et attend ta confirmation avant chaque dépense. |
| `python generate.py --step ref` | Étape 1 : génère 4 images de référence dans `ref/`, puis te demande laquelle garder |
| `python generate.py --ref 2` | Garde `ref/ref_2.png` comme référence |
| `python generate.py --step clips` | Étape 2 : génère uniquement les plans manquants |
| `python generate.py --plan 8` | (Re)génère seulement le plan 8. Si le clip existe déjà, le script te demande avant de le remplacer, et l'ancien est archivé dans `clips/archive/` |
| `python generate.py --plan 13` / `--plan 13b` | Plan 13 complet (prises 13a + 13b) ou une seule prise |
| `python generate.py --plan 8 --new-keyframe` | Refait aussi la 1re image du plan |
| `python generate.py --choose 9=2` | Garde la variante 2 du plan 9 |
| `python generate.py --step voice` | Étape 3 : compare les voix et propose une voix unique (TTS) + lip sync |
| `python generate.py --step edit` | Étapes 4 à 6 : montage, étalonnage, textes, son, exports |
| `python generate.py --step check` | Étape 7 : images de contrôle dans `check/`, vérification de la durée |

Tout se règle dans **`config.py`** : prompts, répliques, durées, modèles, prix, textes à l'écran, étalonnage, effets sonores, musique.

## Comment ça marche

1. **Référence** : Nano Banana Pro (ou Flux Pro Ultra) génère 4 variantes, et tu en choisis une.
2. **Keyframes** : pour chaque plan, la référence est « recadrée » avec Nano Banana Pro Edit (gros plan des yeux, face cam, vue par-dessus l'épaule…). Le design de Kévin reste identique, mais chaque plan démarre sur le bon cadrage. Tu peux les relire avant de lancer la vidéo.
3. **Vidéo** : Veo 3.1 image-to-video avec audio natif (voix française et lip sync), en 9:16 et 1080p. Les plans clés 1, 9, 12 et 13 sont générés en 2 variantes. En cas d'échec, le script fait 1 nouvel essai, puis passe au plan suivant ; l'erreur est notée dans `logs/errors.log`.
   - Veo est limité à 8 s par clip. Le plan 13 (10 s de texte) est donc découpé en deux prises, **13a** et **13b**.
   - Les nombres des répliques sont écrits en toutes lettres pour être bien prononcés.
4. **Voix** : le script mesure la hauteur (F0) et le timbre de la voix sur les plans 1, 2, 4, 9 et 13. Si elle varie trop, il propose de refaire toutes les répliques avec une seule voix ElevenLabs. La nouvelle voix est calée sur le début et la durée de la parole d'origine ; en option, sync-lipsync v2 refait le mouvement des lèvres.
5. **Montage** : 1080x1920, 30 fps, H.264 CRF 18. Il comprend :
   - le carton titre et le noir de 0,5 s avant le plan 12 ;
   - un fondu au noir à la fin du plan 8 ;
   - un étalonnage chaud et doré, ou froid uniquement pour les plans 8 et 9 ;
   - du grain, un vignettage, et des textes avec ombre douce et fondu de 0,3 s, placés dans la zone sûre de TikTok.
6. **Son** :
   - la voix de chaque plan est ramenée à -18 LUFS ;
   - une ambiance de chambre est ajoutée, puis coupée au plan 11 pour garder un silence total avec le battement de cœur ;
   - les effets sonores (clavier, vibration, battement de cœur qui accélère, « ding ») sont synthétisés localement, donc gratuits. Pour en remplacer un, dépose `sfx/custom/ding.wav`, `keyboard.wav`, etc. ;
   - la musique `music/music.mp3` est optionnelle : -18 dB sous les voix, coupée au plan 11, relancée fort au « ding » ;
   - le son final est normalisé à -14 LUFS en 2 passes.
7. **Exports** : `out/kevin-le-kiwi-ep1.mp4` et `out/kevin-le-kiwi-ep1-clean.mp4` (la même version sans texte).

## Version 100 % gratuite (animation 2D)

Aucun appel payant : Kévin, sa chambre, le téléphone et le MacBook sont dessinés en code (skia). La voix française vient d'un modèle open source, Piper (`fr_FR-tom-medium`), qui tourne en local sans carte graphique.

```bash
pip install -r requirements.txt skia-python piper-tts
python free_film.py            # rend les 14 prises dans clips/, puis monte out/*.mp4 et check/
python free_film.py --plan 8   # refaire un seul plan (demande avant de remplacer)
```

- Les scènes sont dans `free/film.py`, une fonction par plan (`p01` … `p13b`). Le dessin est dans `free/draw.py`.
- Les répliques, les durées, les textes à l'écran, le montage et le son restent réglés dans `config.py`.
- Les clips ont le même nom que ceux de la version IA (`clips/plan_XX.mp4`). Tu peux donc remplacer un plan dessiné par un plan IA avec `python generate.py --plan N`, puis relancer `python generate.py --step edit`.
