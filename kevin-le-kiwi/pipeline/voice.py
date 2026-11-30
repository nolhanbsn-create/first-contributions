# -*- coding: utf-8 -*-
"""Étape 3 : comparaison des voix, voix unique en TTS, re-synchronisation des lèvres."""
import os

import numpy as np

import config
from . import audio, fal_api, utils


def source(s):
    """(vidéo, début) à utiliser pour un plan : clip re-synchronisé si dispo, sinon clip retenu."""
    state = utils.load_state()
    ls = utils.p(config.DIRS["lipsync"], "plan_%s.mp4" % s["id"])
    if state.get("lipsync", {}).get(s["id"]) and utils.exists(ls):
        return ls, 0.0
    return utils.clip_path(s["id"]), float(s.get("trim_start", 0.0))


def tts_voice_path(shot_id):
    return utils.p(config.DIRS["voice"], "plan_%s.wav" % shot_id)


def uses_tts(shot_id):
    return bool(utils.load_state().get("tts", {}).get(shot_id)) and utils.exists(tts_voice_path(shot_id))


def _clip_voice(s):
    path, start = utils.clip_path(s["id"]), float(s.get("trim_start", 0.0))
    if not utils.exists(path) or not utils.has_audio(path):
        return None
    a = audio.decode(path, start, s["duration"], channels=1)[:, 0]
    return a


def analyze():
    print("\n— Comparaison des voix —")
    rows = []
    for sid in config.VOICE_CHECK_SHOTS:
        s = utils.shot(sid)
        a = _clip_voice(s)
        feats = audio.voice_features(a) if a is not None else None
        rows.append((sid, s.get("speech"), feats))
    valid = [r for r in rows if r[2]]
    if len(valid) < 2:
        print("Pas assez de plans avec de la voix pour comparer (clips manquants ?).")
        return None
    f0_med = np.median([r[2]["f0"] for r in valid])
    c_med = np.median([r[2]["centroid"] for r in valid])
    flagged = []
    print("  %-5s %-10s %10s %14s   %s" % ("plan", "type", "F0 (Hz)", "timbre (Hz)", "écart"))
    for sid, kind, f in rows:
        if not f:
            print("  %-5s %-10s %10s %14s   clip absent / pas de voix détectée" % (sid, kind, "-", "-"))
            continue
        df0 = abs(f["f0"] - f0_med) / f0_med
        dc = abs(f["centroid"] - c_med) / c_med
        bad = df0 > config.VOICE_PITCH_TOLERANCE or dc > config.VOICE_TIMBRE_TOLERANCE
        if bad:
            flagged.append(sid)
        print("  %-5s %-10s %10.0f %14.0f   %+5.0f%% / %+5.0f%% %s" % (
            sid, kind, f["f0"], f["centroid"], 100 * (f["f0"] - f0_med) / f0_med,
            100 * (f["centroid"] - c_med) / c_med, "⚠" if bad else "ok"))
        if f["f0"] > 175:
            print("        ⚠ voix aiguë pour un homme de 20-25 ans (F0 typique 95-150 Hz)")
            if sid not in flagged:
                flagged.append(sid)
    print("  (Mesure indicative : écoute aussi les clips. Une voix off et une voix à l'écran"
          " peuvent légèrement différer.)")
    return flagged


def step_voice(force_offer=False):
    flagged = analyze()
    if flagged is None:
        return
    if flagged:
        print("\n⚠ La voix varie trop sur les plans : %s" % ", ".join(flagged))
    else:
        print("\n✓ Les voix semblent cohérentes.")
        if not force_offer and not utils.ask("Refaire quand même toutes les répliques avec une voix unique (TTS) ?"):
            return
    if flagged and not utils.ask("Refaire toutes les répliques avec une seule voix masculine française (TTS) ?"):
        return
    redo_with_tts()


def redo_with_tts():
    speaking = [s for s in config.SHOTS if s.get("line") and utils.exists(utils.clip_path(s["id"]))]
    if not speaking:
        print("Aucun plan parlé disponible.")
        return
    m = config.TTS_MODEL
    chars = sum(len(s["line"]) for s in speaking)
    lm = config.LIPSYNC_MODEL
    onscreen = [s for s in speaking if s.get("speech") == "dialogue"]
    ls_secs = sum(s["duration"] for s in onscreen)
    lines = [("Voix TTS (%s), %d caractères" % (m["endpoint"], chars), len(speaking),
              "%.2f $/1k car." % m["price_per_1000_chars"], chars / 1000.0 * m["price_per_1000_chars"])]
    print("\nPlans re-doublés : %s" % ", ".join(s["id"] for s in speaking))
    if not utils.confirm_cost(lines):
        return
    utils.d("voice")
    state = utils.load_state()
    for s in speaking:
        res = fal_api.call(m["endpoint"], dict(m["args"], text=s["line"]), "voix plan %s" % s["id"])
        url = fal_api.first_url(res, "audio")
        if not url:
            print("  ✗ plan %s : TTS échouée (voir logs/errors.log)" % s["id"])
            continue
        raw = utils.p(config.DIRS["voice"], "plan_%s_tts.mp3" % s["id"])
        if utils.exists(raw):
            utils.archive(raw)
        fal_api.download(url, raw)
        align(s, raw)
        state = utils.load_state()
        state.setdefault("tts", {})[s["id"]] = True
        utils.save_state(state)
        print("  ✓ %s" % tts_voice_path(s["id"]))

    if onscreen and utils.ask("\nRe-synchroniser les lèvres des plans face caméra (%s) avec %s ?\n"
                              "  (sinon la voix est seulement calée sur le timing d'origine)"
                              % (", ".join(s["id"] for s in onscreen), lm["endpoint"])):
        lip_lines = [("Lip sync (%s)" % lm["endpoint"], "%ds" % ls_secs,
                      "%.3f $/s" % lm["price_per_second"], ls_secs * lm["price_per_second"])]
        if utils.confirm_cost(lip_lines):
            for s in onscreen:
                if uses_tts(s["id"]):
                    lipsync(s)


def align(s, raw):
    """Cale la voix TTS sur la parole d'origine (début + durée) pour garder le lip sync."""
    n = int(s["duration"] * audio.SR)
    orig = _clip_voice(s)
    tts = audio.decode(raw, channels=1)[:, 0]
    t0, t1 = audio.speech_span(tts)
    tts = tts[int(t0 * audio.SR): int(t1 * audio.SR)]
    if orig is not None and np.abs(orig).max() > 1e-3:
        o0, o1 = audio.speech_span(orig)
    else:
        o0, o1 = 0.3, 0.3 + len(tts) / audio.SR
    target = max(0.3, o1 - o0)
    ratio = (len(tts) / audio.SR) / target          # >1 → accélérer
    ratio = float(np.clip(ratio, 0.8, 1.25))
    tmp = utils.p(config.DIRS["work"], "tts_tmp_%s.wav" % s["id"])
    utils.d("work")
    audio.write_wav(tmp, np.stack([tts, tts], axis=1))
    stretched = audio.decode(tmp, filters="atempo=%.4f" % ratio)
    os.remove(os.path.join(utils.ROOT, tmp))
    out = np.zeros((n, 2), dtype=np.float32)
    start = int(o0 * audio.SR)
    seg = stretched[: max(0, n - start)]
    out[start:start + len(seg)] = seg
    dest = tts_voice_path(s["id"])
    if utils.exists(dest):
        utils.archive(dest)
    audio.write_wav(dest, out)
    print("    calage : début %.2f s, vitesse ×%.2f" % (o0, ratio))


def lipsync(s):
    lm = config.LIPSYNC_MODEL
    utils.d("work"), utils.d("lipsync")
    src = utils.p(config.DIRS["work"], "lipsync_in_%s.mp4" % s["id"])
    utils.ffmpeg("-ss", "%.3f" % float(s.get("trim_start", 0.0)), "-i", utils.clip_path(s["id"]),
                 "-t", "%.3f" % s["duration"], "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", src)
    wav = tts_voice_path(s["id"])
    args = dict(lm["args"], video_url=fal_api.upload(src), audio_url=fal_api.upload(wav))
    res = fal_api.call(lm["endpoint"], args, "lip sync plan %s" % s["id"])
    url = fal_api.first_url(res, "video")
    if not url:
        print("  ✗ lip sync plan %s échoué (le clip d'origine sera utilisé)" % s["id"])
        return
    dest = utils.p(config.DIRS["lipsync"], "plan_%s.mp4" % s["id"])
    if utils.exists(dest):
        utils.archive(dest)
    fal_api.download(url, dest)
    state = utils.load_state()
    state.setdefault("lipsync", {})[s["id"]] = True
    utils.save_state(state)
    print("  ✓ %s" % dest)
