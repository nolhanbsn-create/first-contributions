# -*- coding: utf-8 -*-
"""Outils communs : chemins, état, questions, ffmpeg."""
import datetime
import json
import os
import shutil
import subprocess
import sys

import config

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSUME_YES = False  # mis à True par --yes (ne concerne QUE la confirmation de coût)


def p(*parts):
    """Chemin relatif au dossier du projet (utilisé tel quel dans les filtres ffmpeg)."""
    return os.path.join(*parts).replace("\\", "/")


def d(key):
    path = config.DIRS[key]
    os.makedirs(os.path.join(ROOT, path), exist_ok=True)
    return path


def exists(path):
    return os.path.exists(os.path.join(ROOT, path))


# ---------------------------------------------------------------- état
def load_state():
    try:
        with open(os.path.join(ROOT, config.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_state(state):
    with open(os.path.join(ROOT, config.STATE_FILE), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- dialogue
def ask(question, default=False):
    """Question oui/non. Hors terminal interactif : renvoie la valeur par défaut."""
    suffix = " [O/n] " if default else " [o/N] "
    if not sys.stdin.isatty():
        print(question + suffix + "(pas de terminal interactif → %s)" % ("oui" if default else "non"))
        return default
    ans = input(question + suffix).strip().lower()
    if not ans:
        return default
    return ans in ("o", "oui", "y", "yes")


def ask_choice(question, choices):
    """Renvoie un élément de choices (str) ou None."""
    if not sys.stdin.isatty():
        print(question + " (pas de terminal interactif → choix reporté)")
        return None
    while True:
        ans = input("%s [%s] (vide = plus tard) : " % (question, "/".join(choices))).strip()
        if not ans:
            return None
        if ans in choices:
            return ans
        print("  Réponse invalide.")


def confirm_cost(lines, ask_user=True):
    """lines: liste de (description, nb_appels, prix_unitaire_desc, total). Retourne True si OK."""
    total = sum(l[3] for l in lines)
    print("\n" + "=" * 78)
    print("ESTIMATION DU COÛT (prix de config.py, à vérifier sur fal.ai)")
    print("-" * 78)
    for desc, n, unit, sub in lines:
        print("  %-44s %4s × %-14s = %7.2f $" % (desc[:44], n, unit, sub))
    print("-" * 78)
    print("  TOTAL ESTIMÉ%58.2f $" % total)
    print("=" * 78)
    if total == 0 or not ask_user:
        return True
    if ASSUME_YES:
        print("--yes : confirmation automatique.")
        return True
    return ask("Lancer ces appels payants ?", default=False)


# ---------------------------------------------------------------- fichiers
def archive(path):
    """Déplace un fichier existant dans l'archive (on ne supprime jamais un clip payé)."""
    if not exists(path):
        return None
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    base, ext = os.path.splitext(os.path.basename(path))
    dest = p(d("archive"), "%s_%s%s" % (base, stamp, ext))
    shutil.move(os.path.join(ROOT, path), os.path.join(ROOT, dest))
    return dest


def log_error(msg):
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    with open(os.path.join(ROOT, d("logs"), "errors.log"), "a", encoding="utf-8") as f:
        f.write("[%s] %s\n" % (stamp, msg))


# ---------------------------------------------------------------- ffmpeg
def run(cmd, quiet=True):
    """Lance une commande (liste). Lève une erreur lisible en cas d'échec."""
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError("Commande échouée :\n  %s\n%s" % (" ".join(cmd), res.stderr[-3000:]))
    if not quiet:
        print(res.stdout)
    return res


def ffmpeg(*args):
    return run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])


def duration(path):
    res = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", path])
    return float(res.stdout.strip())


def has_audio(path):
    res = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
               "stream=index", "-of", "csv=p=0", path])
    return bool(res.stdout.strip())


def check_tools():
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            sys.exit("❌ %s introuvable. Installe ffmpeg (https://ffmpeg.org/download.html)." % tool)


# ---------------------------------------------------------------- plans
def shots():
    return config.SHOTS


def shot(shot_id):
    for s in config.SHOTS:
        if s["id"] == shot_id:
            return s
    raise KeyError(shot_id)


def select_shots(plan_arg):
    """--plan 8 → ['08'] ; --plan 13 → ['13a','13b'] ; --plan 13b → ['13b']."""
    if plan_arg is None:
        return [s["id"] for s in config.SHOTS]
    wanted = []
    for token in str(plan_arg).split(","):
        token = token.strip().lower()
        if not token:
            continue
        matched = [s["id"] for s in config.SHOTS
                   if s["id"] == token or s["id"] == token.zfill(2)
                   or (token.isdigit() and s["plan"] == int(token))]
        if not matched:
            sys.exit("❌ Plan inconnu : %s" % token)
        wanted += [m for m in matched if m not in wanted]
    return wanted


def clip_path(shot_id):
    return p(config.DIRS["clips"], "plan_%s.mp4" % shot_id)


def is_key_shot(s):
    return s["plan"] in config.KEY_PLANS
