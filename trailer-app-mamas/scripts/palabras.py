"""Transcribe cada toma de voz con marcas por palabra (faster-whisper) y lo guarda en JSON.
Uso: uv run --with faster-whisper python scripts/palabras.py work/voz work/voz/palabras.json"""
import sys, json, glob, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

carpeta, salida = sys.argv[1], sys.argv[2]
m = WhisperModel("small", device="cpu", compute_type="int8")
res = {}
for f in sorted(glob.glob(os.path.join(carpeta, "*.mp3"))):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=False)
    pal = [{"t": w.word.strip(), "a": round(w.start, 2), "b": round(w.end, 2)} for s in segs for w in s.words]
    # envolvente de volumen a 30 fps, para la boca
    n = 16000 // 30
    env = [float(np.sqrt(np.mean(audio[i:i + n] ** 2))) for i in range(0, len(audio) - n, n)]
    res[os.path.basename(f)[:-4]] = {"dur": round(len(audio) / 16000, 2), "idioma": info.language, "palabras": pal,
                                     "env": [round(e, 4) for e in env]}
    print(os.path.basename(f), info.language, " ".join(p["t"] for p in pal))
json.dump(res, open(salida, "w"), ensure_ascii=False)
