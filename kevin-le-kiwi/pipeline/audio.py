# -*- coding: utf-8 -*-
"""Audio : décodage numpy, analyse de voix, synthèse des effets sonores, écriture WAV."""
import os

import numpy as np

import config
from . import utils

SR = config.SAMPLE_RATE


def db(x):
    return 10 ** (x / 20.0)


# ------------------------------------------------------------------ E/S
def decode(path, start=0.0, dur=None, filters=None, channels=2):
    """Décode en float32 (n, channels) à SR via ffmpeg."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", "%.3f" % start]
    if dur is not None:
        cmd += ["-t", "%.3f" % dur]
    cmd += ["-i", path, "-vn"]
    if filters:
        cmd += ["-af", filters]
    cmd += ["-f", "f32le", "-ac", str(channels), "-ar", str(SR), "-"]
    res = __import__("subprocess").run(cmd, cwd=utils.ROOT, capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode(errors="ignore")[-2000:])
    a = np.frombuffer(res.stdout, dtype=np.float32)
    return a.reshape(-1, channels).copy()


def write_wav(path, audio):
    """Écrit un WAV float32 stéréo."""
    audio = np.ascontiguousarray(audio, dtype=np.float32)
    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    import subprocess
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ac", str(audio.shape[1]),
           "-ar", str(SR), "-i", "-", "-c:a", "pcm_f32le", path]
    res = subprocess.run(cmd, cwd=utils.ROOT, input=audio.tobytes(), capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr.decode(errors="ignore"))
    return path


def fit(a, n):
    """Coupe ou complète par du silence à n échantillons."""
    if len(a) >= n:
        return a[:n]
    pad = np.zeros((n - len(a), a.shape[1]), dtype=np.float32)
    return np.concatenate([a, pad])


# ------------------------------------------------------------------ analyse de voix
def voice_features(mono):
    """F0 médiane (Hz) sur les trames voisées + centroïde spectral (Hz)."""
    frame, hop = 2048, 512
    f0s, cents = [], []
    if len(mono) < frame:
        return None
    rms_all = np.sqrt(np.mean(mono ** 2)) + 1e-9
    win = np.hanning(frame)
    freqs = np.fft.rfftfreq(frame, 1.0 / SR)
    lo, hi = int(SR / 350), int(SR / 70)        # F0 entre 70 et 350 Hz
    for i in range(0, len(mono) - frame, hop):
        x = mono[i:i + frame]
        rms = np.sqrt(np.mean(x ** 2))
        if rms < rms_all * 0.6:
            continue
        x = (x - x.mean()) * win
        spec = np.abs(np.fft.rfft(x))
        cents.append(float((freqs * spec).sum() / (spec.sum() + 1e-9)))
        ac = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * frame)) ** 2)[:frame]
        if ac[0] <= 0:
            continue
        seg = ac[lo:hi]
        k = int(np.argmax(seg))
        if seg[k] / ac[0] > 0.35:                # trame voisée
            f0s.append(SR / (lo + k))
    if len(f0s) < 5:
        return None
    return {"f0": float(np.median(f0s)), "centroid": float(np.median(cents)), "frames": len(f0s)}


def speech_span(mono, threshold_ratio=0.25):
    """Début / fin approximatifs de la parole (s) par énergie."""
    hop = int(0.02 * SR)
    n = len(mono) // hop
    if n == 0:
        return 0.0, len(mono) / SR
    env = np.sqrt(np.mean(mono[:n * hop].reshape(n, hop) ** 2, axis=1))
    thr = np.percentile(env, 95) * threshold_ratio
    idx = np.where(env > thr)[0]
    if len(idx) == 0:
        return 0.0, len(mono) / SR
    return idx[0] * hop / SR, (idx[-1] + 1) * hop / SR


# ------------------------------------------------------------------ synthèse SFX
def _rng(seed):
    return np.random.default_rng(seed)


def _onepole(x, cutoff):
    """Passe-bas du 1er ordre appliqué dans le domaine fréquentiel."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    spec *= 1.0 / np.sqrt(1 + (f / cutoff) ** 2)
    return np.fft.irfft(spec, len(x)).astype(np.float32)


def _bandpass(x, lo, hi):
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    spec[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(spec, len(x)).astype(np.float32)


def _norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return (x / m * peak).astype(np.float32)


def room_tone(seconds, seed=1):
    """Ambiance de chambre calme : souffle doux grave + léger ronronnement + air."""
    n = int(seconds * SR)
    r = _rng(seed)
    out = []
    for ch in range(2):
        brown = np.cumsum(r.normal(0, 1, n)).astype(np.float64)
        brown -= _onepole(brown.astype(np.float32), 0.5)          # retire la dérive
        brown = _onepole(brown.astype(np.float32), 400)
        air = _bandpass(r.normal(0, 1, n).astype(np.float32), 2000, 7000) * 0.08
        t = np.arange(n) / SR
        hum = 0.04 * np.sin(2 * np.pi * 50 * t) + 0.015 * np.sin(2 * np.pi * 100 * t)
        sig = _norm(brown) * 0.8 + _norm(air) * 0.15 + hum
        out.append(sig)
    a = np.stack(out, axis=1).astype(np.float32)
    rms = np.sqrt(np.mean(a ** 2)) + 1e-9
    return a / rms * db(-20)   # niveau de base, ajusté au mixage


def keyboard(seconds, seed=2):
    """Clics de clavier MacBook : petites rafales de frappes."""
    n = int(seconds * SR)
    r = _rng(seed)
    out = np.zeros(n, dtype=np.float32)
    t = 0.05
    while t < seconds - 0.1:
        burst = r.integers(3, 9)
        for _ in range(burst):
            if t >= seconds - 0.08:
                break
            i = int(t * SR)
            L = int(0.035 * SR)
            click = r.normal(0, 1, L).astype(np.float32)
            click = _bandpass(click, 1500 + r.uniform(-300, 600), 9000)
            env = np.exp(-np.arange(L) / (SR * (0.004 + r.uniform(0, 0.003))))
            thock = np.sin(2 * np.pi * r.uniform(180, 260) * np.arange(L) / SR) * np.exp(-np.arange(L) / (SR * 0.006))
            key = (click * env + 0.5 * thock) * r.uniform(0.5, 1.0)
            out[i:i + L] += key[: n - i]
            t += r.uniform(0.07, 0.17)
        t += r.uniform(0.25, 0.7)
    out = _norm(out)
    return np.stack([out * 0.95, out], axis=1)


def vibration(seconds, seed=3):
    """Téléphone qui vibre sur un bureau : buzz ~170 Hz + cliquetis, en impulsions."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    r = _rng(seed)
    buzz = np.sin(2 * np.pi * 172 * t) + 0.5 * np.sin(2 * np.pi * 344 * t + 0.3)
    rattle = _bandpass(r.normal(0, 1, n).astype(np.float32), 800, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 172 * t)))
    sig = buzz + 0.35 * rattle
    gate = np.zeros(n)
    pattern = [(0.0, 0.42), (0.62, 1.04)]           # deux vibrations
    for a, b in pattern:
        m = (t >= a) & (t < b)
        ramp = np.minimum(1, np.minimum((t - a) / 0.02, (b - t) / 0.03))
        gate[m] = ramp[m]
    out = _norm((sig * gate).astype(np.float32))
    return np.stack([out, out], axis=1)


def heartbeat(seconds, seed=4, bpm_start=62, bpm_end=118):
    """Battement de cœur qui accélère (lub-dub grave)."""
    n = int(seconds * SR)
    out = np.zeros(n, dtype=np.float32)
    t = 0.15
    while t < seconds - 0.2:
        progress = t / seconds
        bpm = bpm_start + (bpm_end - bpm_start) * progress ** 1.5
        for offs, amp, f in ((0.0, 1.0, 52), (0.16 * 60 / bpm * 1.6, 0.7, 60)):
            i = int((t + offs) * SR)
            L = int(0.22 * SR)
            k = np.arange(L) / SR
            thump = np.sin(2 * np.pi * f * k * (1 - 0.3 * k)) * np.exp(-k / 0.055)
            thump *= np.minimum(1, k / 0.004)
            end = min(n, i + L)
            if i < n:
                out[i:end] += (amp * (0.7 + 0.3 * progress) * thump[: end - i]).astype(np.float32)
        t += 60.0 / bpm
    out = _norm(out)
    return np.stack([out, out], axis=1)


def ding(seconds, seed=5):
    """Notification « ding » claire et cristalline."""
    n = int(seconds * SR)
    k = np.arange(n) / SR
    partials = [(1568, 1.0, 0.9), (2349, 0.5, 0.6), (3136, 0.25, 0.35), (4704, 0.12, 0.2)]
    sig = sum(a * np.sin(2 * np.pi * f * k) * np.exp(-k / tau) for f, a, tau in partials)
    second = np.zeros(n)
    off = int(0.11 * SR)
    sig2 = sum(a * np.sin(2 * np.pi * f * 1.335 * k) * np.exp(-k / tau) for f, a, tau in partials)
    second[off:] = sig2[: n - off] * 0.8
    out = (sig + second) * np.minimum(1, k / 0.002)
    out = _norm(out.astype(np.float32))
    return np.stack([out, out * 0.97], axis=1)


SFX = {"keyboard": keyboard, "vibration": vibration, "heartbeat": heartbeat, "ding": ding}


def sfx(name, seconds):
    """Utilise sfx/custom/<name>.wav s'il existe, sinon la version synthétisée."""
    for ext in (".wav", ".mp3"):
        custom = utils.p(config.DIRS["sfx_custom"], name + ext)
        if utils.exists(custom):
            a = decode(custom)
            return fit(a, int(seconds * SR)) if seconds else a
    a = SFX[name](seconds)
    out = utils.p(utils.d("sfx"), name + ".wav")
    if not utils.exists(out):
        write_wav(out, a)
    return a
