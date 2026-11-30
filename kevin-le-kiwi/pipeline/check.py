# -*- coding: utf-8 -*-
"""Étape 7 : images de contrôle, planche contact, durée."""
import os

import config
from . import edit, utils, voice


def _frame(src, t, dest):
    utils.ffmpeg("-ss", "%.3f" % max(0.0, t), "-i", src, "-frames:v", "1", "-q:v", "2",
                 "-vf", "scale=540:-2", dest)


def contact_sheet(images, dest, cols=5):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("  (Pillow absent : pas de planche contact)")
        return
    thumbs = []
    for label, path in images:
        im = Image.open(os.path.join(utils.ROOT, path)).convert("RGB")
        im.thumbnail((270, 480))
        thumbs.append((label, im))
    tw, th = 270, 480 + 36
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 12, 12))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(os.path.join(utils.ROOT, config.FONT_BOLD), 22)
    except OSError:
        font = ImageFont.load_default()
    for i, (label, im) in enumerate(thumbs):
        x, y = (i % cols) * tw, (i // cols) * th
        sheet.paste(im, (x + (tw - im.width) // 2, y))
        draw.text((x + 8, y + 484), label, fill=(240, 200, 80), font=font)
    sheet.save(os.path.join(utils.ROOT, dest), quality=90)


def step_check():
    chk = utils.d("check")
    tl = edit.timeline()
    final = utils.p(config.DIRS["out"], edit.OUT_CLEAN)
    use_final = utils.exists(final)
    images = []
    print("\n— Images de contrôle (%s) —" % ("film monté" if use_final else "clips sources"))
    for it in tl:
        if it["kind"] != "shot":
            continue
        s = utils.shot(it["id"])
        if use_final:
            src, base = final, it["start"]
        else:
            src, base = voice.source(s)
            if not utils.exists(src):
                print("  · plan %s : clip absent" % s["id"])
                continue
        points = [0.5]
        if s["id"] in config.EXPECTED_SCREEN_TEXT:
            points = [0.2, 0.5, 0.8]           # le texte du téléphone peut n'apparaître qu'un instant
        for k, frac in enumerate(points):
            suffix = "" if frac == 0.5 else "_%d" % int(frac * 100)
            dest = utils.p(chk, "plan_%s%s.jpg" % (s["id"], suffix))
            _frame(src, base + it["dur"] * frac, dest)
            images.append(("plan %s%s" % (s["id"], " (%d%%)" % int(frac * 100) if suffix else ""), dest))
    if images:
        contact_sheet(images, utils.p(chk, "planche_contact.jpg"))
        print("  ✓ %d images + check/planche_contact.jpg" % len(images))

    # durée
    print("\n— Durée —")
    lo, hi = config.TARGET_DURATION
    planned = tl[-1]["start"] + tl[-1]["dur"]
    print("  Timeline prévue : %.1f s" % planned)
    for name in (edit.OUT_FINAL, edit.OUT_CLEAN):
        path = utils.p(config.DIRS["out"], name)
        if utils.exists(path):
            dur = utils.duration(path)
            ok = lo <= dur <= hi
            print("  %s %s : %.2f s (attendu %d–%d s)" % ("✓" if ok else "❌", name, dur, lo, hi))

    # fiche de relecture
    lines = ["# Vérification visuelle", "",
             "Pour chaque plan, vérifier : design de Kévin (corps brun duveteux, visage chair de kiwi verte,",
             "grands yeux, hoodie noir, chaîne dorée), décor (LED jaunes, MacBook, ring light, post-it), et texte",
             "affiché sur les écrans.", "", "| Plan | Image(s) | Texte attendu à l'écran | Problème ? |",
             "|---|---|---|---|"]
    for it in tl:
        if it["kind"] == "shot":
            sid = it["id"]
            imgs = ", ".join(os.path.basename(p) for _, p in images if "plan_%s" % sid in p)
            lines.append("| %s | %s | %s | |" % (sid, imgs, config.EXPECTED_SCREEN_TEXT.get(sid, "—")))
    with open(os.path.join(utils.ROOT, chk, "RELECTURE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\nOuvre ./check/ (planche_contact.jpg) — ou envoie-moi ce dossier pour que je les passe en revue.")
