#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kévin le Kiwi – Épisode 1 : pipeline complet.

Exemples :
  python generate.py                  # tout, étape par étape (demande confirmation avant chaque dépense)
  python generate.py --step ref       # étape 1 : 4 images de référence + choix
  python generate.py --ref 2          # garder ref/ref_2.png
  python generate.py --step clips     # étape 2 : plans manquants uniquement
  python generate.py --plan 8         # (re)générer seulement le plan 8
  python generate.py --plan 13        # plan 13 = prises 13a + 13b ; --plan 13b pour une seule
  python generate.py --plan 8 --new-keyframe   # refaire aussi sa 1re image
  python generate.py --choose 9=2     # garder la variante 2 du plan 9
  python generate.py --step voice     # étape 3 : comparer les voix / voix unique TTS
  python generate.py --step edit      # étapes 4-6 : montage, son, exports
  python generate.py --step check     # étape 7 : images de contrôle + durée
  python generate.py --estimate       # afficher le coût total sans rien lancer
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import config  # noqa: E402
from pipeline import check, edit, generation, utils, voice  # noqa: E402

STEPS = ["ref", "clips", "voice", "edit", "check"]


def estimate_all():
    im = config.IMAGE_MODELS[config.IMAGE_MODEL]
    km = config.KEYFRAME_MODEL
    lines = [("Images de référence", config.REF_VARIANTS, "%.3f $" % im["price_per_image"],
              config.REF_VARIANTS * im["price_per_image"])]
    if config.KEYFRAME_MODE == "edit":
        n = len(config.SHOTS)
        lines.append(("Keyframes (1 par prise)", n, "%.3f $" % km["price_per_image"], n * km["price_per_image"]))
    secs = 0
    for s in config.SHOTS:
        n = config.KEY_PLAN_VARIANTS if utils.is_key_shot(s) else 1
        unit = generation.video_price(s)
        secs += n * generation.gen_seconds(s)
        lines.append(("Plan %s (%ds%s)" % (s["id"], generation.gen_seconds(s), ", variantes" if n > 1 else ""),
                      n, "%.2f $" % unit, n * unit))
    tts = config.TTS_MODEL
    chars = sum(len(s.get("line", "")) for s in config.SHOTS)
    lines.append(("[optionnel] Voix TTS unique", 1, "%d car." % chars, chars / 1000 * tts["price_per_1000_chars"]))
    ls = sum(s["duration"] for s in config.SHOTS if s.get("speech") == "dialogue")
    lines.append(("[optionnel] Lip sync plans face cam", "%ds" % ls,
                  "%.3f $/s" % config.LIPSYNC_MODEL["price_per_second"], ls * config.LIPSYNC_MODEL["price_per_second"]))
    print("Modèle vidéo : %s — %d s de vidéo générées au total" % (config.VIDEO_MODELS[config.VIDEO_MODEL]["endpoint"], secs))
    utils.confirm_cost(lines, ask_user=False)
    tl = edit.timeline()
    print("Durée du film monté : %.1f s" % (tl[-1]["start"] + tl[-1]["dur"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", choices=STEPS + ["all"], help="étape à lancer (défaut : all)")
    ap.add_argument("--plan", help="numéro(s) de plan à (re)générer : 8, 13, 13b, 3,4")
    ap.add_argument("--new-keyframe", action="store_true", help="avec --plan : refaire aussi la 1re image")
    ap.add_argument("--ref", type=int, help="choisir l'image de référence N (1-4)")
    ap.add_argument("--choose", help="choisir une variante : 9=2 (ou 13a=1)")
    ap.add_argument("--estimate", action="store_true", help="afficher l'estimation de coût et quitter")
    ap.add_argument("--yes", "-y", action="store_true", help="accepter automatiquement l'estimation de coût")
    args = ap.parse_args()

    utils.check_tools()
    utils.ASSUME_YES = args.yes

    if args.estimate:
        estimate_all()
        return
    if args.ref:
        generation.choose_ref(args.ref)
        return
    if args.choose:
        sid, _, n = args.choose.partition("=")
        sid = utils.select_shots(sid)
        if len(sid) != 1:
            sys.exit("Précise la prise : --choose 13a=1")
        generation.choose_variant(sid[0], n or None)
        return
    if args.plan and args.step in (None, "clips"):
        generation.step_clips(utils.select_shots(args.plan), explicit=True, new_keyframes=args.new_keyframe)
        return

    step = args.step or "all"
    run = STEPS if step == "all" else [step]
    for st in run:
        print("\n" + "#" * 78 + "\n# ÉTAPE : %s\n" % st.upper() + "#" * 78)
        if st == "ref":
            if generation.chosen_ref() and step == "all":
                print("Référence déjà choisie : %s (refaire : --step ref)" % generation.chosen_ref())
            else:
                generation.step_ref()
            if not generation.chosen_ref():
                print("Arrêt : choisis une image de référence pour continuer.")
                return
        elif st == "clips":
            generation.step_clips(utils.select_shots(args.plan), explicit=False)
            if edit.missing_clips():
                print("Clips manquants : %s — complète-les avant le montage." % ", ".join(edit.missing_clips()))
                if step == "all":
                    return
        elif st == "voice":
            voice.step_voice()
        elif st == "edit":
            if edit.step_edit() is None and step == "all":
                return
        elif st == "check":
            check.step_check()


if __name__ == "__main__":
    main()
