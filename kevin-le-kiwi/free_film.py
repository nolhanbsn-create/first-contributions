#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Version 100 % GRATUITE : animation 2D dessinée en code + voix française open source (Piper).
Aucun appel payant.

  python free_film.py              # rend les prises manquantes, puis monte le film (out/)
  python free_film.py --plan 8     # (re)rend seulement le plan 8 (demande avant de remplacer)
  python free_film.py --no-edit    # rend les clips sans lancer le montage

Dépendances en plus de requirements.txt :  pip install skia-python piper-tts
"""
import argparse
import multiprocessing as mp
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

import config  # noqa: E402
from pipeline import check, edit, utils  # noqa: E402


def _render(sid):
    from free import film
    shot = utils.shot(sid)
    work = os.path.join(ROOT, utils.d("work"), "free")
    os.makedirs(work, exist_ok=True)
    tmp = os.path.join(ROOT, utils.clip_path(sid) + ".part.mp4")
    t0 = time.time()
    film.render_shot(shot, work, tmp)
    os.replace(tmp, os.path.join(ROOT, utils.clip_path(sid)))
    return sid, time.time() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", help="plan(s) à (re)rendre : 8, 13, 13b, 3,4")
    ap.add_argument("--no-edit", action="store_true", help="ne pas lancer le montage")
    ap.add_argument("--jobs", type=int, default=max(1, min(4, os.cpu_count() or 1)))
    args = ap.parse_args()
    utils.check_tools()
    utils.d("clips")

    todo = []
    for sid in utils.select_shots(args.plan):
        path = utils.clip_path(sid)
        if utils.exists(path):
            if not args.plan:
                print("  · plan %s : %s existe déjà → conservé" % (sid, path))
                continue
            if not utils.ask("%s existe déjà. Le remplacer ? (l'ancien sera archivé)" % path):
                continue
            utils.archive(path)
        todo.append(sid)

    if todo:
        from free import film
        film.ensure_voice()
        print("Rendu de %d prise(s) sur %d processus (gratuit, local)…" % (len(todo), args.jobs))
        with mp.Pool(args.jobs) as pool:
            for sid, dt in pool.imap_unordered(_render, todo):
                print("  ✓ plan %s rendu en %.0f s" % (sid, dt))

    if not args.no_edit and not edit.missing_clips():
        edit.step_edit()
        check.step_check()


if __name__ == "__main__":
    main()
