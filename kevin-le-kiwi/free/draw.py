# -*- coding: utf-8 -*-
"""
Moteur de dessin 2D (skia) de la version gratuite : Kévin, sa chambre,
le téléphone et le MacBook. Tout est vectoriel et anticrénelé.
"""
import math
import os
import random

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(os.path.dirname(HERE), "fonts")
W, H = 1080, 1920

_TF = {}


def font(size, kind="bold"):
    name = {"bold": "Inter-ExtraBold.otf", "italic": "Inter-SemiBoldItalic.otf"}[kind]
    if name not in _TF:
        _TF[name] = skia.Typeface.MakeFromFile(os.path.join(FONT_DIR, name))
    f = skia.Font(_TF[name], size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


# ------------------------------------------------------------------ maths
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ramp(t, a, b):
    """0 avant a, 1 après b, transition douce entre les deux."""
    if b <= a:
        return 1.0 if t >= a else 0.0
    return smooth((t - a) / (b - a))


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def mix(c1, c2, t):
    return tuple(lerp(a, b, t) for a, b in zip(c1, c2))


# ------------------------------------------------------------------ lumière
class Light:
    """Éclairage d'un plan. Les couleurs « matière » passent par .c() ;
    les sources (LED, écrans) sont émissives et ne sont pas assombries."""

    WARM = hexrgb("#ffc46b")
    GOLD = hexrgb("#ffb347")
    COLD = hexrgb("#6f95ff")
    SCREEN = hexrgb("#bcd2ff")

    def __init__(self, amb=0.35, ambcol=(1, 0.86, 0.7), key=0.6, keycol=WARM, keydir=(-0.6, -0.4),
                 led=1.0, ledcol=hexrgb("#ffc23d")):
        self.amb, self.ambcol, self.key, self.keycol = amb, ambcol, key, keycol
        self.keydir, self.led, self.ledcol = keydir, led, ledcol

    def mult(self):
        return tuple(min(1.35, self.amb * a + self.key * k) for a, k in zip(self.ambcol, self.keycol))

    def c(self, col, a=1.0):
        rgb = hexrgb(col) if isinstance(col, str) else col
        m = self.mult()
        return skia.Color4f(clamp(rgb[0] * m[0]), clamp(rgb[1] * m[1]), clamp(rgb[2] * m[2]), a)


def C(col, a=1.0):
    rgb = hexrgb(col) if isinstance(col, str) else col
    return skia.Color4f(clamp(rgb[0]), clamp(rgb[1]), clamp(rgb[2]), a)


def paint(color, **kw):
    p = skia.Paint(AntiAlias=True, Color4f=color) if isinstance(color, skia.Color4f) else skia.Paint(AntiAlias=True, Color=color)
    for k, v in kw.items():
        if k == "stroke":
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(v)
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
        elif k == "blur":
            if v > 0:
                p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, v))
        elif k == "blend":
            p.setBlendMode(v)
        elif k == "shader":
            p.setShader(v)
    return p


def radial(cx, cy, r, colors, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), max(r, 0.01), colors, pos)


def linear(x0, y0, x1, y1, colors, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], colors, pos)


def glow(cv, x, y, r, col, a):
    if a <= 0.001:
        return
    cv.drawCircle(x, y, r, paint(C(col), shader=radial(x, y, r, [C(col, a), C(col, a * 0.35), C(col, 0)], [0, 0.4, 1]),
                                 blend=skia.BlendMode.kScreen))


def oval(cx, cy, rx, ry):
    return skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)


def rrect(x, y, w, h, r):
    return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)


def text(cv, s, x, y, size, col, kind="bold", align="left", a=1.0):
    f = font(size, kind)
    w = f.measureText(s)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    cv.drawString(s, x, y, f, paint(col if isinstance(col, skia.Color4f) else C(col, a)))
    return w


def camera(cv, cx, cy, zoom, rot=0.0):
    cv.translate(W / 2, H / 2)
    if rot:
        cv.rotate(rot)
    cv.scale(zoom, zoom)
    cv.translate(-cx, -cy)


# =================================================================== KÉVIN
R = 150.0  # rayon du corps en unités locales


def _rng(seed):
    return random.Random(seed)


_fur_rng = _rng(42)
FUR = [(i / 420 * 2 * math.pi + _fur_rng.uniform(-0.01, 0.01), _fur_rng.uniform(0.018, 0.042),
        _fur_rng.uniform(-0.5, 0.5), _fur_rng.uniform(0.75, 1.15)) for i in range(420)]
_sp = _rng(9)
SPECKS = [(_sp.uniform(-1, 1), _sp.uniform(-1, 1), _sp.uniform(0.006, 0.014), _sp.uniform(0.6, 1.0)) for _ in range(260)]
_sd = _rng(3)
SEEDS = [(i / 20 * 2 * math.pi + _sd.uniform(-0.06, 0.06), _sd.uniform(0.9, 1.08)) for i in range(20)]

DEFAULT = dict(eye_open=1.0, look=(0.0, 0.0), pupil=1.0, brow=0.0, brow_raise=0.0, mouth=0.0, smile=0.4,
               tears=0.0, happy_eyes=0.0, sparkle=0.0, blush=0.35, arms=("down", "down"), arm_phase=0.0,
               squash=0.0, tilt=0.0, legs=True, eye_glint=None, hood_up=False)


def body_path():
    p = skia.Path()
    p.addOval(oval(0, 0, R, R * 1.06))
    return p


def draw_kevin(cv, x, y, scale, L, **kw):
    """Kévin centré en (x, y) (centre du corps), taille = scale × 300 px de large."""
    k = dict(DEFAULT, **kw)
    cv.save()
    cv.translate(x, y)
    cv.rotate(k["tilt"])
    sq = k["squash"]
    cv.scale(scale * (1 + sq * 0.5), scale * (1 - sq))

    # ombre portée
    cv.drawOval(oval(0, R * 1.12, R * 0.9, R * 0.12), paint(C("#000000", 0.45), blur=12))

    # jambes + baskets
    if k["legs"]:
        for sx in (-1, 1):
            cv.drawRoundRect(skia.Rect.MakeLTRB(sx * 0.42 * R - 0.11 * R, 0.85 * R, sx * 0.42 * R + 0.11 * R, 1.12 * R),
                             0.1 * R, 0.1 * R, paint(L.c("#4a2c16")))
            cv.drawRoundRect(skia.Rect.MakeLTRB(sx * 0.42 * R - 0.2 * R + sx * 0.05 * R, 1.06 * R,
                                                sx * 0.42 * R + 0.2 * R + sx * 0.05 * R, 1.2 * R),
                             0.08 * R, 0.08 * R, paint(L.c("#f1f1f1")))
            cv.drawRect(skia.Rect.MakeLTRB(sx * 0.42 * R - 0.2 * R + sx * 0.05 * R, 1.15 * R,
                                           sx * 0.42 * R + 0.2 * R + sx * 0.05 * R, 1.2 * R), paint(L.c("#bdbdbd")))

    # capuche (derrière)
    hood = skia.Path()
    hood.addOval(oval(0, 0.2 * R, R * 1.07, R * 0.86))
    cv.drawPath(hood, paint(L.c("#141416")))

    # bras arrière-plan éventuels : dessinés après pour la lisibilité
    body = body_path()
    # corps duveteux
    cv.drawPath(body, paint(L.c("#7a4d2a"), shader=radial(-0.25 * R, -0.45 * R, 1.6 * R,
                                                          [L.c("#9a6a3e"), L.c("#6e4424"), L.c("#3e2412")], [0, 0.6, 1])))
    # poils sur le bord
    for ang, ln, bend, shade in FUR:
        ex, ey = math.cos(ang) * R, math.sin(ang) * R * 1.06
        nx, ny = math.cos(ang), math.sin(ang)
        tx, ty = -ny, nx
        p = skia.Path()
        p.moveTo(ex - nx * 0.04 * R, ey - ny * 0.04 * R)
        p.quadTo(ex + nx * ln * R * 0.5 + tx * bend * ln * R, ey + ny * ln * R * 0.5 + ty * bend * ln * R,
                 ex + nx * ln * R + tx * bend * ln * R * 1.4, ey + ny * ln * R + ty * bend * ln * R * 1.4)
        col = mix(hexrgb("#7d5030"), hexrgb("#4a2a14"), (1 - shade) + (0.3 if ny > 0.2 else 0))
        cv.drawPath(p, paint(L.c(col, 0.85), stroke=0.016 * R))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for sx, sy, r, a in SPECKS:
        cv.drawCircle(sx * R, sy * R, r * R, paint(L.c("#2f1a0b", 0.5 * a)))
    cv.restore()

    _face(cv, L, k)
    _hoodie(cv, L, k)

    # lumière directionnelle (clé) + ombre opposée
    dx, dy = L.keydir
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    kc = L.keycol
    cv.drawRect(oval(0, 0, 1.2 * R, 1.2 * R),
                paint(C(kc), shader=radial(dx * 1.5 * R, dy * 1.5 * R, 2.1 * R, [C(kc, 0.55 * L.key), C(kc, 0)]),
                      blend=skia.BlendMode.kScreen))
    cv.drawRect(oval(0, 0, 1.2 * R, 1.2 * R),
                paint(C("#000000"), shader=radial(-dx * 1.7 * R, -dy * 1.7 * R, 2.0 * R,
                                                  [C("#000000", 0.45), C("#000000", 0)])))
    # liseré lumineux
    rim = skia.Path()
    rim.addOval(oval(0, 0, R, R * 1.06))
    cv.translate(-dx * 0.05 * R, -dy * 0.05 * R)
    cv.drawPath(rim, paint(C(kc, 0.55 * L.key), stroke=0.05 * R, blur=0.03 * R))
    cv.restore()

    _arms(cv, L, k)
    cv.restore()


def _face(cv, L, k):
    fcx, fcy = 0.0, -0.17 * R
    frx, fry = 0.74 * R, 0.66 * R
    # tranche de kiwi
    cv.drawOval(oval(fcx, fcy, frx + 0.035 * R, fry + 0.035 * R), paint(L.c("#d8efb0")))
    cv.drawOval(oval(fcx, fcy, frx, fry), paint(L.c("#7ccf2d"), shader=radial(fcx, fcy + 0.04 * R, frx * 1.05,
                                                                             [L.c("#c6f06e"), L.c("#86d531"), L.c("#4f9e1a")],
                                                                             [0, 0.55, 1])))
    # stries
    cv.save()
    cv.clipRect(oval(fcx, fcy, frx, fry))
    for i in range(36):
        a = i / 36 * 2 * math.pi
        cv.drawLine(fcx + math.cos(a) * 0.2 * R, fcy + 0.04 * R + math.sin(a) * 0.17 * R,
                    fcx + math.cos(a) * frx, fcy + math.sin(a) * fry, paint(L.c("#e4ffa8", 0.18), stroke=0.012 * R))
    cv.restore()
    # cœur crème
    ccy = fcy + 0.05 * R
    cv.drawOval(oval(fcx, ccy, 0.17 * R, 0.13 * R), paint(L.c("#f6f3cf"), blur=0.01 * R))
    # graines
    for a, d in SEEDS:
        sx = fcx + math.cos(a) * 0.27 * R * d
        sy = ccy + math.sin(a) * 0.21 * R * d
        if sy < fcy - 0.12 * R and abs(sx) > 0.12 * R:
            continue  # pas de graines sous les yeux
        cv.save()
        cv.translate(sx, sy)
        cv.rotate(math.degrees(a))
        cv.drawOval(oval(0, 0, 0.028 * R, 0.014 * R), paint(L.c("#1b120c")))
        cv.restore()
    # joues
    if k["blush"] > 0:
        for sx in (-1, 1):
            cv.drawCircle(sx * 0.48 * R, fcy + 0.17 * R, 0.1 * R, paint(C("#ff7f8a", 0.45 * k["blush"]), blur=0.05 * R))
    _eyes(cv, L, k, fcy)
    _mouth(cv, L, k, fcy)


def _eyes(cv, L, k, fcy):
    ey = fcy - 0.17 * R
    ex = 0.3 * R
    erx, ery = 0.2 * R, 0.245 * R
    lx, ly = k["look"]
    for sx in (-1, 1):
        cx = sx * ex
        if k["happy_eyes"] > 0.5:
            p = skia.Path()
            p.moveTo(cx - 0.15 * R, ey + 0.05 * R)
            p.quadTo(cx, ey - 0.15 * R, cx + 0.15 * R, ey + 0.05 * R)
            cv.drawPath(p, paint(L.c("#1d120a"), stroke=0.05 * R))
            continue
        # contour + blanc
        cv.drawOval(oval(cx, ey, erx + 0.012 * R, ery + 0.012 * R), paint(L.c("#2a4a18")))
        cv.drawOval(oval(cx, ey, erx, ery), paint(L.c("#ffffff"), shader=radial(cx - 0.05 * R, ey - 0.08 * R, ery * 1.4,
                                                                             [L.c("#ffffff"), L.c("#dfe6ee")])))
        cv.save()
        cv.clipRRect(skia.RRect.MakeOval(oval(cx, ey, erx, ery)), doAntiAlias=True)
        ix, iy = cx + lx * 0.07 * R, ey + ly * 0.09 * R + 0.02 * R
        cv.drawCircle(ix, iy, 0.14 * R, paint(L.c("#5a3418"), shader=radial(ix, iy + 0.04 * R, 0.14 * R,
                                                                             [L.c("#8a5a2c"), L.c("#3a1f0c")])))
        cv.drawCircle(ix, iy, 0.075 * R * k["pupil"], paint(C("#050302")))
        # reflets
        cv.drawCircle(ix - 0.05 * R, iy - 0.06 * R, 0.045 * R, paint(C("#ffffff", 0.95)))
        cv.drawCircle(ix + 0.05 * R, iy + 0.05 * R, 0.02 * R, paint(C("#ffffff", 0.8)))
        if k["eye_glint"]:
            gc = k["eye_glint"]
            cv.drawRoundRect(skia.Rect.MakeXYWH(ix + 0.01 * R, iy - 0.005 * R, 0.035 * R, 0.05 * R), 0.01 * R, 0.01 * R,
                             paint(C(gc, 0.55)))
        if k["sparkle"] > 0:
            s = k["sparkle"]
            cv.drawCircle(ix + 0.06 * R, iy - 0.08 * R, 0.03 * R * s, paint(C("#ffffff", s)))
        # larmes (pellicule brillante en bas de l'œil)
        if k["tears"] > 0:
            t = k["tears"]
            cv.drawOval(oval(cx, ey + ery - 0.02 * R, erx, 0.09 * R * t + 0.01 * R),
                        paint(C("#bfe6ff", 0.55 * t)))
            cv.drawOval(oval(cx - 0.04 * R, ey + ery - 0.06 * R * t, 0.08 * R, 0.02 * R),
                        paint(C("#ffffff", 0.8 * t)))
        # paupière
        eo = clamp(k["eye_open"])
        if eo < 0.999:
            lid_h = (1 - eo) * 2 * ery
            cv.drawRect(skia.Rect.MakeLTRB(cx - erx - 2, ey - ery - 2, cx + erx + 2, ey - ery + lid_h),
                        paint(L.c("#6fbf28")))
            cv.drawLine(cx - erx, ey - ery + lid_h, cx + erx, ey - ery + lid_h, paint(L.c("#2b4a16"), stroke=0.025 * R))
        cv.restore()
        if k["tears"] > 0.65:
            t = (k["tears"] - 0.65) / 0.35
            p = skia.Path()
            p.moveTo(cx + sx * 0.08 * R, ey + ery)
            p.quadTo(cx + sx * 0.11 * R, ey + ery + 0.12 * R * t, cx + sx * 0.1 * R, ey + ery + 0.2 * R * t)
            cv.drawPath(p, paint(C("#cdefff", 0.8), stroke=0.035 * R))
        # sourcils
        b, br = k["brow"], k["brow_raise"]
        by = ey - ery - 0.09 * R - br * 0.07 * R
        inner = by + b * 0.05 * R * 1.0
        outer = by - b * 0.03 * R
        p = skia.Path()
        p.moveTo(cx + sx * -0.02 * R - sx * 0.12 * R * -1 * 0, inner)
        p.moveTo(cx - sx * 0.14 * R, inner)
        p.quadTo(cx, min(inner, outer) - 0.04 * R, cx + sx * 0.15 * R, outer)
        cv.drawPath(p, paint(L.c("#2a3a14"), stroke=0.045 * R))


def _mouth(cv, L, k, fcy):
    my = fcy + 0.43 * R
    mo = clamp(k["mouth"])
    sm = k["smile"]
    w = 0.2 * R + 0.04 * R * max(0, sm)
    if mo < 0.05:
        p = skia.Path()
        p.moveTo(-w, my - sm * 0.05 * R)
        p.quadTo(0, my + sm * 0.09 * R, w, my - sm * 0.05 * R)
        cv.drawPath(p, paint(L.c("#2b1408"), stroke=0.035 * R))
        return
    h = 0.03 * R + mo * 0.17 * R
    p = skia.Path()
    p.moveTo(-w, my - sm * 0.04 * R)
    p.quadTo(0, my - 0.03 * R, w, my - sm * 0.04 * R)
    p.quadTo(w * 0.7, my + h, 0, my + h + sm * 0.04 * R)
    p.quadTo(-w * 0.7, my + h, -w, my - sm * 0.04 * R)
    p.close()
    cv.drawPath(p, paint(L.c("#3a0f0a")))
    cv.save()
    cv.clipPath(p, doAntiAlias=True)
    cv.drawOval(oval(0, my + h + 0.01 * R, w * 0.6, h * 0.45), paint(L.c("#e0606a")))
    if mo > 0.35:
        cv.drawRect(skia.Rect.MakeLTRB(-w, my - 0.06 * R, w, my + 0.012 * R), paint(L.c("#fbfbf6")))
    cv.restore()
    cv.drawPath(p, paint(L.c("#2b1408"), stroke=0.02 * R))


def _hoodie(cv, L, k):
    body = body_path()
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    top = 0.47 * R
    hp = skia.Path()
    hp.moveTo(-1.2 * R, top - 0.05 * R)
    hp.quadTo(0, top + 0.12 * R, 1.2 * R, top - 0.05 * R)
    hp.lineTo(1.2 * R, 1.3 * R)
    hp.lineTo(-1.2 * R, 1.3 * R)
    hp.close()
    cv.drawPath(hp, paint(L.c("#1a1a1e"), shader=linear(0, top, 0, 1.1 * R, [L.c("#2a2a30"), L.c("#0c0c0f")])))
    # poche kangourou
    pk = skia.Path()
    pk.moveTo(-0.45 * R, 0.86 * R)
    pk.lineTo(-0.32 * R, 0.7 * R)
    pk.lineTo(0.32 * R, 0.7 * R)
    pk.lineTo(0.45 * R, 0.86 * R)
    cv.drawPath(pk, paint(L.c("#000000", 0.6), stroke=0.018 * R))
    cv.restore()
    # col
    col = skia.Path()
    col.moveTo(-0.62 * R, top - 0.02 * R)
    col.quadTo(0, top + 0.16 * R, 0.62 * R, top - 0.02 * R)
    cv.drawPath(col, paint(L.c("#2e2e35"), stroke=0.07 * R))
    # cordons
    for sx in (-1, 1):
        cv.drawLine(sx * 0.17 * R, top + 0.07 * R, sx * 0.2 * R, top + 0.4 * R, paint(L.c("#e8e8e8"), stroke=0.025 * R))
        cv.drawRoundRect(skia.Rect.MakeLTRB(sx * 0.2 * R - 0.02 * R, top + 0.39 * R, sx * 0.2 * R + 0.02 * R, top + 0.47 * R),
                         0.01 * R, 0.01 * R, paint(L.c("#c0c0c0")))
    # chaîne dorée
    n = 17
    for i in range(n):
        u = i / (n - 1)
        x = lerp(-0.4 * R, 0.4 * R, u)
        y = top + 0.06 * R + math.sin(u * math.pi) * 0.13 * R
        cv.drawOval(oval(x, y, 0.028 * R, 0.02 * R), paint(C(mix(hexrgb("#c8962a"), hexrgb("#ffd56a"), 0.5)), stroke=0.012 * R))
    pend = top + 0.21 * R
    cv.drawCircle(0, pend + 0.03 * R, 0.045 * R, paint(C("#e9b84a")))
    cv.drawCircle(-0.012 * R, pend + 0.018 * R, 0.014 * R, paint(C("#fff4c4", 0.9)))
    glow(cv, 0, pend, 0.12 * R, "#ffd56a", 0.25 * (0.4 + L.key))


ARM_POSES = {
    "down": (0.98, 0.72),
    "wave": None,
    "hips": (1.05, 0.62),
    "up": (1.15, -0.55),
    "typing": (0.55, 0.95),
    "phone": (0.3, 0.5),
    "selfie": (1.25, 0.95),
    "gesture": None,
    "point": (0.75, 0.25),
    "cheer": (1.0, -0.95),
}


def _arms(cv, L, k):
    for side, pose in zip((-1, 1), k["arms"]):
        if pose is None or pose == "hidden":
            continue
        sx, sy = side * 0.86 * R, 0.5 * R
        ph = k["arm_phase"]
        if pose == "wave":
            hx, hy = side * 1.18 * R, -0.35 * R + math.sin(ph * 2 * math.pi) * 0.12 * R
        elif pose == "gesture":
            hx = side * (0.95 + 0.18 * math.sin(ph * 2 * math.pi + side)) * R
            hy = (0.15 + 0.25 * math.sin(ph * 2 * math.pi * 1.3 + side * 1.7)) * R
        else:
            px, py = ARM_POSES[pose]
            hx, hy = side * px * R, py * R
        p = skia.Path()
        p.moveTo(sx, sy)
        p.quadTo(lerp(sx, hx, 0.5) + side * 0.12 * R, lerp(sy, hy, 0.5) + 0.05 * R, hx, hy)
        cv.drawPath(p, paint(L.c("#1d1d22"), stroke=0.2 * R))
        cv.drawPath(p, paint(L.c("#34343c", 0.6), stroke=0.06 * R))
        cv.drawCircle(hx, hy, 0.12 * R, paint(L.c("#7a4d2a"), shader=radial(hx - 0.04 * R, hy - 0.04 * R, 0.16 * R,
                                                                          [L.c("#a06e40"), L.c("#5a361a")])))


def kevin_back(cv, x, y, scale, L, rim_col="#9fc4ff", rim=0.6):
    """Kévin de dos (plan par-dessus l'épaule)."""
    cv.save()
    cv.translate(x, y)
    cv.scale(scale, scale)
    body = body_path()
    cv.drawPath(body, paint(L.c("#5a3a20"), shader=radial(0.3 * R, -0.5 * R, 1.6 * R, [L.c("#7d5030"), L.c("#2c180a")])))
    for ang, ln, bend, shade in FUR:
        ex, ey = math.cos(ang) * R, math.sin(ang) * R * 1.06
        cv.drawLine(ex, ey, ex + math.cos(ang) * ln * R, ey + math.sin(ang) * ln * R,
                    paint(L.c(mix(hexrgb("#6b4428"), hexrgb("#2c180a"), 1 - shade)), stroke=0.022 * R))
    # sweat à capuche (bas du dos) + capuche baissée
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    hp = skia.Path()
    hp.moveTo(-1.2 * R, 0.25 * R)
    hp.quadTo(0, 0.05 * R, 1.2 * R, 0.25 * R)
    hp.lineTo(1.2 * R, 1.3 * R)
    hp.lineTo(-1.2 * R, 1.3 * R)
    hp.close()
    cv.drawPath(hp, paint(L.c("#141418"), shader=linear(0, 0.1 * R, 0, 1.1 * R, [L.c("#26262c"), L.c("#08080a")])))
    hood = skia.Path()
    hood.moveTo(-0.55 * R, 0.17 * R)
    hood.cubicTo(-0.5 * R, 0.75 * R, 0.5 * R, 0.75 * R, 0.55 * R, 0.17 * R)
    cv.drawPath(hood, paint(L.c("#2c2c33"), stroke=0.06 * R))
    cv.drawPath(hood, paint(L.c("#000000", 0.5), stroke=0.02 * R))
    cv.restore()
    rimp = skia.Path()
    rimp.addOval(oval(0, 0, R, R * 1.06))
    cv.drawPath(rimp, paint(C(rim_col, rim), stroke=0.05 * R, blur=0.04 * R))
    cv.restore()


# =================================================================== CHAMBRE
_star = _rng(11)
STARS = [(_star.uniform(0, 1), _star.uniform(0, 1), _star.uniform(1, 2.6), _star.uniform(0, 6.28)) for _ in range(40)]


def draw_room(cv, L, t=0.0, daylight=0.0, laptop_open=1.0, laptop_glow=None, ring=0.8, note_ray=0.0,
              kevin=None, show_desk=True, mug_steam=True):
    """Chambre complète en coordonnées monde (1080×1920). kevin = dict pour draw_kevin (assis au bureau)."""
    # mur
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(L.c("#2a1d13"), shader=linear(0, 0, 0, 1500,
                                                                             [L.c("#3a2a1c"), L.c("#24180f"), L.c("#1a120b")])))
    # LED (bandeau sous le plafond)
    led = L.led
    if led > 0:
        lc = L.ledcol
        cv.drawRect(skia.Rect.MakeLTRB(0, 120, W, 820), paint(C(lc), shader=linear(0, 120, 0, 820, [C(lc, 0.28 * led), C(lc, 0)]),
                                                             blend=skia.BlendMode.kScreen))
        cv.drawLine(-10, 122, W + 10, 122, paint(C(lc, 0.9 * led), stroke=26, blur=24))
        cv.drawLine(-10, 122, W + 10, 122, paint(C(mix(lc, (1, 1, 1), 0.6), led), stroke=7))
        # LED derrière le bureau
        cv.drawLine(380, 1190, W + 10, 1190, paint(C(lc, 0.55 * led), stroke=30, blur=30))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, 112), paint(L.c("#120c07")))

    # fenêtre
    wx0, wy0, wx1, wy1 = 70, 330, 420, 800
    sky_top = mix(hexrgb("#050a1c"), hexrgb("#7fb6e8"), daylight)
    sky_bot = mix(hexrgb("#17244a"), hexrgb("#ffd59a"), daylight)
    cv.drawRect(skia.Rect.MakeLTRB(wx0 - 22, wy0 - 22, wx1 + 22, wy1 + 22), paint(L.c("#4a3220")))
    cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), paint(C(sky_top), shader=linear(0, wy0, 0, wy1, [C(sky_top), C(sky_bot)])))
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1))
    if daylight < 1:
        for sx, sy, r, ph in STARS:
            a = (1 - daylight) * (0.5 + 0.5 * math.sin(t * 2 + ph))
            cv.drawCircle(lerp(wx0, wx1, sx), lerp(wy0, wy1 - 150, sy), r, paint(C("#ffffff", a)))
        cv.drawCircle(330, 420, 34, paint(C("#f4f1dc", 1 - daylight)))
        glow(cv, 330, 420, 110, "#cfd8ff", 0.35 * (1 - daylight))
    if daylight > 0:
        glow(cv, 150, 480, 240, "#fff1c2", 0.8 * daylight)
    # immeubles au loin
    for i, (bx, bh) in enumerate([(70, 160), (140, 230), (215, 130), (270, 260), (350, 190)]):
        cv.drawRect(skia.Rect.MakeLTRB(bx, wy1 - bh, bx + 66, wy1), paint(C(mix(hexrgb("#0b1022"), hexrgb("#9cb0c8"), daylight))))
        if daylight < 0.6:
            for j in range(3):
                if (i + j) % 2 == 0:
                    cv.drawRect(skia.Rect.MakeXYWH(bx + 12 + j * 16, wy1 - bh + 30 + j * 40, 9, 12),
                                paint(C("#ffd27a", 0.8 * (1 - daylight))))
    cv.restore()
    cv.drawLine((wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, paint(L.c("#4a3220"), stroke=14))
    cv.drawLine(wx0, (wy0 + wy1) / 2, wx1, (wy0 + wy1) / 2, paint(L.c("#4a3220"), stroke=14))
    if daylight > 0:   # rai de soleil
        beam = skia.Path()
        beam.moveTo(wx0, wy0)
        beam.lineTo(wx1, wy0)
        beam.lineTo(900, 1560)
        beam.lineTo(380, 1560)
        beam.close()
        cv.drawPath(beam, paint(C("#ffe3a8"), shader=linear(0, wy0, 0, 1560, [C("#ffe3a8", 0.22 * daylight), C("#ffe3a8", 0)]),
                                blend=skia.BlendMode.kScreen))

    # post-it
    draw_note(cv, 800, 560, 1.0, L, note_ray)

    # lit (gauche)
    cv.drawRoundRect(skia.Rect.MakeLTRB(-40, 1290, 400, 1370), 26, 26, paint(L.c("#d7d2c8")))      # oreiller/matelas
    cv.drawRoundRect(skia.Rect.MakeLTRB(-60, 1340, 420, 1560), 30, 30, paint(L.c("#33415e"),
                                                                             shader=linear(0, 1340, 0, 1560, [L.c("#45577c"), L.c("#1f2840")])))
    for i in range(4):
        p = skia.Path()
        p.moveTo(-40, 1380 + i * 42)
        p.quadTo(180, 1360 + i * 42 + (i % 2) * 20, 410, 1390 + i * 40)
        cv.drawPath(p, paint(L.c("#1a2238", 0.6), stroke=5))
    cv.drawRoundRect(skia.Rect.MakeLTRB(-60, 1550, 420, 1600), 10, 10, paint(L.c("#2a1c12")))

    # ring light (droite)
    rx, ry = 975, 900
    cv.drawLine(rx, ry + 110, rx, 1700, paint(L.c("#222226"), stroke=10))
    cv.drawLine(rx, 1700, rx - 70, 1760, paint(L.c("#222226"), stroke=8))
    cv.drawLine(rx, 1700, rx + 70, 1760, paint(L.c("#222226"), stroke=8))
    cv.drawCircle(rx, ry, 100, paint(L.c("#333338"), stroke=26))
    if ring > 0:
        cv.drawCircle(rx, ry, 100, paint(C("#fff6e6", 0.8 * ring), stroke=30, blur=22))
        cv.drawCircle(rx, ry, 100, paint(C("#fffaf0", ring), stroke=14))

    # sol
    cv.drawRect(skia.Rect.MakeLTRB(0, 1560, W, H), paint(L.c("#2b1b10"), shader=linear(0, 1560, 0, H, [L.c("#3a2616"), L.c("#140c06")])))
    for i in range(7):
        cv.drawLine(0, 1600 + i * 52 + i * i * 3, W, 1600 + i * 52 + i * i * 3, paint(L.c("#000000", 0.35), stroke=3))

    if kevin is not None:
        kv = dict(kevin)
        kx, ky, ks = kv.pop("x", 680), kv.pop("y", 1120), kv.pop("scale", 0.8)
        draw_kevin(cv, kx, ky, ks, L, **kv)

    if show_desk:
        # bureau
        cv.drawRect(skia.Rect.MakeLTRB(420, 1340, W + 10, 1660), paint(L.c("#2a1a0e")))
        cv.drawRect(skia.Rect.MakeLTRB(400, 1300, W + 20, 1345), paint(L.c("#6b4527"), shader=linear(0, 1300, 0, 1345,
                                                                                                     [L.c("#8a5c34"), L.c("#5a381c")])))
        cv.drawLine(400, 1301, W + 20, 1301, paint(L.c("#b38152", 0.8), stroke=3))
        # mug
        draw_mug(cv, 975, 1255, 0.8, L, t, mug_steam)
        # MacBook de dos
        draw_laptop_back(cv, 690, 1300, 1.0, L, laptop_open, laptop_glow)


def draw_note(cv, x, y, s, L, ray=0.0, rot=-5):
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    cv.rotate(rot)
    cv.drawRect(skia.Rect.MakeLTRB(-100, -92, 106, 112), paint(C("#000000", 0.5), blur=10))
    lit = 1 + 1.4 * ray
    base = hexrgb("#ffdf5e")
    m = L.mult()
    col = tuple(clamp(base[i] * m[i] * lit + ray * 0.25) for i in range(3))
    cv.drawRect(skia.Rect.MakeLTRB(-104, -100, 104, 104), paint(C(col)))
    cv.drawRect(skia.Rect.MakeLTRB(-104, -100, 104, -70), paint(C(tuple(c * 0.88 for c in col))))
    ink = C("#1c1a3a", 0.92)
    text(cv, "Discipline", 0, -12, 40, ink, kind="italic", align="center")
    text(cv, ">", 0, 34, 40, ink, kind="bold", align="center")
    text(cv, "Motivation", 0, 80, 40, ink, kind="italic", align="center")
    cv.restore()
    if ray > 0:
        glow(cv, x, y, 230 * s, "#fff2c0", 0.45 * ray)


def draw_mug(cv, x, y, s, L, t, steam=True):
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    cv.drawRoundRect(skia.Rect.MakeLTRB(-45, -55, 45, 50), 14, 14, paint(L.c("#e9e3d6")))
    cv.drawCircle(52, -5, 24, paint(L.c("#e9e3d6"), stroke=12))
    cv.drawOval(oval(0, -55, 45, 10), paint(L.c("#3b2414")))
    cv.restore()
    if steam:
        for i in range(3):
            p = skia.Path()
            x0 = x - 20 * s + i * 20 * s
            p.moveTo(x0, y - 60 * s)
            for j in range(1, 7):
                yy = y - 60 * s - j * 22 * s
                p.lineTo(x0 + math.sin(t * 2.5 + j * 0.9 + i * 2) * 10 * s, yy)
            cv.drawPath(p, paint(C("#ffffff", 0.18), stroke=7 * s, blur=4 * s))


def draw_laptop_back(cv, x, y, s, L, open_=1.0, glow_col=None):
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    cv.drawRoundRect(skia.Rect.MakeLTRB(-150, -6, 150, 6), 4, 4, paint(L.c("#8d939b")))
    if open_ > 0.02:
        h = 125 * open_
        cv.drawRoundRect(skia.Rect.MakeLTRB(-145, -h, 145, -2), 10, 10, paint(L.c("#a3a9b1"), shader=linear(0, -h, 0, 0,
                                                                                                         [L.c("#b7bdc5"), L.c("#7b8189")])))
        cv.drawCircle(0, -h / 2, 13 * open_, paint(C("#ffffff", 0.35 * open_)))
        if glow_col:
            cv.drawRoundRect(skia.Rect.MakeLTRB(-150, -h - 4, 150, -2), 10, 10, paint(C(glow_col, 0.6 * open_), stroke=6, blur=10))
    cv.restore()


# =================================================================== TÉLÉPHONE
def draw_phone(cv, cx, cy, w, screen, t=0.0, L=None, **st):
    """Téléphone vu de face ; screen = nom de l'écran ; st = paramètres de l'écran."""
    h = w * 2.05
    x, y = cx - w / 2, cy - h / 2
    cv.drawRRect(rrect(x - 4, y - 4, w + 8, h + 8, w * 0.16), paint(C("#000000", 0.6), blur=30))
    cv.drawRRect(rrect(x, y, w, h, w * 0.15), paint(C("#1b1b1f")))
    cv.drawRRect(rrect(x + 2, y + 2, w - 4, h - 4, w * 0.145), paint(C("#5b5b63"), stroke=3))
    m = w * 0.045
    sx, sy, sw, sh = x + m, y + m, w - 2 * m, h - 2 * m
    cv.save()
    cv.clipRRect(rrect(sx, sy, sw, sh, w * 0.11), doAntiAlias=True)
    SCREENS[screen](cv, sx, sy, sw, sh, t, **st)
    # encoche
    cv.drawRRect(rrect(sx + sw * 0.36, sy + sh * 0.018, sw * 0.28, sh * 0.032, sh * 0.016), paint(C("#000000")))
    # reflet de verre
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#ffffff"), shader=linear(sx, sy, sx + sw, sy + sh * 0.6,
                                                                                    [C("#ffffff", 0.07), C("#ffffff", 0)])))
    cv.restore()
    return (sx, sy, sw, sh)


def _status(cv, sx, sy, sw, sh, clock="14:32", dark=True):
    col = "#ffffff" if dark else "#111111"
    text(cv, clock, sx + sw * 0.1, sy + sh * 0.042, sw * 0.055, col)
    for i in range(3):
        cv.drawRoundRect(skia.Rect.MakeXYWH(sx + sw * (0.76 + i * 0.035), sy + sh * (0.03 - i * 0.004), sw * 0.022, sh * (0.012 + i * 0.004)),
                         2, 2, paint(C(col)))
    cv.drawRoundRect(skia.Rect.MakeXYWH(sx + sw * 0.87, sy + sh * 0.024, sw * 0.07, sh * 0.02), 4, 4, paint(C(col), stroke=2))


def _banner(cv, sx, sy, sw, sh, title, body, appear, icon_col="#34c759", icon_txt="", amount=None):
    if appear <= 0:
        return
    by = sy + sh * lerp(-0.14, 0.06, smooth(appear))
    bw, bh = sw * 0.92, sh * 0.105
    bx = sx + (sw - bw) / 2
    cv.drawRRect(rrect(bx, by, bw, bh, bh * 0.28), paint(C("#000000", 0.45), blur=12))
    cv.drawRRect(rrect(bx, by, bw, bh, bh * 0.28), paint(C("#2c2c31", 0.97)))
    ic = bh * 0.52
    cv.drawRRect(rrect(bx + bh * 0.22, by + (bh - ic) / 2, ic, ic, ic * 0.25), paint(C(icon_col)))
    if icon_txt:
        text(cv, icon_txt, bx + bh * 0.22 + ic / 2, by + bh / 2 + ic * 0.2, ic * 0.55, "#ffffff", align="center")
    tx = bx + bh * 0.22 + ic + bh * 0.2
    text(cv, title, tx, by + bh * 0.42, bh * 0.22, "#ffffff")
    text(cv, body, tx, by + bh * 0.75, bh * 0.2, "#d9d9de", kind="italic")
    if amount:
        text(cv, amount, bx + bw - bh * 0.25, by + bh * 0.6, bh * 0.3, "#4ade80", align="right")


def scr_dark(cv, sx, sy, sw, sh, t, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#050506")))


def scr_lock(cv, sx, sy, sw, sh, t, clock="02:07", notif=0.0, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#0a0f22"), shader=linear(sx, sy, sx, sy + sh,
                                                                                   [C("#1a2350"), C("#05060f")])))
    text(cv, clock, sx + sw / 2, sy + sh * 0.27, sw * 0.24, "#ffffff", align="center")
    text(cv, "mardi 27", sx + sw / 2, sy + sh * 0.15, sw * 0.06, "#c9d1ff", kind="italic", align="center")
    if notif > 0:
        _dm_card(cv, sx, sy + sh * 0.36, sw, sh, notif)


def _dm_card(cv, sx, y, sw, sh, a):
    bw, bh = sw * 0.9, sh * 0.13
    bx = sx + (sw - bw) / 2
    y = y + (1 - smooth(a)) * sh * 0.05
    cv.drawRRect(rrect(bx, y, bw, bh, bh * 0.22), paint(C("#ffffff", 0.16 * a + 0.04)))
    ic = bh * 0.42
    cv.drawRRect(rrect(bx + bh * 0.15, y + bh * 0.14, ic, ic, ic * 0.3), paint(C("#d63fa3", a)))
    text(cv, "Message de @lucas.mrr", bx + bh * 0.15 + ic + 14, y + bh * 0.36, bh * 0.16, C("#ffffff", a))
    text(cv, "Salut, ton pack est", bx + bh * 0.15, y + bh * 0.68, bh * 0.19, C("#ffffff", a))
    text(cv, "encore dispo ?", bx + bh * 0.15, y + bh * 0.9, bh * 0.19, C("#ffffff", a))


def scr_stats(cv, sx, sy, sw, sh, t, notif=0.0, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#0e0f14")))
    _status(cv, sx, sy, sw, sh, "19:48")
    text(cv, "Statistiques", sx + sw * 0.08, sy + sh * 0.12, sw * 0.075, "#ffffff")
    # carte vidéo
    cy = sy + sh * 0.16
    cv.drawRRect(rrect(sx + sw * 0.06, cy, sw * 0.88, sh * 0.22, 18), paint(C("#1b1d26")))
    cv.drawRRect(rrect(sx + sw * 0.1, cy + sh * 0.025, sw * 0.26, sh * 0.17, 12), paint(C("#3a2a16"),
                                                                                     shader=linear(0, cy, 0, cy + sh * 0.2,
                                                                                                   [C("#7a5a20"), C("#2a1a0a")])))
    text(cv, "Ma 1re vidéo", sx + sw * 0.42, cy + sh * 0.07, sw * 0.055, "#ffffff")
    text(cv, "publiée il y a 6 jours", sx + sw * 0.42, cy + sh * 0.11, sw * 0.04, "#8a8fa3", kind="italic")
    # gros chiffres
    text(cv, "23 vues", sx + sw / 2, sy + sh * 0.52, sw * 0.16, "#ffffff", align="center")
    text(cv, "0 vente", sx + sw / 2, sy + sh * 0.6, sw * 0.08, "#ff6b6b", align="center")
    # courbe plate
    gy = sy + sh * 0.78
    p = skia.Path()
    p.moveTo(sx + sw * 0.1, gy)
    for i in range(1, 11):
        p.lineTo(sx + sw * (0.1 + i * 0.08), gy - (6 if i in (2, 3) else 2) * (1 + (i % 3)))
    cv.drawPath(p, paint(C("#5b8cff"), stroke=5))
    cv.drawLine(sx + sw * 0.1, gy + 12, sx + sw * 0.9, gy + 12, paint(C("#2a2d3a"), stroke=2))
    _banner(cv, sx, sy, sw, sh, "Maman", "Tu fais quoi de tes journées ?", notif, icon_col="#34c759", icon_txt="M")


def scr_dm(cv, sx, sy, sw, sh, t, reply=0.0, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#000000")))
    _status(cv, sx, sy, sw, sh, "02:07")
    cv.drawCircle(sx + sw * 0.15, sy + sh * 0.1, sw * 0.06, paint(C("#d63fa3")))
    text(cv, "lucas.mrr", sx + sw * 0.25, sy + sh * 0.11, sw * 0.055, "#ffffff")
    bw = sw * 0.72
    by = sy + sh * 0.2
    cv.drawRRect(rrect(sx + sw * 0.05, by, bw, sh * 0.1, 28), paint(C("#262628")))
    text(cv, "Salut, ton pack est", sx + sw * 0.09, by + sh * 0.042, sw * 0.055, "#ffffff")
    text(cv, "encore dispo ?", sx + sw * 0.09, by + sh * 0.08, sw * 0.055, "#ffffff")
    if reply > 0:
        msg = "Oui ! Il est dispo. Je t'explique tout ce qu'il y a dedans :"
        n = int(len(msg) * clamp(reply))
        shown = msg[:n]
        lines, cur = [], ""
        for word in shown.split(" "):
            if len(cur + " " + word) > 22:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        lines.append(cur)
        bh = sh * (0.04 + 0.038 * len(lines))
        rx = sx + sw * 0.23
        ry = sy + sh * 0.36
        cv.drawRRect(rrect(rx, ry, sw * 0.72, bh, 28), paint(C("#3d5afe")))
        for i, ln in enumerate(lines):
            text(cv, ln, rx + sw * 0.04, ry + sh * 0.045 + i * sh * 0.038, sw * 0.05, "#ffffff")
    # clavier
    ky = sy + sh * 0.68
    cv.drawRect(skia.Rect.MakeLTRB(sx, ky, sx + sw, sy + sh), paint(C("#1c1c1e")))
    for r in range(3):
        for c in range(10 - r):
            kx = sx + sw * (0.03 + r * 0.045 + c * 0.095)
            hl = reply > 0 and (int(t * 14) % 23) == (r * 10 + c) % 23
            cv.drawRRect(rrect(kx, ky + sh * (0.03 + r * 0.075), sw * 0.08, sh * 0.06, 8),
                         paint(C("#6b6b70" if hl else "#3a3a3c")))


def scr_pending(cv, sx, sy, sw, sh, t, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#0c0d12")))
    _status(cv, sx, sy, sw, sh, "02:19")
    text(cv, "Commande #0001", sx + sw / 2, sy + sh * 0.2, sw * 0.06, "#8a8fa3", align="center")
    text(cv, "Pack MRR", sx + sw / 2, sy + sh * 0.27, sw * 0.08, "#ffffff", align="center")
    cxs, cys, r = sx + sw / 2, sy + sh * 0.45, sw * 0.14
    cv.drawCircle(cxs, cys, r, paint(C("#2a2d3a"), stroke=sw * 0.025))
    arc = skia.Path()
    arc.addArc(oval(cxs, cys, r, r), (t * 220) % 360, 90)
    cv.drawPath(arc, paint(C("#ffc23d"), stroke=sw * 0.025))
    text(cv, "Paiement en attente…", sx + sw / 2, sy + sh * 0.62, sw * 0.07, "#ffffff", align="center")
    text(cv, "29,99 €", sx + sw / 2, sy + sh * 0.69, sw * 0.06, "#8a8fa3", align="center")


def scr_paid(cv, sx, sy, sw, sh, t, notif=1.0, check=1.0, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#0c0d12")))
    _status(cv, sx, sy, sw, sh, "02:21")
    cxs, cys, r = sx + sw / 2, sy + sh * 0.42, sw * 0.17
    a = smooth(check)
    cv.drawCircle(cxs, cys, r * (0.6 + 0.4 * a), paint(C("#22c55e", a)))
    glow(cv, cxs, cys, r * 2.2, "#4ade80", 0.35 * a)
    p = skia.Path()
    p.moveTo(cxs - r * 0.42, cys)
    p.lineTo(cxs - r * 0.1, cys + r * 0.3)
    p.lineTo(cxs + r * 0.45, cys - r * 0.3)
    cv.drawPath(p, paint(C("#ffffff", a), stroke=sw * 0.03))
    text(cv, "+29,99 €", sx + sw / 2, sy + sh * 0.66, sw * 0.16, C("#4ade80", a), align="center")
    text(cv, "Paiement reçu", sx + sw / 2, sy + sh * 0.72, sw * 0.06, C("#ffffff", a), align="center")
    _banner(cv, sx, sy, sw, sh, "Paiement reçu", "Pack MRR", notif, icon_col="#22c55e", icon_txt="€", amount="+29,99 €")


def scr_publish(cv, sx, sy, sw, sh, t, press=0.0, done=0.0, **_):
    cv.drawRect(skia.Rect.MakeXYWH(sx, sy, sw, sh), paint(C("#0e0f14")))
    _status(cv, sx, sy, sw, sh, "18:02")
    text(cv, "Nouvelle publication", sx + sw / 2, sy + sh * 0.1, sw * 0.06, "#ffffff", align="center")
    cv.drawRRect(rrect(sx + sw * 0.2, sy + sh * 0.15, sw * 0.6, sh * 0.42, 24),
                 paint(C("#3a2a16"), shader=linear(0, sy + sh * 0.15, 0, sy + sh * 0.57, [C("#8a6424"), C("#1c1208")])))
    cv.drawCircle(sx + sw / 2, sy + sh * 0.36, sw * 0.08, paint(C("#ffffff", 0.85)))
    tri = skia.Path()
    tri.moveTo(sx + sw * 0.48, sy + sh * 0.34)
    tri.lineTo(sx + sw * 0.48, sy + sh * 0.38)
    tri.lineTo(sx + sw * 0.535, sy + sh * 0.36)
    tri.close()
    cv.drawPath(tri, paint(C("#1c1208")))
    text(cv, "Ma 1re vidéo MRR  #jour1", sx + sw * 0.1, sy + sh * 0.64, sw * 0.05, "#c9cbd6", kind="italic")
    bs = 1 - 0.06 * math.sin(clamp(press) * math.pi)
    bw, bh = sw * 0.8 * bs, sh * 0.075 * bs
    bx, by = sx + (sw - bw) / 2, sy + sh * 0.8 - bh / 2
    col = mix(hexrgb("#ffb020"), hexrgb("#22c55e"), smooth(done))
    cv.drawRRect(rrect(bx, by, bw, bh, bh / 2), paint(C(col)))
    label = "Publié ✓" if done > 0.5 else "Publier"
    if done > 0.5:
        label = "Publié !"
    text(cv, label, sx + sw / 2, by + bh * 0.66, sh * 0.034, "#111111", align="center")


SCREENS = {"dark": scr_dark, "lock": scr_lock, "stats": scr_stats, "dm": scr_dm, "pending": scr_pending,
           "paid": scr_paid, "publish": scr_publish}


def phone_grip(cv, cx, cy, w, L):
    """Deux petites mains qui tiennent le téléphone par les côtés."""
    h = w * 2.05
    for sx in (-1, 1):
        x = cx + sx * w * 0.52
        y = cy + h * 0.28
        cv.drawCircle(x, y, w * 0.13, paint(L.c("#7a4d2a"), shader=radial(x - sx * 8, y - 10, w * 0.17,
                                                                          [L.c("#a06e40"), L.c("#5a361a")])))
        cv.drawRoundRect(skia.Rect.MakeLTRB(x - w * 0.12, y + w * 0.08, x + w * 0.12, y + w * 0.6), w * 0.1, w * 0.1,
                         paint(L.c("#1d1d22")))


def hand(cv, x, y, s, L, finger=False):
    cv.drawCircle(x, y, 60 * s, paint(L.c("#7a4d2a"), shader=radial(x - 15 * s, y - 15 * s, 75 * s,
                                                                    [L.c("#a06e40"), L.c("#5a361a")])))
    if finger:
        cv.drawRoundRect(skia.Rect.MakeLTRB(x - 16 * s, y - 120 * s, x + 16 * s, y - 20 * s), 16 * s, 16 * s,
                         paint(L.c("#8a5a32")))


# =================================================================== MACBOOK (écran de face)
def laptop_front(cv, x, y, w, screen, t, L, **st):
    """MacBook vu de face, écran (x, y, w) = coin haut-gauche et largeur de l'écran."""
    h = w * 0.64
    cv.drawRRect(rrect(x - w * 0.03, y - w * 0.03, w * 1.06, h + w * 0.06, w * 0.03), paint(L.c("#1b1c20")))
    cv.save()
    cv.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    LAPTOP[screen](cv, x, y, w, h, t, **st)
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(C("#ffffff"), shader=linear(x, y, x + w, y + h, [C("#ffffff", 0.05), C("#ffffff", 0)])))
    cv.restore()
    # base / clavier en perspective
    base = skia.Path()
    by = y + h + w * 0.03
    base.moveTo(x - w * 0.05, by)
    base.lineTo(x + w * 1.05, by)
    base.lineTo(x + w * 1.2, by + w * 0.2)
    base.lineTo(x - w * 0.2, by + w * 0.2)
    base.close()
    cv.drawPath(base, paint(L.c("#9aa0a8"), shader=linear(0, by, 0, by + w * 0.2, [L.c("#c3c8cf"), L.c("#6d737b")])))
    for r in range(4):
        yy = by + w * (0.03 + r * 0.035)
        cv.drawLine(x + w * (0.02 - r * 0.03), yy, x + w * (0.98 + r * 0.03), yy, paint(L.c("#2b2d31", 0.7), stroke=w * 0.02))


def lap_dashboard(cv, x, y, w, h, t, scroll=0.0, hover=0, click=0.0, video=0.0, **_):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(C("#0f1117")))
    cols, gw = 3, w * 0.28
    gh = gw * 0.62
    palette = ["#6d4bd8", "#d8604b", "#2f9e8f", "#c79a2b", "#3b6fd8", "#b0458f"]
    for i in range(18):
        r, c = divmod(i, cols)
        gx = x + w * 0.05 + c * (gw + w * 0.035)
        gy = y + h * 0.17 + r * (gh + h * 0.11) - scroll * h * 0.9
        if gy > y + h or gy + gh < y:
            continue
        col = palette[i % len(palette)]
        cv.drawRRect(rrect(gx, gy, gw, gh, 10), paint(C(col), shader=linear(gx, gy, gx + gw, gy + gh, [C(col), C("#111111")])))
        cv.drawCircle(gx + gw / 2, gy + gh / 2, gh * 0.18, paint(C("#ffffff", 0.85)))
        text(cv, "Module %d" % (i + 1), gx, gy + gh + h * 0.045, h * 0.035, "#d0d3de")
        if i == hover and scroll < 0.1:
            cv.drawRRect(rrect(gx - 4, gy - 4, gw + 8, gh + 8, 12), paint(C("#ffc23d"), stroke=5))
            if click > 0:
                cv.drawCircle(gx + gw / 2, gy + gh / 2, gh * (0.2 + click), paint(C("#ffffff", 0.5 * (1 - click))))
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h * 0.12), paint(C("#171a23")))
    text(cv, "CFS · Formation MRR", x + w * 0.04, y + h * 0.08, h * 0.05, "#ffc23d")
    text(cv, "48 modules", x + w * 0.96, y + h * 0.08, h * 0.04, "#8a8fa3", align="right")
    if video > 0:
        a = smooth(video)
        cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(C("#000000", a)))
        cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.06, y + h * 0.1, w * 0.88, h * 0.68),
                    paint(C("#6d4bd8", a), shader=linear(x, y, x + w, y + h, [C("#6d4bd8", a), C("#1a1033", a)])))
        text(cv, "Module 1 : Les bases du MRR", x + w / 2, y + h * 0.47, h * 0.06, C("#ffffff", a), align="center")
        cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.06, y + h * 0.84, w * 0.88, h * 0.015), paint(C("#3a3a40", a)))
        cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.06, y + h * 0.84, w * 0.88 * clamp((video - 1) * 0.3 + 0.02), h * 0.015),
                    paint(C("#ffc23d", a)))


def lap_lesson(cv, x, y, w, h, t, module=3, **_):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(C("#101018")))
    cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.04, y + h * 0.06, w * 0.92, h * 0.76), paint(C("#1f2a44")))
    text(cv, "Module %d" % module, x + w * 0.1, y + h * 0.25, h * 0.07, "#ffc23d")
    text(cv, "Trouver sa niche", x + w * 0.1, y + h * 0.38, h * 0.08, "#ffffff")
    for i in range(3):
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + w * 0.1, y + h * (0.48 + i * 0.08), w * (0.4 - i * 0.07), h * 0.035), 6, 6,
                         paint(C("#8fa3d1", 0.7)))
    cv.drawCircle(x + w * 0.76, y + h * 0.52, h * 0.16, paint(C("#3a4a70")))
    cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.04, y + h * 0.87, w * 0.92, h * 0.015), paint(C("#3a3a40")))
    cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.04, y + h * 0.87, w * 0.92 * (0.3 + 0.05 * t), h * 0.015), paint(C("#ffc23d")))


def lap_timeline(cv, x, y, w, h, t, **_):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(C("#16171c")))
    # aperçu
    pw = w * 0.36
    px = x + (w - pw) / 2
    cv.drawRect(skia.Rect.MakeXYWH(px, y + h * 0.05, pw, h * 0.5), paint(C("#2a1d12")))
    cv.drawCircle(px + pw / 2, y + h * 0.33, h * 0.12, paint(C("#7a4d2a")))
    cv.drawOval(oval(px + pw / 2, y + h * 0.3, h * 0.085, h * 0.075), paint(C("#86d531")))
    # pistes
    ty = y + h * 0.62
    cols = ["#4b7bec", "#ffc23d", "#26a69a", "#e05d5d"]
    for tr in range(3):
        xx = x + w * 0.03
        k = 0
        while xx < x + w:
            ln = w * (0.08 + ((tr * 7 + k * 3) % 5) * 0.035)
            cv.drawRoundRect(skia.Rect.MakeXYWH(xx, ty + tr * h * 0.11, ln - 6, h * 0.085), 6, 6,
                             paint(C(cols[(tr + k) % 4], 0.85)))
            xx += ln
            k += 1
    ph = x + w * (0.08 + 0.35 * t)
    cv.drawLine(ph, ty - h * 0.03, ph, y + h, paint(C("#ffffff"), stroke=3))
    cv.drawCircle(ph, ty - h * 0.03, 7, paint(C("#ffffff")))


LAPTOP = {"dashboard": lap_dashboard, "lesson": lap_lesson, "timeline": lap_timeline}
