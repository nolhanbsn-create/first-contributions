# -*- coding: utf-8 -*-
"""
Kévin le Kiwi – Épisode 1 : Jour 1
==================================
TOUT ce qui se règle (prompts, durées, textes, modèles, prix, montage, son)
est dans ce fichier. Modifie-le librement puis relance generate.py.

⚠️  Les identifiants de modèles, noms de paramètres et PRIX fal.ai ci-dessous
    sont ceux connus au moment de l'écriture. Vérifie-les sur la page "API"
    de chaque modèle (https://fal.ai/models/...) avant la première génération :
    l'estimation de coût affichée par le script se base sur ces valeurs.
"""

TITLE = "Kévin le Kiwi – Épisode 1 : Jour 1"

# ---------------------------------------------------------------------------
# DOSSIERS (relatifs au dossier kevin-le-kiwi/)
# ---------------------------------------------------------------------------
DIRS = {
    "ref": "ref",               # 4 variantes de l'image de référence
    "keyframes": "keyframes",   # 1re image de chaque plan (dérivée de la référence)
    "clips": "clips",           # clips vidéo retenus : plan_XX.mp4
    "variants": "clips/variants",
    "archive": "clips/archive", # anciens clips (jamais supprimés)
    "voice": "voice",           # voix TTS (étape 3)
    "lipsync": "clips/lipsync", # clips re-synchronisés (étape 3, optionnel)
    "sfx": "sfx",               # effets sonores générés
    "sfx_custom": "sfx/custom", # dépose ici tes propres .wav pour remplacer les sons synthétisés
    "music": "music",           # music/music.mp3 (optionnel)
    "work": "work",             # fichiers intermédiaires du montage
    "out": "out",
    "check": "check",
    "logs": "logs",
}
STATE_FILE = "state.json"

# ---------------------------------------------------------------------------
# MODÈLES fal.ai  (prix en USD — À VÉRIFIER sur fal.ai)
# ---------------------------------------------------------------------------
# Étape 1 : image de référence (Nano Banana Pro ou Flux Pro Ultra)
IMAGE_MODEL = "nano_banana_pro"
IMAGE_MODELS = {
    "nano_banana_pro": {
        "endpoint": "fal-ai/nano-banana-pro",
        "price_per_image": 0.15,
        "args": {"aspect_ratio": "9:16", "resolution": "2K", "output_format": "png"},
        "max_images_per_call": 4,
    },
    "flux_pro_ultra": {
        "endpoint": "fal-ai/flux-pro/v1.1-ultra",
        "price_per_image": 0.06,
        "args": {"aspect_ratio": "9:16", "output_format": "png", "raw": False},
        "max_images_per_call": 1,
    },
}
REF_VARIANTS = 4

# Image de départ de chaque plan : on "re-cadre" Kévin à partir de la référence
# (gros plan des yeux, face cam, épaule...) avec un modèle d'édition qui garde
# le design identique. Sans ça, TOUS les plans commenceraient par le même plan
# large de la référence.  "edit" (recommandé) ou "reference" (utilise la
# référence brute comme 1re image de chaque plan, gratuit mais moins bon).
KEYFRAME_MODE = "edit"
KEYFRAME_MODEL = {
    "endpoint": "fal-ai/nano-banana-pro/edit",
    "price_per_image": 0.15,
    "image_list_param": "image_urls",
    "args": {"aspect_ratio": "9:16", "resolution": "2K", "output_format": "png", "num_images": 1},
}
KEYFRAME_REVIEW = True  # pause après les keyframes pour que tu les regardes avant la vidéo

# Étape 2 : image-to-video avec voix + lip sync
VIDEO_MODEL = "veo31"          # "veo31" (qualité max), "veo31_fast" (≈2,5x moins cher), "kling26"
VIDEO_MODELS = {
    "veo31": {
        "endpoint": "fal-ai/veo3.1/image-to-video",
        "image_param": "image_url",
        "durations": [4, 6, 8],                # durées autorisées (s)
        "duration_format": "{}s",              # valeur envoyée : "8s"
        "price_per_second_audio": 0.40,
        "price_per_second_no_audio": 0.20,
        "audio_param": "generate_audio",
        "args": {"aspect_ratio": "9:16", "resolution": "1080p"},
        "supports_negative_prompt": True,
        "supports_seed": True,
    },
    "veo31_fast": {
        "endpoint": "fal-ai/veo3.1/fast/image-to-video",
        "image_param": "image_url",
        "durations": [4, 6, 8],
        "duration_format": "{}s",
        "price_per_second_audio": 0.15,
        "price_per_second_no_audio": 0.10,
        "audio_param": "generate_audio",
        "args": {"aspect_ratio": "9:16", "resolution": "1080p"},
        "supports_negative_prompt": True,
        "supports_seed": True,
    },
    "kling26": {
        "endpoint": "fal-ai/kling-video/v2.6/pro/image-to-video",
        "image_param": "start_image_url",
        "durations": [5, 10],
        "duration_format": "{}",
        "price_per_second_audio": 0.14,
        "price_per_second_no_audio": 0.07,
        "audio_param": "generate_audio",
        "args": {},
        "supports_negative_prompt": True,
        "supports_seed": False,
    },
}
# Plans clés : 2 variantes générées, tu choisis.
KEY_PLAN_VARIANTS = 2
KEY_PLANS = [1, 9, 12, 13]

# Étape 3 : voix unique (text-to-speech) + re-synchronisation des lèvres
TTS_MODEL = {
    "endpoint": "fal-ai/elevenlabs/tts/multilingual-v2",
    "price_per_1000_chars": 0.10,
    # Voix masculine jeune. Tu peux mettre un "voice ID" ElevenLabs d'une voix
    # française native (bibliothèque ElevenLabs) à la place du nom.
    "args": {"voice": "Liam", "stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "speed": 1.0},
}
LIPSYNC_MODEL = {
    "endpoint": "fal-ai/sync-lipsync/v2",
    "price_per_second": 0.05,
    "args": {"sync_mode": "cut_off"},
}
# Écart toléré entre les voix des plans avant de proposer la voix unique.
VOICE_PITCH_TOLERANCE = 0.12      # 12 % d'écart de hauteur (F0 médiane)
VOICE_TIMBRE_TOLERANCE = 0.25     # 25 % d'écart de centroïde spectral

# ---------------------------------------------------------------------------
# PROMPTS
# ---------------------------------------------------------------------------
REF_PROMPT = (
    "A cute anthropomorphic kiwi fruit character named Kévin, 3D Pixar-style, brown fuzzy round "
    "body with a slice of bright green kiwi flesh as his face, big expressive eyes, small arms and "
    "legs, black hoodie, small gold chain, standing in a small dark bedroom lit by warm yellow LED "
    "strips, desk with a MacBook, ring light, bed, sticky note on the wall reading 'Discipline > "
    "Motivation', cinematic chiaroscuro lighting, shallow depth of field, vertical 9:16, ultra "
    "detailed, film still"
)

# Préfixe ajouté à CHAQUE prompt vidéo.
VIDEO_PREFIX = (
    "The kiwi character Kévin from the reference image, identical design, in his small dark bedroom "
    "lit by warm yellow LED strips, MacBook on the desk. Cinematic vertical 9:16 3D Pixar-style short "
    "film, shallow depth of field, film lighting. Kévin speaks with a young adult male French voice, "
    "warm and natural, 20-25 years old, accurate lip sync."
)
VIDEO_NEGATIVE_PROMPT = (
    "subtitles, captions, watermark, logo, background music, different character, human, "
    "extra limbs, deformed face, changing outfit, cartoon 2D, low quality, blurry, jitter, "
    "sudden camera movement, female voice, English speech"
)

# Préfixe des keyframes (édition de la référence).
KEYFRAME_PREFIX = (
    "Use the reference image. Keep Kévin EXACTLY identical: same 3D Pixar-style anthropomorphic kiwi, "
    "same brown fuzzy round body, same bright green kiwi-flesh face, same big expressive eyes, same "
    "black hoodie and small gold chain, same proportions. Same small dark bedroom (warm yellow LED "
    "strips, desk with MacBook, ring light, bed, sticky note 'Discipline > Motivation', window). "
    "Cinematic film still, vertical 9:16, shallow depth of field, chiaroscuro, no text overlay. "
    "New framing: "
)

# Pour bien faire prononcer les nombres, écris-les en toutes lettres dans "line".
# "line" = réplique prononcée (utilisée pour Veo ET pour la TTS de l'étape 3).
# "speech": "dialogue" (Kévin parle à l'écran) | "voiceover" (voix off) | None
# "grade": "warm" | "cold"  (étalonnage)
# "clip_audio": "voice" (normalisée comme une voix) | "ambience" (son du clip, discret) | "mute"
# "duration": durée gardée au montage (s). "gen_duration": durée demandée au modèle
#             (None = plus petite durée autorisée >= duration, sinon le max).
# "trim_start": où commencer dans le clip généré (s).
# "audio": False = pas d'audio généré (moins cher).
SHOTS = [
    # ---------------- ACTE 1 – LE DÉCLIC ----------------
    {
        "id": "01", "plan": 1, "act": "Le déclic", "duration": 4, "grade": "warm",
        "speech": "voiceover", "clip_audio": "voice",
        "line": "Il y a trente jours, j'avais rien.",
        "keyframe": "night, pitch dark room, extreme close-up on Kévin's big eyes lit only by the cold "
                    "bluish glow of a phone screen held below his face, everything else in darkness.",
        "prompt": "Night, pitch dark room. Extreme close-up on Kévin's eyes lit only by the cold glow of a "
                  "phone screen, tense silence, very slow push-in. His mouth does not move. Male voice-over "
                  "in French, low and serious, says: \"Il y a trente jours, j'avais rien.\"",
    },
    {
        "id": "02", "plan": 2, "act": "Le déclic", "duration": 6, "grade": "warm",
        "speech": "dialogue", "clip_audio": "voice",
        "line": "Bon. À partir d'aujourd'hui, je me lance dans le MRR.",
        "keyframe": "selfie-style face cam, phone held at arm's length, daytime, warm sunlight from the "
                    "window, Kévin looks straight into the lens, determined.",
        "prompt": "Selfie-style face cam, daytime, warm light from the window. Kévin talks to camera, "
                  "determined, slight nod, and says in French: \"Bon. À partir d'aujourd'hui, je me lance "
                  "dans le MRR.\"",
    },
    # ---------------- ACTE 2 – LA FORMATION ----------------
    {
        "id": "03", "plan": 3, "act": "La formation", "duration": 5, "grade": "warm",
        "speech": None, "clip_audio": "ambience",
        "keyframe": "over-the-shoulder shot from behind Kévin sitting at his desk, the MacBook screen shows "
                    "an online course dashboard with a grid of many video module thumbnails, screen glow on "
                    "his face.",
        "prompt": "Over-the-shoulder shot, slow dolly-in. Kévin scrolls on his MacBook through an online "
                  "course dashboard with many video modules in a grid, the screen light reflects in his "
                  "eyes, his face lights up as he clicks the first video. Soft trackpad and keyboard sounds, "
                  "no dialogue.",
    },
    {
        "id": "04", "plan": 4, "act": "La formation", "duration": 8, "grade": "warm",
        "speech": "dialogue", "clip_audio": "voice",
        "line": "Franchement la formation est trop bien. Y a plein de modules, tout est en vidéo, et la "
                "communauté est hyper active, on te répond direct.",
        "keyframe": "selfie-style face cam, Kévin excited, big smile, one small hand raised mid-gesture, "
                    "warm LED light, MacBook glowing behind him.",
        "prompt": "Selfie-style face cam, warm light. Kévin is excited, animated hand gestures, talks fast "
                  "and enthusiastically in French: \"Franchement la formation est trop bien. Y a plein de "
                  "modules, tout est en vidéo, et la communauté est hyper active, on te répond direct.\"",
    },
    {
        "id": "05", "plan": 5, "act": "La formation", "duration": 6, "grade": "warm",
        "speech": None, "clip_audio": "ambience",
        "keyframe": "close-up of Kévin's small hand writing notes with a pen in a notebook on the desk, "
                    "MacBook showing a video lesson softly out of focus, steaming coffee mug.",
        "prompt": "Fast rhythmic montage with quick cuts: close-up of a pen writing notes in a notebook, "
                  "Kévin watching a video lesson on the MacBook, steaming coffee mug, the window behind goes "
                  "from daylight to night. Pen scratching and ambient sounds, no dialogue.",
    },
    # ---------------- ACTE 3 – LE TRAVAIL ----------------
    {
        "id": "06", "plan": 6, "act": "Le travail", "duration": 6, "grade": "warm",
        "speech": "dialogue", "clip_audio": "voice",
        "line": "Salut tout le monde, aujourd'hui je... euh... Attends. Bon. Salut tout le monde !",
        "keyframe": "behind-the-scenes wide shot of the bedroom, Kévin standing in front of his phone "
                    "mounted in the ring light, ring light glowing, warm LED strips.",
        "prompt": "Behind-the-scenes wide shot: Kévin films himself with his phone mounted on the ring "
                  "light, stumbles on his words in French: \"Salut tout le monde, aujourd'hui je... euh...\", "
                  "stops, sighs, laughs at himself, then restarts with a big smile: \"Bon. Salut tout le "
                  "monde !\"",
    },
    {
        "id": "07", "plan": 7, "act": "Le travail", "duration": 5, "grade": "warm",
        "speech": None, "clip_audio": "ambience",
        "keyframe": "close-up on the MacBook screen showing a video editing timeline with clips and audio "
                    "waveforms, warm screen glow, Kévin's silhouette slightly visible at the edge.",
        "prompt": "Close-up on the MacBook screen showing a video timeline being edited, then cut to "
                  "Kévin's small finger pressing a big \"Publier\" button on his phone screen, hopeful "
                  "expression on his face. Keyboard clicks, no dialogue.",
    },
    # ---------------- ACTE 4 – LE DOUTE ----------------
    {
        "id": "08", "plan": 8, "act": "Le doute", "duration": 7, "grade": "cold",
        "speech": None, "clip_audio": "ambience", "fade_out": 1.0,
        "keyframe": "cold blue lighting, close-up on Kévin's phone screen showing a video stats page with "
                    "the text \"23 vues\" and \"0 vente\", his small hand holding it, dark room.",
        "prompt": "Cold blue lighting. Close-up on the phone screen: \"23 vues\", no sales. A message "
                  "notification pops up from \"Maman\": \"Tu fais quoi de tes journées ?\". Then wide shot: "
                  "Kévin slowly closes the MacBook, the room goes dark, he sits motionless in silence. "
                  "No dialogue, no music.",
    },
    {
        "id": "09", "plan": 9, "act": "Le doute", "duration": 8, "grade": "cold",
        "speech": "voiceover", "clip_audio": "voice",
        "line": "J'ai failli arrêter. Mais je m'étais promis de pas lâcher.",
        "keyframe": "cold blue dark room, Kévin sitting at his desk in near darkness, a thin ray of light "
                    "falls on the sticky note \"Discipline > Motivation\" on the wall, he looks down.",
        "prompt": "Cold blue dark room. Kévin slowly raises his eyes to the sticky note \"Discipline > "
                  "Motivation\" lit by a thin ray of light. He takes a deep breath, reopens the MacBook, "
                  "the warm screen light returns to his face. His mouth does not move. Male voice-over in "
                  "French, soft: \"J'ai failli arrêter. Mais je m'étais promis de pas lâcher.\"",
    },
    # ---------------- ACTE 5 – LE SUSPENSE ----------------
    {
        "id": "10", "plan": 10, "act": "Le suspense", "duration": 7, "grade": "warm",
        "speech": None, "clip_audio": "ambience",
        "keyframe": "2 AM, dark room, phone lying face up on the desk next to the MacBook, its screen "
                    "showing a direct message \"Salut, ton pack est encore dispo ?\", Kévin half asleep in "
                    "the background.",
        "prompt": "2 AM, dark room. The phone vibrates on the desk. A DM appears on screen: \"Salut, ton "
                  "pack est encore dispo ?\". Kévin sits up instantly, grabs the phone and types a careful "
                  "and detailed reply, focused, screen light on his face. No dialogue.",
    },
    {
        "id": "11", "plan": 11, "act": "Le suspense", "duration": 5, "grade": "warm",
        "speech": None, "clip_audio": "mute", "audio": False,
        "keyframe": "dark room, medium close-up of Kévin frozen, staring at his phone, the phone screen "
                    "shows \"Paiement en attente…\", only the screen lights his face.",
        "prompt": "Kévin stares at his phone, completely frozen, the screen shows \"Paiement en attente…\". "
                  "Very slow push-in on his face. Total stillness.",
    },
    {
        "id": "12", "plan": 12, "act": "Le suspense", "duration": 6, "grade": "warm",
        "speech": "dialogue", "clip_audio": "voice", "ding_at": 0.6,
        "keyframe": "extreme close-up of Kévin's big eyes filling with tears of joy, a phone notification "
                    "\"+29,99 €\" glowing, warm golden light starting to fill the room.",
        "prompt": "A payment notification \"+29,99 €\" appears with a ding. Extreme close-up of Kévin's eyes "
                  "filling with tears of joy, then he falls back on his bed laughing, phone held up to his "
                  "face, warm golden light fills the room, joyful energetic camera move.",
    },
    # ---------------- ÉPILOGUE ----------------
    # Le texte du plan 13 est trop long pour un seul clip de 8 s (max Veo) :
    # il est découpé en 2 prises (13a / 13b) montées à la suite.
    {
        "id": "13a", "plan": 13, "act": "Épilogue", "duration": 5, "grade": "warm",
        "speech": "dialogue", "clip_audio": "voice",
        "line": "C'est pas pour l'argent. C'est la preuve que c'est possible.",
        "keyframe": "selfie-style face cam, early morning soft golden light through the window, Kévin calm "
                    "and sincere, soft smile.",
        "prompt": "Selfie-style face cam, early morning soft golden light. Kévin is calm and sincere, soft "
                  "smile, and says in French: \"C'est pas pour l'argent. C'est la preuve que c'est possible.\"",
    },
    {
        "id": "13b", "plan": 13, "act": "Épilogue", "duration": 8, "grade": "warm",
        "speech": "dialogue", "clip_audio": "voice",
        "line": "Si toi aussi tu veux te lancer, la CFS est à vingt-neuf quatre-vingt-dix-neuf jusqu'à "
                "mardi vingt heures. Après, quarante-cinq euros. Lien en bio.",
        "keyframe": "selfie-style face cam, early morning soft golden light, Kévin leaning slightly closer "
                    "to the lens, warm and sincere, soft smile.",
        "prompt": "Selfie-style face cam, early morning soft golden light. Kévin leans slightly closer, "
                  "calm, sincere and friendly, and says in French: \"Si toi aussi tu veux te lancer, la CFS "
                  "est à vingt-neuf quatre-vingt-dix-neuf jusqu'à mardi vingt heures. Après, quarante-cinq "
                  "euros. Lien en bio.\"",
    },
]

# Plans à comparer pour la cohérence de voix (étape 3)
VOICE_CHECK_SHOTS = ["01", "02", "04", "09", "13a", "13b"]

# Texte attendu à l'écran du téléphone (pour la vérification, étape 7)
EXPECTED_SCREEN_TEXT = {
    "07": "bouton « Publier »",
    "08": "« 23 vues » puis message de « Maman » : « Tu fais quoi de tes journées ? »",
    "10": "DM : « Salut, ton pack est encore dispo ? »",
    "11": "« Paiement en attente… »",
    "12": "notification « +29,99 € »",
}

# ---------------------------------------------------------------------------
# MONTAGE
# ---------------------------------------------------------------------------
WIDTH, HEIGHT, FPS = 1080, 1920, 30
CRF = 18
INTERMEDIATE_CRF = 12          # segments intermédiaires (quasi sans perte)
X264_PRESET = "slow"
TARGET_DURATION = (80, 95)

# Ordre du film. "title" et "black" sont des éléments générés.
TIMELINE = ["01", "title", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11",
            "black", "12", "13a", "13b"]
TITLE_CARD = {
    "duration": 2.0,
    "fade_in": 0.8,
    "title": "KÉVIN LE KIWI",
    "subtitle": "Épisode 1 : Jour 1",
    "title_size": 96,
    "subtitle_size": 58,
    "title_color": "white",
    "subtitle_color": "0xD4AF37",   # or
}
BLACK_BEFORE_12 = 0.5

FONT_BOLD = "fonts/Inter-ExtraBold.otf"
FONT_ITALIC = "fonts/Inter-SemiBoldItalic.otf"

# Étalonnage (filtres ffmpeg). Commun : contraste + noirs profonds.
GRADE_WARM = ("eq=contrast=1.08:saturation=1.06:gamma=0.98,"
              "curves=master='0/0 0.07/0.025 0.5/0.48 1/1',"
              "colorbalance=rs=0.03:gs=0.01:bs=-0.05:rm=0.03:gm=0.005:bm=-0.04:rh=0.03:bh=-0.05")
GRADE_COLD = ("eq=contrast=1.08:saturation=0.92:gamma=0.98,"
              "curves=master='0/0 0.07/0.025 0.5/0.48 1/1',"
              "colorbalance=rs=-0.03:bs=0.05:rm=-0.02:bm=0.03:rh=-0.01:bh=0.02")
# Appliqués sur tout le film (après assemblage)
GRAIN = "noise=alls=5:allf=t+u"
VIGNETTE = "vignette=angle=PI/5:mode=forward"

# Textes à l'écran. start/end en secondes RELATIVES au début du plan
# (valeur négative = depuis la fin du plan ; end=None = jusqu'à la fin du plan).
TEXT_STYLE = {
    "font": FONT_BOLD,
    "size": 68,
    "color": "white",
    "y": 250,                 # en haut de l'écran, sous l'interface TikTok
    "margin_left": 120,
    "margin_right": 120,      # interface TikTok
    "margin_bottom": 150,
    "fade": 0.3,
    "shadow_color": "black@0.75",
    "shadow_blur": 10,
    "shadow_offset": 5,
}
TEXT_OVERLAYS = [
    {"text": "Jour 1", "shot": "02", "start": 0.2, "end": 2.6},
    {"text": "Jour 3", "shot": "05", "start": 0.0, "end": 2.8},
    {"text": "Jour 7", "shot": "05", "start": 3.0, "end": None},
    {"text": "Prise 14", "shot": "06", "start": 0.2, "end": 2.8},
    {"text": "Jour 14", "shot": "08", "start": 0.2, "end": 3.0},
    {"text": "Jour 27 – 2h du matin", "shot": "10", "start": 0.2, "end": 3.5},
    {"text": "Épisode 2 bientôt…", "shot": "13b", "start": -2.8, "end": None},
]

# ---------------------------------------------------------------------------
# SON
# ---------------------------------------------------------------------------
SAMPLE_RATE = 48000
VOICE_LUFS = -18               # chaque réplique ramenée à ce niveau avant mixage
AMBIENCE_GAIN_DB = -8          # son "ambience" des clips (bruitages Veo)
ROOM_TONE_DB = -44             # ambiance de chambre sur tout le film
FINAL_LUFS = -14
FINAL_TRUE_PEAK = -1.0

# Effets sonores : (plan, nom, début relatif au plan, durée, gain dB)
# nom ∈ keyboard | vibration | heartbeat | ding  (synthétisés, ou sfx/custom/<nom>.wav)
SFX_EVENTS = [
    {"shot": "03", "sfx": "keyboard", "start": 1.0, "duration": 3.0, "gain_db": -24},
    {"shot": "07", "sfx": "keyboard", "start": 0.0, "duration": 2.8, "gain_db": -22},
    {"shot": "10", "sfx": "vibration", "start": 0.3, "duration": 1.6, "gain_db": -16},
    {"shot": "10", "sfx": "keyboard", "start": 3.0, "duration": 3.8, "gain_db": -22},
    {"shot": "11", "sfx": "heartbeat", "start": 0.0, "duration": None, "gain_db": -10},
    {"shot": "12", "sfx": "ding", "start": "ding_at", "duration": 2.5, "gain_db": -10},
]

# Musique (si music/music.mp3 existe)
MUSIC_FILE = "music/music.mp3"
MUSIC_GAIN_DB = -18            # sous les voix
MUSIC_LOUD_GAIN_DB = -9        # relance forte au "ding"
MUSIC_RESTART_AT = 0.0         # position (s) dans le morceau où reprendre au "ding"
MUSIC_LOUD_UNTIL_SHOT = "13a"  # redescend à MUSIC_GAIN_DB au début de ce plan
