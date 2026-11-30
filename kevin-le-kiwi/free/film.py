# -*- coding: utf-8 -*-
"""
Version GRATUITE de « Kévin le Kiwi – Épisode 1 » : animation 2D dessinée en code
+ voix française open source (Piper), sans aucun service payant.

Produit clips/plan_XX.mp4 pour chaque prise (même nommage que la version IA),
puis le montage habituel (python generate.py --step edit) s'applique tel quel.
"""
import math
import os
import subprocess
import sys
import urllib.request

import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import config  # noqa: E402
from free.draw import (C, H, W, Light, camera, clamp, draw_kevin, draw_laptop_back, draw_mug,  # noqa: E402
                       draw_note, draw_phone, draw_room, glow, hexrgb, kevin_back, laptop_front, lerp, linear,
                       mix, oval, paint, phone_grip, radial, ramp, rrect, smooth, text)

FPS = config.FPS
SR = 48000
VOICE_MODEL = "fr_FR-tom-medium"
VOICE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/tom/medium/"
VOICE_DIR = os.path.join(HERE, "voices")

# Répliques découpées pour le plan 6 (bafouillage, soupir, rire, reprise)
SPEECH_OVERRIDE = {
    "06": [(0.25, "Salut tout le monde, aujourd'hui je… euh…"), (3.05, "Ha ha."), (4.05, "Bon. Salut tout le monde !")],
}
SPEECH_START = 0.15


# =================================================================== VOIX (Piper)
def ensure_voice():
    os.makedirs(VOICE_DIR, exist_ok=True)
    for ext in (".onnx", ".onnx.json"):
        dest = os.path.join(VOICE_DIR, VOICE_MODEL + ext)
        if not os.path.exists(dest):
            print("  téléchargement de la voix %s%s…" % (VOICE_MODEL, ext))
            urllib.request.urlretrieve(VOICE_URL + VOICE_MODEL + ext, dest + ".part")
            os.replace(dest + ".part", dest)
    return os.path.join(VOICE_DIR, VOICE_MODEL + ".onnx")


def _piper(text_, out, length_scale):
    model = ensure_voice()
    res = subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", out, "--length-scale", "%.3f" % length_scale,
                          "--sentence-silence", "0.12"], input=text_.encode("utf-8"), capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode(errors="ignore")[-1500:])
    return _load(out)


def _load(path):
    res = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True)
    a = np.frombuffer(res.stdout, np.float32).copy()
    nz = np.where(np.abs(a) > 0.01)[0]
    return a[nz[0]: nz[-1] + 1] if len(nz) else a


def make_voice(shot, work):
    """Piste voix (mono, longueur = durée du plan) ou None."""
    D = shot["duration"]
    segs = SPEECH_OVERRIDE.get(shot["id"])
    if segs is None:
        if not shot.get("line"):
            return None
        segs = [(SPEECH_START, shot["line"])]
    track = np.zeros(int(D * SR), np.float32)
    for i, (start, line) in enumerate(segs):
        end_limit = segs[i + 1][0] - 0.1 if i + 1 < len(segs) else D - 0.12
        room = end_limit - start
        out = os.path.join(work, "voice_%s_%d.wav" % (shot["id"], i))
        ls = 1.0
        a = _piper(line, out, ls)
        if len(a) / SR > room:
            ls = max(0.72, ls * room / (len(a) / SR) * 0.98)
            a = _piper(line, out, ls)
        s0 = int(start * SR)
        a = a[: max(0, len(track) - s0)]
        track[s0:s0 + len(a)] += a * 0.9
        print("    voix %s : « %s » %.2f s (vitesse ×%.2f)" % (shot["id"], line[:40], len(a) / SR, 1 / ls))
    return track


def envelope(track, n_frames):
    """Ouverture de bouche par image (0..1) à partir de l'énergie de la voix."""
    if track is None:
        return np.zeros(n_frames)
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(track[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(track) else 0.0
                    for i in range(n_frames)])
    if env.max() > 0:
        env = env / np.percentile(env[env > 0], 90)
    env = np.clip((env - 0.12) * 1.25, 0, 1)
    out = np.zeros_like(env)
    for i in range(len(env)):  # attaque rapide, relâchement doux
        prev = out[i - 1] if i else 0
        out[i] = env[i] if env[i] > prev else prev * 0.55 + env[i] * 0.45
    return out


# =================================================================== OUTILS DE MISE EN SCÈNE
class Ctx:
    def __init__(self, t, T, mouth_env, seed=0):
        self.t, self.T, self.env, self.seed = t, T, mouth_env, seed

    def mouth(self, t=None):
        t = self.t if t is None else t
        i = int(t * FPS)
        return float(self.env[i]) if 0 <= i < len(self.env) else 0.0

    def blink(self, period=3.1, offset=0.9):
        """Clignement naturel : renvoie le facteur d'ouverture des yeux."""
        ph = (self.t + offset + self.seed * 0.37) % period
        if ph < 0.16:
            return 1 - math.sin(ph / 0.16 * math.pi) * 0.95
        return 1.0


def blurred(cv, sigma, draw_fn):
    cv.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma, sigma)))
    draw_fn()
    cv.restore()


def vignette(cv, strength=0.6, col="#000000"):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(C(col), shader=radial(W / 2, H / 2, H * 0.75,
                                                                   [C(col, 0), C(col, 0), C(col, strength)], [0, 0.55, 1])))


def light_mix(a, b, t):
    return Light(amb=lerp(a.amb, b.amb, t), ambcol=mix(a.ambcol, b.ambcol, t), key=lerp(a.key, b.key, t),
                 keycol=mix(a.keycol, b.keycol, t), keydir=tuple(lerp(x, y, t) for x, y in zip(a.keydir, b.keydir)),
                 led=lerp(a.led, b.led, t), ledcol=mix(a.ledcol, b.ledcol, t))


# Éclairages
DAY = Light(amb=0.72, ambcol=(1, 0.92, 0.8), key=0.75, keycol=hexrgb("#ffd59a"), keydir=(-0.85, -0.35), led=0.7)
EVENING = Light(amb=0.5, key=0.7, keydir=(-0.6, -0.5), led=1.0)
NIGHT_WARM = Light(amb=0.32, key=0.75, keycol=hexrgb("#ffcf85"), keydir=(0.0, 0.7), led=0.85)
COLD = Light(amb=0.3, ambcol=(0.55, 0.68, 1.0), key=0.45, keycol=Light.COLD, keydir=(0.5, -0.6), led=0.12,
             ledcol=hexrgb("#8a7a5a"))
COLD_DARK = Light(amb=0.13, ambcol=(0.5, 0.62, 1.0), key=0.2, keycol=Light.COLD, keydir=(0.5, -0.6), led=0.03,
                  ledcol=hexrgb("#8a7a5a"))
PHONE_GLOW = Light(amb=0.05, ambcol=(0.7, 0.78, 1), key=0.6, keycol=hexrgb("#c6d6ff"), keydir=(0.0, 1.0), led=0.0)
GOLDEN = Light(amb=0.75, ambcol=(1, 0.88, 0.62), key=1.0, keycol=Light.GOLD, keydir=(-0.6, -0.5), led=1.0)
MORNING = Light(amb=0.68, ambcol=(1, 0.9, 0.72), key=0.85, keycol=hexrgb("#ffcf7a"), keydir=(-0.85, -0.25), led=0.4)


def facecam(cv, c, Lroom, Lk, daylight=0.0, ks=3.25, kx=540, ky=1460, bg=(700, 760, 1.45), blur=13, sway=1.0, **kv):
    """Face cam (selfie) : chambre floue derrière, Kévin net devant."""
    t = c.t
    sx = math.sin(t * 1.3 + c.seed) * 6 * sway
    sy = math.sin(t * 1.7 + 1 + c.seed) * 5 * sway
    cv.save()
    blurred(cv, blur, lambda: (camera(cv, bg[0] + sx * 0.5, bg[1] + sy * 0.5, bg[2]),
                               draw_room(cv, Lroom, t=t, daylight=daylight, show_desk=False)))
    cv.restore()
    kv.setdefault("eye_open", c.blink())
    kv.setdefault("legs", False)
    draw_kevin(cv, kx + sx, ky + sy, ks, Lk, **kv)


# =================================================================== PLANS
def p01(cv, c):
    """Nuit noire, très gros plan des yeux éclairés par le téléphone, travelling avant lent."""
    cv.clear(C("#020205"))
    s = lerp(6.6, 7.6, smooth(c.t / c.T))
    eye_y = -0.34 * 150
    glow(cv, 540, 2150, 1300, "#8fb0ff", 0.55)
    draw_kevin(cv, 540, 980 - eye_y * s, s, PHONE_GLOW, eye_open=min(c.blink(period=9, offset=6.6), 1.0),
               look=(0, 0.35), pupil=0.85, brow=-0.15, smile=-0.05, blush=0.0, eye_glint="#cfe0ff", legs=False)
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(C("#000000"), shader=linear(0, 0, 0, H, [C("#000000", 0.92), C("#000000", 0.55),
                                                                                    C("#000000", 0.1)], [0, 0.45, 1])))
    vignette(cv, 0.92)


def p02(cv, c):
    nod = math.sin(ramp(c.t, 0.6, 1.3) * math.pi) * 22
    facecam(cv, c, DAY, DAY, daylight=1.0, ky=1460 + nod, mouth=c.mouth(), smile=0.45, brow=0.35,
            arms=("selfie", "down"), look=(0, 0.05))


def p03(cv, c):
    t = c.t
    if t < 3.4:
        z = lerp(1.0, 1.12, smooth(t / 3.4))
        cv.clear(C("#050403"))
        cv.save()
        cv.translate(W / 2, H / 2)
        cv.scale(z, z)
        cv.translate(-W / 2, -H / 2)
        blurred(cv, 16, lambda: (camera(cv, 600, 650, 1.3), draw_room(cv, NIGHT_WARM, t=t, show_desk=False)))
        glow(cv, 540, 820, 700, "#ffd27a", 0.25)
        click = clamp((t - 2.25) / 0.35) if t > 2.25 else 0.0
        video = (t - 2.55) / 0.4 + 0 if t > 2.55 else 0.0
        laptop_front(cv, 120, 520, 840, "dashboard", t, NIGHT_WARM, scroll=lerp(0.55, 0.0, ramp(t, 0.2, 1.9)),
                     hover=0, click=click, video=max(0.0, video))
        kevin_back(cv, 250, 1720, 2.3, Light(amb=0.25, key=0.4), rim_col="#ffd9a0", rim=0.7)
        cv.restore()
        vignette(cv, 0.6)
    else:
        u = t - 3.4
        cv.clear(C("#050403"))
        blurred(cv, 18, lambda: (camera(cv, 760, 700, 1.6), draw_room(cv, NIGHT_WARM, t=t, show_desk=False)))
        s = lerp(3.3, 3.45, u / 1.6)
        L = Light(amb=0.22, key=0.95, keycol=hexrgb("#ffe0a8"), keydir=(0.0, 0.8), led=0.6)
        draw_kevin(cv, 540, 1420, s, L, look=(0, 0.45), sparkle=ramp(u, 0.2, 0.7), smile=lerp(0.1, 0.85, ramp(u, 0.1, 0.8)),
                   brow_raise=0.4 * ramp(u, 0.1, 0.6), eye_glint="#ffe8b8", legs=False, arms=("typing", "typing"))
        glow(cv, 540, 2050, 900, "#ffd27a", 0.35)
        vignette(cv, 0.55)


def p04(cv, c):
    t = c.t
    bounce = math.sin(t * 7.5) * 7
    facecam(cv, c, EVENING, Light(amb=0.55, key=0.85, keydir=(-0.6, -0.5), led=1.0), daylight=0.35,
            ky=1460 + bounce, tilt=math.sin(t * 2.2) * 3, mouth=c.mouth(), smile=0.8, brow_raise=0.35 + 0.2 * c.mouth(),
            arms=("selfie", "gesture"), arm_phase=t * 1.1, sway=1.4)


def p05(cv, c):
    t = c.t
    L = NIGHT_WARM
    if t < 1.5:   # stylo qui écrit
        cv.clear(C("#0b0805"))
        blurred(cv, 20, lambda: (camera(cv, 700, 1250, 2.2), draw_room(cv, L, t=t)))
        cv.save()
        cv.translate(540, 1040)
        cv.rotate(-8)
        cv.drawRect(skia.Rect.MakeLTRB(-430, -520, 430, 560), paint(C("#000000", 0.5), blur=25))
        cv.drawRect(skia.Rect.MakeLTRB(-420, -520, 420, 540), paint(L.c("#f2ead6")))
        for i in range(15):
            cv.drawLine(-380, -420 + i * 64, 380, -420 + i * 64, paint(L.c("#9db4d8", 0.6), stroke=3))
        cv.drawLine(-320, -520, -320, 540, paint(L.c("#e08a8a", 0.7), stroke=3))
        lines = ["Module 3 : la niche", "→ produits digitaux", "→ revente = MRR", "→ 1 vidéo / jour"]
        prog = ramp(t, 0.0, 1.45) * len(lines)
        ink = L.c("#1d2a6b")
        px, py = -280, -360
        for i, ln in enumerate(lines):
            frac = clamp(prog - i)
            if frac <= 0:
                break
            cv.save()
            w = text(cv, ln, -300, -350 + i * 128, 56, C((0, 0, 0), 0), kind="italic")
            cv.clipRect(skia.Rect.MakeLTRB(-310, -430 + i * 128, -300 + w * frac, -320 + i * 128))
            text(cv, ln, -300, -350 + i * 128, 56, ink, kind="italic")
            cv.restore()
            px, py = -300 + w * frac, -365 + i * 128
        # stylo + main
        cv.save()
        cv.translate(px, py + math.sin(t * 40) * 4)
        cv.rotate(35)
        cv.drawRoundRect(skia.Rect.MakeLTRB(-14, -330, 14, 0), 12, 12, paint(L.c("#20222b")))
        cv.drawRect(skia.Rect.MakeLTRB(-14, -40, 14, -10), paint(C("#d9b25a")))
        cv.restore()
        cv.drawCircle(px + 200, py - 290, 70, paint(L.c("#7a4d2a"), shader=radial(px + 185, py - 305, 90,
                                                                                  [L.c("#a06e40"), L.c("#5a361a")])))
        cv.restore()
        vignette(cv, 0.6)
    elif t < 3.0:   # leçon vidéo par-dessus l'épaule
        u = t - 1.5
        cv.clear(C("#050403"))
        blurred(cv, 16, lambda: (camera(cv, 600, 650, 1.3), draw_room(cv, L, t=t, show_desk=False)))
        laptop_front(cv, 110, 560, 860, "lesson", u, L, module=3)
        glow(cv, 540, 800, 650, "#9fb8ff", 0.18)
        kevin_back(cv, 820, 1730, 2.2, Light(amb=0.25, key=0.4), rim_col="#cfe0ff", rim=0.6)
        vignette(cv, 0.6)
    elif t < 4.2:   # mug fumant
        cv.clear(C("#0a0705"))
        for i, (bx, by, br) in enumerate([(200, 500, 90), (480, 380, 60), (820, 560, 110), (900, 300, 50), (300, 760, 70)]):
            glow(cv, bx, by, br * 2.2, "#ffc23d", 0.55)
        cv.drawRect(skia.Rect.MakeLTRB(0, 1350, W, H), paint(L.c("#6b4527"), shader=linear(0, 1350, 0, H, [L.c("#8a5c34"), L.c("#24160b")])))
        draw_mug(cv, 520, 1250, 4.0, L, t * 1.4, steam=True)
        glow(cv, 380, 1000, 400, "#ffdca0", 0.2)
        vignette(cv, 0.6)
    else:           # la fenêtre passe du jour à la nuit
        u = (t - 4.2) / 1.8
        dl = 1 - smooth(u)
        Lw = light_mix(L, DAY, dl)
        cv.clear(C("#000000"))
        camera(cv, 250, 600, 2.4 + 0.1 * u)
        draw_room(cv, Lw, t=t * 3, daylight=dl, show_desk=False)
        cv.resetMatrix()
        vignette(cv, 0.6)


def p06(cv, c):
    t = c.t
    cv.clear(C("#000000"))
    cv.save()
    camera(cv, 600, 1230, 1.65)
    draw_room(cv, EVENING, t=t, ring=0.4)
    talking = c.mouth() > 0.05
    sigh = ramp(t, 2.15, 2.5) * (1 - ramp(t, 2.85, 3.0))
    laugh = ramp(t, 2.95, 3.05) * (1 - ramp(t, 3.85, 4.0))
    restart = ramp(t, 3.9, 4.1)
    kv = dict(mouth=c.mouth(), smile=lerp(0.35, 0.9, restart), look=(0.35, 0.05), arms=("wave" if restart > 0.5 else "down", "down"),
              arm_phase=t * 1.6, eye_open=c.blink())
    if sigh > 0:
        kv.update(eye_open=lerp(1, 0.25, sigh), squash=0.05 * sigh, smile=0.0, brow=-0.4 * sigh)
    if laugh > 0:
        kv.update(happy_eyes=1.0 if laugh > 0.3 else 0.0, mouth=max(c.mouth(), 0.5 + 0.3 * abs(math.sin(t * 20))),
                  smile=0.9, squash=0.04 * math.sin(t * 22))
    bob = -abs(math.sin(t * 22)) * 10 * laugh
    draw_kevin(cv, 560, 1340 + bob, 1.1, EVENING, **kv)
    cv.restore()
    # ring light au premier plan (flou) avec le téléphone au centre
    def ring():
        cv.drawCircle(930, 1000, 230, paint(C("#fffaf0", 0.9), stroke=48, blur=26))
        cv.drawCircle(930, 1000, 230, paint(C("#ffffff"), stroke=26))
        cv.drawRoundRect(skia.Rect.MakeLTRB(860, 870, 1000, 1130), 20, 20, paint(C("#111114")))
        cv.drawCircle(960, 900, 14, paint(C("#2a2a30")))
        cv.drawLine(930, 1230, 930, H + 20, paint(C("#18181b"), stroke=22))
    blurred(cv, 10, ring)
    glow(cv, 930, 1000, 600, "#fff3dc", 0.25)
    # voyant « REC »
    if int(t * 2) % 2 == 0 and not (2.2 < t < 3.9):
        cv.drawCircle(80, 300, 16, paint(C("#ff3b30")))
        text(cv, "REC", 106, 314, 40, "#ffffff")
    vignette(cv, 0.55)


def p07(cv, c):
    t = c.t
    L = NIGHT_WARM
    if t < 2.2:
        cv.clear(C("#050403"))
        z = lerp(1.25, 1.35, t / 2.2)
        cv.save()
        cv.translate(W / 2, H / 2)
        cv.scale(z, z)
        cv.translate(-W / 2, -H / 2)
        laptop_front(cv, 110, 640, 860, "timeline", t / 2.2, L)
        cv.restore()
        glow(cv, 540, 900, 700, "#ffd27a", 0.15)
        vignette(cv, 0.6)
    elif t < 4.0:
        u = t - 2.2
        cv.clear(C("#0b0805"))
        blurred(cv, 20, lambda: (camera(cv, 700, 1100, 1.8), draw_room(cv, L, t=t)))
        press = clamp((u - 0.75) / 0.25)
        draw_phone(cv, 540, 980, 560, "publish", t, press=press, done=ramp(u, 1.0, 1.2))
        phone_grip(cv, 540, 980, 560, L)
        reach = ramp(u, 0.2, 0.75) * (1 - ramp(u, 1.25, 1.6))
        fx = lerp(860, 540, reach)
        fy = lerp(1800, 1312, reach) + 14 * press * (1 - ramp(u, 1.0, 1.25))
        cv.drawRoundRect(skia.Rect.MakeLTRB(fx - 30, fy, fx + 30, fy + 300), 30, 30, paint(L.c("#8a5a32")))
        cv.drawCircle(fx + 10, fy + 360, 95, paint(L.c("#7a4d2a")))
        vignette(cv, 0.55)
    else:
        facecam(cv, c, NIGHT_WARM, Light(amb=0.35, key=0.85, keycol=hexrgb("#ffdca8"), keydir=(0.0, 0.8), led=0.8),
                bg=(700, 700, 1.5), look=(0.25, -0.55), smile=0.35, brow=-0.15, brow_raise=0.25, arms=("phone", "phone"),
                eye_glint="#ffe8b8")
        vignette(cv, 0.5)


def p08(cv, c):
    t = c.t
    if t < 3.2:
        cv.clear(C("#03050c"))
        blurred(cv, 22, lambda: (camera(cv, 700, 1000, 1.6), draw_room(cv, COLD, t=t)))
        z = lerp(1.0, 1.08, t / 3.2)
        cv.save()
        cv.translate(540, 980)
        cv.scale(z, z)
        cv.translate(-540, -980)
        draw_phone(cv, 540, 980, 560, "stats", t, notif=ramp(t, 1.45, 1.8))
        phone_grip(cv, 540, 980, 560, COLD)
        cv.restore()
        vignette(cv, 0.7)
    else:
        u = t - 3.2
        close = ramp(u, 0.6, 1.4)
        dark = ramp(u, 1.2, 2.6)
        L = light_mix(COLD, COLD_DARK, dark)
        cv.clear(C("#000000"))
        camera(cv, 660, 1130, lerp(1.3, 1.38, u / 3.8))
        kv = dict(x=700, y=1050, scale=1.08, look=(0, 0.85), eye_open=lerp(1.0, 0.55, ramp(u, 0.2, 1.6)),
                  brow=-0.6, smile=-0.45, blush=0.0, arms=("typing" if close < 0.3 else "down", "typing" if close < 0.6 else "down"))
        draw_room(cv, L, t=t, daylight=0.0, laptop_open=1 - close, laptop_glow="#9fb8ff" if close < 0.9 else None,
                  ring=0.0, kevin=kv, mug_steam=False)
        if close < 1:
            glow(cv, 700, 1180, 330, "#9fb8ff", 0.45 * (1 - close))
        cv.resetMatrix()
        vignette(cv, 0.75)


def p09(cv, c):
    t = c.t
    reopen = ramp(t, 5.1, 5.9)
    warm = ramp(t, 5.3, 7.0)
    doubt = Light(amb=0.24, ambcol=(0.55, 0.68, 1.0), key=0.38, keycol=Light.COLD, keydir=(0.5, -0.6), led=0.05,
                  ledcol=hexrgb("#8a7a5a"))
    Lk = light_mix(doubt, NIGHT_WARM, warm * 0.85)
    if 2.4 <= t < 3.6:   # le post-it dans un rai de lumière
        u = t - 2.4
        cv.clear(C("#000000"))
        camera(cv, 800, 570, lerp(2.5, 2.7, u / 1.2))
        draw_room(cv, COLD_DARK, t=t, note_ray=0.0, ring=0.0, show_desk=False)
        beam = skia.Path()
        beam.moveTo(380, 330)
        beam.lineTo(430, 360)
        beam.lineTo(900, 640)
        beam.lineTo(760, 470)
        beam.close()
        cv.drawPath(beam, paint(C("#dfe8ff", 0.16), blur=14))
        draw_note(cv, 800, 560, 1.0, COLD_DARK, ray=1.0)
        cv.resetMatrix()
        vignette(cv, 0.7)
        return
    cv.clear(C("#000000"))
    camera(cv, 720, 960, lerp(1.55, 1.7, t / c.T))
    look_up = ramp(t, 0.7, 2.0)
    breath = math.sin(ramp(t, 3.7, 4.9) * math.pi)
    kv = dict(x=700, y=1050, scale=1.08, look=(lerp(0, 0.55, look_up), lerp(0.85, -0.75, look_up)) if t < 4.9 else (0, 0.6),
              eye_open=1.0 if not (3.95 < t < 4.6) else 0.08, brow=lerp(-0.5, 0.35, ramp(t, 4.5, 5.2)),
              smile=lerp(-0.35, 0.25, ramp(t, 5.6, 6.6)), squash=-0.05 * breath, blush=0.0,
              arms=("typing", "typing") if reopen > 0.2 else ("down", "down"))
    draw_room(cv, Lk, t=t, laptop_open=reopen, laptop_glow="#ffd27a" if reopen > 0.1 else None, ring=0.0,
              note_ray=0.55 if t < 5.5 else 0.3, kevin=kv, mug_steam=False)
    if reopen > 0:
        glow(cv, 700, 1180, 380, "#ffcf85", 0.55 * reopen)
    cv.resetMatrix()
    vignette(cv, 0.72)


def p10(cv, c):
    t = c.t
    if t < 2.6:   # téléphone posé sur le bureau qui vibre
        cv.clear(C("#060402"))
        L = Light(amb=0.18, key=0.4, keycol=hexrgb("#aabfff"), keydir=(0, 0), led=0.0)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint(L.c("#5a381c"), shader=linear(0, 0, W, H, [L.c("#6b4527"), L.c("#2a1a0e")])))
        for i in range(9):
            cv.drawLine(0, 120 + i * 210, W, 160 + i * 210, paint(L.c("#000000", 0.25), stroke=4))
        vib = 0.0
        for a, b in ((0.3, 0.72), (0.92, 1.34)):
            if a <= t < b:
                vib = 1.0
        jx = math.sin(t * 160) * 7 * vib
        jr = math.sin(t * 130) * 1.2 * vib
        lit = ramp(t, 0.3, 0.45)
        glow(cv, 540, 960, 900, "#9fb8ff", 0.45 * lit)
        cv.save()
        cv.translate(540 + jx, 960)
        cv.rotate(-12 + jr)
        draw_phone(cv, 0, 0, 600, "lock" if lit > 0 else "dark", t, clock="02:07", notif=ramp(t, 0.5, 0.8))
        cv.restore()
        vignette(cv, 0.8)
    elif t < 5.0:   # Kévin se redresse d'un coup
        u = t - 2.6
        up = ramp(u, 0.0, 0.3)
        cv.clear(C("#020204"))
        blurred(cv, 16, lambda: (camera(cv, 700, 900, 1.5), draw_room(cv, Light(amb=0.12, key=0.2, led=0.25), t=t,
                                                                       show_desk=False, ring=0.0)))
        L = Light(amb=0.12, ambcol=(0.8, 0.85, 1), key=0.95, keycol=hexrgb("#c6d6ff"), keydir=(0, 0.9), led=0.0)
        draw_kevin(cv, 540, lerp(1650, 1400, up), 2.6, L, look=(0, 0.6), pupil=lerp(1, 0.75, up),
                   eye_open=lerp(0.4, 1.0, up) if u < 1.0 else c.blink(), brow_raise=0.6 * up * (1 - ramp(u, 0.9, 1.4)),
                   brow=0.45 * ramp(u, 0.9, 1.4), smile=0.1, mouth=0.25 * up * (1 - ramp(u, 0.6, 0.9)),
                   arms=("phone", "phone"), arm_phase=t, eye_glint="#dce6ff", legs=False)
        # dos du téléphone au premier plan
        cv.drawRoundRect(skia.Rect.MakeLTRB(400, 1560, 680, 1980), 40, 40, paint(C("#1b1b1f")))
        cv.drawCircle(450, 1610, 22, paint(C("#2c2c33")))
        glow(cv, 540, 1500, 500, "#c6d6ff", 0.35)
        vignette(cv, 0.7)
    else:           # il tape une réponse détaillée
        u = t - 5.0
        cv.clear(C("#020204"))
        draw_phone(cv, 540, 960, 600, "dm", t, reply=ramp(u, 0.0, 1.9))
        phone_grip(cv, 540, 960, 600, Light(amb=0.25, key=0.6, keycol=hexrgb("#c6d6ff"), keydir=(0, -1), led=0.0))
        vignette(cv, 0.7)


def p11(cv, c):
    t = c.t
    if t < 1.8:
        cv.clear(C("#010102"))
        z = lerp(1.0, 1.05, t / 1.8)
        cv.save()
        cv.translate(540, 960)
        cv.scale(z, z)
        cv.translate(-540, -960)
        glow(cv, 540, 960, 800, "#9fb8ff", 0.25)
        draw_phone(cv, 540, 960, 600, "pending", t)
        phone_grip(cv, 540, 960, 600, Light(amb=0.2, key=0.5, keycol=hexrgb("#c6d6ff"), keydir=(0, -1), led=0.0))
        cv.restore()
        vignette(cv, 0.8)
    else:
        u = t - 1.8
        cv.clear(C("#010102"))
        s = lerp(3.3, 4.1, u / 3.2)
        L = Light(amb=0.07, ambcol=(0.8, 0.85, 1), key=1.0, keycol=hexrgb("#c6d6ff"), keydir=(0, 1.0), led=0.0)
        glow(cv, 540, 2100, 1100, "#9fb8ff", 0.5)
        draw_kevin(cv, 540, 1080 + 0.34 * 150 * s, s, L, look=(0, 0.55), pupil=0.7, eye_open=1.0, smile=-0.05,
                   mouth=0.08, brow_raise=0.2, blush=0.0, eye_glint="#dce6ff", legs=False, arms=("hidden", "hidden"))
        vignette(cv, 0.88)


def p12(cv, c):
    t = c.t
    ding = utils_ding()
    if t < 1.15:
        cv.clear(C("#020203"))
        glow(cv, 540, 960, 900, "#4ade80", 0.25 * ramp(t, ding, ding + 0.3))
        draw_phone(cv, 540, 960, 600, "paid" if t >= ding + 0.04 else "pending", t,
                   notif=ramp(t, ding, ding + 0.25), check=ramp(t, ding + 0.1, ding + 0.45))
        phone_grip(cv, 540, 960, 600, Light(amb=0.2, key=0.5, keycol=hexrgb("#c6d6ff"), keydir=(0, -1), led=0.0))
        vignette(cv, 0.8)
    elif t < 2.8:
        u = t - 1.15
        cv.clear(C("#050302"))
        warm = ramp(u, 0.3, 1.6)
        L = light_mix(Light(amb=0.1, ambcol=(0.8, 0.85, 1), key=1.0, keycol=hexrgb("#c6d6ff"), keydir=(0, 1), led=0),
                      Light(amb=0.45, key=1.0, keycol=Light.GOLD, keydir=(0, 0.6), led=0.6), warm)
        glow(cv, 540, 1900, 1200, "#ffc46b", 0.5 * warm)
        s = lerp(5.4, 5.8, u / 1.65)
        draw_kevin(cv, 540, 980 + 0.34 * 150 * s, s, L, look=(0, 0.3), pupil=1.15, tears=ramp(u, 0.1, 1.4),
                   sparkle=ramp(u, 0.2, 0.8), brow=-0.35, brow_raise=0.3, smile=lerp(0.1, 0.6, ramp(u, 0.6, 1.5)),
                   eye_glint="#fff0c8", legs=False)
        vignette(cv, 0.8)
    else:
        u = t - 2.8
        fall = ramp(u, 0.0, 0.55)
        L = light_mix(NIGHT_WARM, GOLDEN, ramp(u, 0.0, 1.5))
        cv.clear(C("#000000"))
        zoom = lerp(1.55, 1.7, smooth(u / 3.2)) + 0.05 * math.sin(clamp(u / 0.5) * math.pi)
        camera(cv, 300 + 40 * fall, 1250, zoom, rot=math.sin(u * 3) * 1.2)
        draw_room(cv, L, t=t, ring=0.3, show_desk=True)
        laugh = abs(math.sin(u * 13))
        kx, ky = lerp(330, 250, fall), lerp(1215, 1262, fall)
        draw_kevin(cv, kx, ky, 1.05, L, tilt=lerp(0, -24, fall),
                   happy_eyes=1.0 if fall > 0.4 else 0.0, mouth=0.45 + 0.4 * laugh if fall > 0.3 else 0.5,
                   smile=0.95, arms=("down", "up"), squash=0.03 * math.sin(u * 26), tears=0.4, blush=0.8)
        # téléphone brandi
        cv.save()
        hx, hy = kx + 175, ky - 95 + math.sin(u * 13) * 6
        cv.translate(hx, hy)
        cv.rotate(-18)
        cv.drawRoundRect(skia.Rect.MakeLTRB(-38, -78, 38, 78), 12, 12, paint(C("#1b1b1f")))
        cv.drawRoundRect(skia.Rect.MakeLTRB(-32, -72, 32, 72), 10, 10, paint(C("#22c55e")))
        text(cv, "+29,99", 0, 8, 19, "#ffffff", align="center")
        cv.restore()
        glow(cv, 300, 1150, 700, "#ffc46b", 0.35 * ramp(u, 0, 1.5))
        cv.resetMatrix()
        vignette(cv, 0.5)


def utils_ding():
    for s in config.SHOTS:
        if s["id"] == "12":
            return float(s.get("ding_at", 0.6))
    return 0.6


def p13a(cv, c):
    facecam(cv, c, MORNING, MORNING, daylight=0.85, ks=lerp(3.2, 3.35, c.t / c.T), mouth=c.mouth(), smile=0.5,
            brow=0.05, arms=("selfie", "down"), look=(0, 0.05), sway=0.6, blush=0.45)


def p13b(cv, c):
    lean = ramp(c.t, 0.0, 1.5)
    facecam(cv, c, MORNING, MORNING, daylight=0.85, ks=lerp(3.35, 3.65, lean), ky=lerp(1460, 1520, lean),
            mouth=c.mouth(), smile=0.55, brow=0.05, arms=("selfie", "down"), look=(0, 0.05), sway=0.6, blush=0.45)


SCENES = {"01": p01, "02": p02, "03": p03, "04": p04, "05": p05, "06": p06, "07": p07, "08": p08, "09": p09,
          "10": p10, "11": p11, "12": p12, "13a": p13a, "13b": p13b}
FACE_SPEAKING = {"02", "04", "06", "13a", "13b"}   # bouche animée par la voix


# =================================================================== RENDU
def render_shot(shot, work, out_path, preview_times=None):
    sid = shot["id"]
    D = float(shot["duration"])
    n = int(round(D * FPS))
    voice = make_voice(shot, work) if preview_times is None else None
    env = envelope(voice, n) if sid in FACE_SPEAKING else np.zeros(n)
    arr = np.zeros((H, W, 4), np.uint8)
    surface = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType)
    cv = surface.getCanvas()
    scene = SCENES[sid]

    if preview_times is not None:
        env = np.full(n, 0.5) if sid in FACE_SPEAKING else env
        frames = []
        for t in preview_times:
            cv.resetMatrix()
            scene(cv, Ctx(t, D, env, seed=sum(map(ord, sid)) % 7))
            frames.append(arr[:, :, :3].copy())
        return frames

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
           "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-"]
    wav = None
    if voice is not None:
        wav = os.path.join(work, "voice_%s.wav" % sid)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-",
                        "-c:a", "pcm_s16le", wav], input=voice.astype(np.float32).tobytes(), check=True)
        cmd += ["-i", wav]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p"]
    if wav:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", str(SR)]
    cmd += ["-t", "%.3f" % D, out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        cv.resetMatrix()
        scene(cv, Ctx(i / FPS, D, env, seed=sum(map(ord, sid)) % 7))
        proc.stdin.write(arr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg a échoué pour le plan %s" % sid)
