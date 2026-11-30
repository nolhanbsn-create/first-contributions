"""Génère la voix off (Piper, hors-ligne) : public/voice/<scene-id>.wav
Usage : .venv/bin/python scripts/make-voice.py
- Textes : voice/lines.json   - Modèles : voice/*.onnx (+ .onnx.json)
- Chaque phrase est accélérée si besoin pour tenir dans la durée de sa scène.
"""
import json, re, subprocess, tempfile, wave, io
from pathlib import Path
from piper import PiperVoice, SynthesisConfig

ROOT = Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "voice/lines.json").read_text())
# durées des scènes lues depuis src/timeline.ts
tl = (ROOT / "src/timeline.ts").read_text()
durations = {m[0]: float(m[1]) for m in re.findall(r"id: '([^']+)', seconds: ([\d.]+)", tl)}

voice = PiperVoice.load(str(ROOT / "voice" / f"{cfg['voice']}.onnx"))
out_dir = ROOT / "public/voice"
out_dir.mkdir(parents=True, exist_ok=True)
START, TAIL = 0.10, 0.20  # la voix démarre 0,1 s après la coupe, et finit 0,2 s avant la suivante

def synth(text, length_scale):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voice.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=length_scale, noise_scale=0.6, noise_w_scale=0.7))
    with tempfile.TemporaryDirectory() as td:
        src, dst = Path(td) / "in.wav", Path(td) / "out.wav"
        src.write_bytes(buf.getvalue())
        # coupe les silences au début/à la fin, compresse légèrement, normalise le volume
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src),
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-15:TP=-1.5",
                        "-ar", "44100", "-ac", "1", str(dst)], check=True)
        data = dst.read_bytes()
    with wave.open(io.BytesIO(data)) as w:
        dur = w.getnframes() / w.getframerate()
    return data, dur

for sid, text in cfg["lines"].items():
    budget = durations[sid] - START - TAIL
    ls = 1.0
    data, dur = synth(text, ls)
    for _ in range(4):
        if dur <= budget:
            break
        ls = max(0.7, ls * budget / dur * 0.97)
        data, dur = synth(text, ls)
    (out_dir / f"{sid}.wav").write_bytes(data)
    flag = "" if dur <= budget else "  ⚠ TROP LONG"
    print(f"{sid:12s} {dur:4.2f}s / {budget:4.2f}s  (vitesse x{1/ls:.2f}){flag}  « {text} »")
