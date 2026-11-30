# -*- coding: utf-8 -*-
"""Étapes 4, 5 et 6 : montage, étalonnage, textes, design sonore, exports."""
import json
import os
import re

import numpy as np

import config
from . import audio, utils, voice

OUT_FINAL = "kevin-le-kiwi-ep1.mp4"
OUT_CLEAN = "kevin-le-kiwi-ep1-clean.mp4"


# ------------------------------------------------------------------ timeline
def timeline():
    """Liste de dicts {kind, id, start, dur} dans l'ordre du film."""
    items, t = [], 0.0
    for entry in config.TIMELINE:
        if entry == "title":
            dur, kind = config.TITLE_CARD["duration"], "title"
        elif entry == "black":
            dur, kind = config.BLACK_BEFORE_12, "black"
        else:
            dur, kind = float(utils.shot(entry)["duration"]), "shot"
        items.append({"kind": kind, "id": entry, "start": t, "dur": dur})
        t += dur
    return items


def shot_item(tl, shot_id):
    for it in tl:
        if it["kind"] == "shot" and it["id"] == shot_id:
            return it
    raise KeyError(shot_id)


def rel_time(item, value):
    """Temps relatif au plan → absolu. Valeur négative = depuis la fin, None = fin."""
    if value is None:
        return item["start"] + item["dur"]
    if value < 0:
        return item["start"] + item["dur"] + value
    return item["start"] + value


def missing_clips():
    return [s["id"] for s in config.SHOTS if s["id"] in config.TIMELINE and not utils.exists(utils.clip_path(s["id"]))]


# ------------------------------------------------------------------ vidéo
def _esc(path):
    return path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def _textfile(name, text):
    path = utils.p(utils.d("work"), name)
    with open(os.path.join(utils.ROOT, path), "w", encoding="utf-8") as f:
        f.write(text)
    return path


def _encode_args():
    return ["-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(config.INTERMEDIATE_CRF),
            "-pix_fmt", "yuv420p", "-r", str(config.FPS), "-video_track_timescale", "15360"]


def render_shot(item, out):
    s = utils.shot(item["id"])
    src, ss = voice.source(s)
    D = item["dur"]
    W, H = config.WIDTH, config.HEIGHT
    grade = config.GRADE_COLD if s.get("grade") == "cold" else config.GRADE_WARM
    vf = ("trim=start=%.3f,setpts=PTS-STARTPTS,"
          "scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d,setsar=1,"
          "fps=%d,tpad=stop_mode=clone:stop_duration=%.3f,trim=duration=%.3f,setpts=PTS-STARTPTS,%s"
          % (ss, W, H, W, H, config.FPS, D, D, grade))
    if s.get("fade_out"):
        vf += ",fade=t=out:st=%.3f:d=%.3f" % (D - s["fade_out"], s["fade_out"])
    vf += ",format=yuv420p"
    utils.ffmpeg("-i", src, "-vf", vf, "-t", "%.3f" % D, *_encode_args(), out)


def render_title(item, out):
    tc = config.TITLE_CARD
    D, fi = item["dur"], tc["fade_in"]
    t1 = _textfile("title_main.txt", tc["title"])
    t2 = _textfile("title_sub.txt", tc["subtitle"])
    alpha = "'min(1,t/%.3f)'" % fi
    vf = ("drawtext=fontfile=%s:textfile=%s:fontsize=%d:fontcolor=%s:x=(w-text_w)/2:y=h/2-text_h-20:alpha=%s,"
          "drawtext=fontfile=%s:textfile=%s:fontsize=%d:fontcolor=%s:x=(w-text_w)/2:y=h/2+28:alpha=%s,"
          "format=yuv420p"
          % (_esc(config.FONT_BOLD), _esc(t1), tc["title_size"], tc["title_color"], alpha,
             _esc(config.FONT_ITALIC), _esc(t2), tc["subtitle_size"], tc["subtitle_color"], alpha))
    utils.ffmpeg("-f", "lavfi", "-i", "color=c=black:s=%dx%d:r=%d:d=%.3f" % (config.WIDTH, config.HEIGHT, config.FPS, D),
                 "-vf", vf, "-t", "%.3f" % D, *_encode_args(), out)


def render_black(item, out):
    utils.ffmpeg("-f", "lavfi", "-i", "color=c=black:s=%dx%d:r=%d:d=%.3f" % (config.WIDTH, config.HEIGHT, config.FPS, item["dur"]),
                 "-vf", "format=yuv420p", "-t", "%.3f" % item["dur"], *_encode_args(), out)


def build_video(tl):
    work = utils.d("work")
    seg_paths = []
    for i, it in enumerate(tl):
        out = utils.p(work, "seg_%02d_%s.mp4" % (i, it["id"]))
        print("  · segment %-6s %5.2f s" % (it["id"], it["dur"]))
        {"shot": render_shot, "title": render_title, "black": render_black}[it["kind"]](it, out)
        seg_paths.append(out)
    lst = utils.p(work, "concat.txt")
    with open(os.path.join(utils.ROOT, lst), "w", encoding="utf-8") as f:
        for sp in seg_paths:
            f.write("file '%s'\n" % os.path.basename(sp))
    video = utils.p(work, "film_video.mp4")
    utils.ffmpeg("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)
    return video


# ------------------------------------------------------------------ audio
def _edge_fade(a, ms=15):
    n = min(len(a) // 2, int(audio.SR * ms / 1000))
    if n > 0:
        ramp = np.linspace(0, 1, n, dtype=np.float32)[:, None]
        a[:n] *= ramp
        a[-n:] *= ramp[::-1]
    return a


def _place(mix, a, t, gain=1.0):
    i = int(round(t * audio.SR))
    if i >= len(mix) or len(a) == 0:
        return
    if i < 0:
        a, i = a[-i:], 0
    end = min(len(mix), i + len(a))
    mix[i:end] += a[: end - i] * gain


def shot_audio(item):
    """Son propre au plan (voix ou ambiance du clip), déjà calé à la durée du plan."""
    s = utils.shot(item["id"])
    n = int(round(item["dur"] * audio.SR))
    mode = s.get("clip_audio", "ambience")
    if mode == "mute":
        return None
    if mode == "voice" and voice.uses_tts(s["id"]):
        a = audio.decode(voice.tts_voice_path(s["id"]),
                         filters="loudnorm=I=%d:TP=-2:LRA=11" % config.VOICE_LUFS)
    else:
        src, ss = utils.clip_path(s["id"]), float(s.get("trim_start", 0.0))
        if not utils.has_audio(src):
            return None
        lufs = config.VOICE_LUFS if mode == "voice" else config.VOICE_LUFS + config.AMBIENCE_GAIN_DB
        a = audio.decode(src, ss, item["dur"], filters="loudnorm=I=%d:TP=-2:LRA=11" % lufs)
    a = _edge_fade(audio.fit(a, n))
    if s.get("fade_out"):
        f = int(s["fade_out"] * audio.SR)
        a[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    return a


def build_audio(tl, with_music=True):
    total = tl[-1]["start"] + tl[-1]["dur"]
    N = int(round(total * audio.SR))
    mix = np.zeros((N, 2), dtype=np.float32)

    # voix / sons des clips
    for it in tl:
        if it["kind"] != "shot":
            continue
        a = shot_audio(it)
        if a is not None:
            _place(mix, a, it["start"])

    # ambiance de chambre (coupée pendant le plan 11 et le noir : silence total)
    room = audio.room_tone(total) * audio.db(config.ROOM_TONE_DB + 20)
    env = np.ones(N, dtype=np.float32)
    silent = [it for it in tl if it["id"] in ("11", "black")]
    for it in silent:
        a, b = int(it["start"] * audio.SR), int((it["start"] + it["dur"]) * audio.SR)
        env[a:b] = 0.0
    k = int(0.25 * audio.SR)  # lissage
    env = np.convolve(env, np.ones(k) / k, mode="same").astype(np.float32)
    mix += room[:N] * env[:, None]

    # effets sonores
    for ev in config.SFX_EVENTS:
        it = shot_item(tl, ev["shot"])
        s = utils.shot(ev["shot"])
        start = s.get("ding_at", 0.0) if ev["start"] == "ding_at" else ev["start"]
        dur = ev["duration"] if ev["duration"] else it["dur"] - start
        a = audio.sfx(ev["sfx"], dur)
        _place(mix, a, it["start"] + start, audio.db(ev["gain_db"]))

    # musique
    music_path = config.MUSIC_FILE
    if with_music and utils.exists(music_path):
        print("  · musique : %s" % music_path)
        mix += music_track(tl, N)
    else:
        print("  · pas de music/music.mp3 → pas de musique")
    return mix, total


def music_track(tl, N):
    m = audio.decode(config.MUSIC_FILE)
    if len(m) == 0:
        return np.zeros((N, 2), dtype=np.float32)
    reps = int(np.ceil(N / len(m))) + 1
    loop = np.tile(m, (reps, 1))
    out = np.zeros((N, 2), dtype=np.float32)
    sr = audio.SR
    cut = int(shot_item(tl, "11")["start"] * sr)
    s12 = shot_item(tl, "12")
    ding_t = s12["start"] + utils.shot("12").get("ding_at", 0.0)
    restart = int(ding_t * sr)
    loud_end = int(shot_item(tl, config.MUSIC_LOUD_UNTIL_SHOT)["start"] * sr)

    # partie A : du début jusqu'au plan 11 (fondu de 0,6 s)
    a = loop[:cut].copy() * audio.db(config.MUSIC_GAIN_DB)
    f = min(len(a), int(0.6 * sr))
    if f:
        a[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    out[:cut] = a
    # partie B : relance forte au « ding », puis redescend sous la voix
    off = int(config.MUSIC_RESTART_AT * sr)
    b = loop[off: off + (N - restart)].copy()
    gain = np.full(len(b), audio.db(config.MUSIC_LOUD_GAIN_DB), dtype=np.float32)
    ramp = int(1.5 * sr)
    j = loud_end - restart
    if 0 < j < len(b):
        r = np.linspace(audio.db(config.MUSIC_LOUD_GAIN_DB), audio.db(config.MUSIC_GAIN_DB),
                        min(ramp, len(b) - j), dtype=np.float32)
        gain[j:j + len(r)] = r
        gain[j + len(r):] = audio.db(config.MUSIC_GAIN_DB)
    tail = min(len(b), int(2.0 * sr))
    gain[-tail:] *= np.linspace(1, 0, tail, dtype=np.float32)
    b *= gain[:, None]
    out[restart:restart + len(b)] = b
    return out


def normalize(src, dst):
    """Loudnorm 2 passes vers config.FINAL_LUFS."""
    target = "I=%s:TP=%s:LRA=11" % (config.FINAL_LUFS, config.FINAL_TRUE_PEAK)
    res = utils.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=%s:print_format=json" % target,
                     "-f", "null", "-"])
    js = json.loads(re.findall(r"\{[^{}]*\}", res.stderr)[-1])
    af = ("loudnorm=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (target, js["input_i"], js["input_tp"], js["input_lra"], js["input_thresh"], js["target_offset"]))
    utils.ffmpeg("-i", src, "-af", af, "-ar", str(audio.SR), "-c:a", "pcm_s24le", dst)
    res = utils.run(["ffmpeg", "-hide_banner", "-i", dst, "-af", "loudnorm=%s:print_format=json" % target,
                     "-f", "null", "-"])
    out = json.loads(re.findall(r"\{[^{}]*\}", res.stderr)[-1])
    print("  · loudness finale : %s LUFS, true peak %s dBTP" % (out["input_i"], out["input_tp"]))


# ------------------------------------------------------------------ textes
def text_filters(tl, base_label, out_label):
    """Filtre complexe : ombre douce (calque flouté) + texte blanc, fondus 0,3 s."""
    st = config.TEXT_STYLE
    total = tl[-1]["start"] + tl[-1]["dur"]
    shadow, white = [], []
    for i, ov in enumerate(config.TEXT_OVERLAYS):
        it = shot_item(tl, ov["shot"])
        a, b = rel_time(it, ov["start"]), rel_time(it, ov["end"])
        f = st["fade"]
        tf = _esc(_textfile("overlay_%d.txt" % i, ov["text"]))
        alpha = "'min(1,max(0,(t-%.3f)/%.3f))*min(1,max(0,(%.3f-t)/%.3f))'" % (a, f, b, f)
        x = "%d+(w-%d-text_w)/2" % (st["margin_left"], st["margin_left"] + st["margin_right"])
        common = ("fontfile=%s:textfile=%s:fontsize=%d:enable='between(t,%.3f,%.3f)':alpha=%s"
                  % (_esc(st["font"]), tf, st["size"], a, b, alpha))
        o = st["shadow_offset"]
        shadow.append("drawtext=%s:fontcolor=%s:x=%s+%d:y=%d" % (common, st["shadow_color"], x, o, st["y"] + o))
        white.append("drawtext=%s:fontcolor=%s:x=%s:y=%d" % (common, st["color"], x, st["y"]))
    g = []
    g.append("color=c=black@0.0:s=%dx%d:r=%d:d=%.3f,format=rgba,%s,boxblur=%d:2[sh]"
             % (config.WIDTH, config.HEIGHT, config.FPS, total, ",".join(shadow), st["shadow_blur"]))
    g.append("[%s][sh]overlay=format=auto:shortest=1,%s[%s]" % (base_label, ",".join(white), out_label))
    return ";\n".join(g)


def export(video, wav, out, with_text, tl):
    look = "%s,%s" % (config.GRAIN, config.VIGNETTE)
    graph = "[0:v]%s[base]" % look
    if with_text:
        graph += ";\n" + text_filters(tl, "base", "txt") + ";\n[txt]format=yuv420p[v]"
    else:
        graph += ";\n[base]format=yuv420p[v]"
    script = utils.p(utils.d("work"), "graph_%s.txt" % ("text" if with_text else "clean"))
    with open(os.path.join(utils.ROOT, script), "w", encoding="utf-8") as f:
        f.write(graph)
    utils.ffmpeg("-i", video, "-i", wav, "-filter_complex_script", script, "-map", "[v]", "-map", "1:a",
                 "-c:v", "libx264", "-preset", config.X264_PRESET, "-crf", str(config.CRF),
                 "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(config.FPS),
                 "-c:a", "aac", "-b:a", "256k", "-ar", str(audio.SR),
                 "-movflags", "+faststart", "-shortest", out)


# ------------------------------------------------------------------ étape
def step_edit():
    missing = missing_clips()
    if missing:
        print("❌ Clips manquants : %s" % ", ".join("plan_%s.mp4" % m for m in missing))
        print("   Génère-les (python generate.py --plan N) ou choisis les variantes (--choose ID=N).")
        return None
    tl = timeline()
    total = tl[-1]["start"] + tl[-1]["dur"]
    print("\n— Montage (%d éléments, %.1f s) —" % (len(tl), total))
    video = build_video(tl)
    print("— Son —")
    mix, _ = build_audio(tl)
    raw = utils.p(utils.d("work"), "mix_raw.wav")
    final_wav = utils.p(utils.d("work"), "mix_final.wav")
    audio.write_wav(raw, mix)
    normalize(raw, final_wav)
    out_dir = utils.d("out")
    out_final, out_clean = utils.p(out_dir, OUT_FINAL), utils.p(out_dir, OUT_CLEAN)
    print("— Exports —")
    export(video, final_wav, out_final, True, tl)
    print("  ✓ %s" % out_final)
    export(video, final_wav, out_clean, False, tl)
    print("  ✓ %s" % out_clean)
    return out_final
