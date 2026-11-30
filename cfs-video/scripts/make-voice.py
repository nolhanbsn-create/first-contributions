"""Génère la voix off (voix neuronale Microsoft Edge) : public/voice/<scene-id>.wav
Usage : npm run voice      (textes : voice/lines.json)
Chaque phrase est accélérée/ralentie pour remplir sa scène, et les pauses internes sont raccourcies
(~0,12 s) : narration continue, sans blanc.
"""
import asyncio, json, os, re, ssl, subprocess, tempfile, wave
from pathlib import Path
import edge_tts
import edge_tts.communicate as _comm

# Derrière un proxy HTTPS (ex. environnement cloud) : on le passe à edge-tts et on fait confiance à son certificat.
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
if os.environ.get("SSL_CERT_FILE"):
    _comm.SSL_CTX = ssl.create_default_context(cafile=os.environ["SSL_CERT_FILE"])

ROOT = Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "voice/lines.json").read_text())
tl = (ROOT / "src/timeline.ts").read_text()
durations = {m[0]: float(m[1]) for m in re.findall(r"id: '([^']+)', seconds: ([\d.]+)", tl)}
out_dir = ROOT / "public/voice"
out_dir.mkdir(parents=True, exist_ok=True)

START, TAIL = 0.05, 0.10          # démarre 0,05 s après la coupe, finit 0,1 s avant la suivante
MIN_RATE, MAX_RATE = 0, 22        # vitesse autorisée : +0 % à +22 % (au-delà, ça sonne « IA »)

async def synth(text, rate, dst):
    with tempfile.TemporaryDirectory() as td:
        mp3 = Path(td) / "v.mp3"
        await edge_tts.Communicate(text, cfg["voice"], rate=f"+{rate}%", pitch=cfg.get("pitch", "+0Hz"), proxy=PROXY).save(str(mp3))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af",
                        "silenceremove=start_periods=1:start_threshold=-50dB:stop_periods=-1:stop_duration=0.15:stop_silence=0.12:stop_threshold=-42dB,"
                        "areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                        # son « micro de créateur » : chaleur, sifflantes adoucies, légère pièce, compression douce
                        "equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=1.5,equalizer=f=7500:t=q:w=2:g=-3,"
                        "aecho=0.85:0.5:23|37:0.10|0.06,"
                        "acompressor=threshold=-22dB:ratio=2:attack=8:release=120,loudnorm=I=-14:TP=-1.5",
                        "-ar", "44100", "-ac", "1", str(dst)], check=True)
    with wave.open(str(dst)) as w:
        return w.getnframes() / w.getframerate()

async def main():
    for sid, text in cfg["lines"].items():
        target = durations[sid] - START - TAIL
        dst = out_dir / f"{sid}.wav"
        rate = 10
        dur = await synth(text, rate, dst)
        for _ in range(3):
            if target - 0.25 <= dur <= target:
                break
            base = dur * (1 + rate / 100)             # durée estimée à vitesse normale
            rate = round(min(MAX_RATE, max(MIN_RATE, (base / (target - 0.08) - 1) * 100)))
            dur = await synth(text, rate, dst)
        note = "  ⚠ TROP LONG : raccourcis le texte" if dur > target else ("  ⚠ blanc : ajoute du texte" if dur < target - 0.5 else "")
        print(f"{sid:11s} {dur:4.2f}s / {target:4.2f}s  vitesse +{rate}%{note}")

asyncio.run(main())
