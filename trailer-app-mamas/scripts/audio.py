"""Sonido del tráiler: voces (ElevenLabs), música original y efectos, todo sintetizado con numpy (scripts/sinte.py).
Uso: python3 scripts/audio.py   → public/audio/mezcla.wav (luego scripts/normaliza.sh lo lleva a −14 LUFS)
Los tiempos de las voces salen de src/datos/tiempos.json, el mismo archivo que usa la animación."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sinte import (SR, rng, tt, note, filt, Bus, kick, hat, pad, bass, pluck, bell, tick, thud, whoosh, riser, ping, pop,
                   click, rasgueo, shimmer, reverb, rms_activo, escribir)

T = json.load(open("src/datos/tiempos.json"))
DUR = T["dur"]
voces, musica, efectos, rev = Bus(DUR), Bus(DUR), Bus(DUR), Bus(DUR)


def carga_mp3(ruta):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


# ───────── voces ─────────
env_voz = np.zeros(int(SR * DUR) + SR * 4)
for linea, t0 in T["voz"].items():
    x = carga_mp3(f"work/voz/{T['tomas'][linea]}.mp3")
    x = filt(x, lo=70)
    objetivo = 0.105 if linea.startswith("cri") else 0.095
    if linea == "cri2":
        objetivo = 0.085      # el susurro
    x = x * objetivo / rms_activo(x)
    voces.add(x, t0, 1.0)
    rev.add(x, t0, 0.10 if linea.startswith("mama") else 0.05)
    i = int(t0 * SR)
    e = np.abs(x)
    k = SR // 50
    e = np.convolve(e, np.ones(k) / k, mode="same")
    env_voz[i:i + len(e)] = np.maximum(env_voz[i:i + len(e)], e[: len(env_voz) - i])

# ───────── música: marimba, bajo y percusión ligera a 100 BPM, en do mayor ─────────
BPM = 100
B = 60 / BPM
ACORDES = [["C4", "E4", "G4", "C5"], ["A3", "C4", "E4", "A4"], ["F3", "A3", "C4", "F4"], ["G3", "B3", "D4", "G4"]]
BAJOS = ["C2", "A1", "F1", "G1"]


def marimba(f, d=0.55, vel=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 22) + 0.12 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t * 40)
    return s * np.exp(-t * 7.5) * np.minimum(1, t / 0.003) * 0.3 * vel


def shaker(d=0.06):
    t = tt(d)
    return filt(rng.standard_normal(len(t)), lo=4500, hi=11000) * np.sin(np.pi * t / d) ** 1.5 * 0.12


# introducción (cocina, cansancio): un reloj y un colchón menor
musica.add(pad([note("A2"), note("E3"), note("A3"), note("C4")], 5.4), 0.0, 0.5)
for i in range(9):
    efectos.add(tick(1500 if i % 2 else 1900, 0.04), 0.3 + i * B, 0.18, -0.3)
PATRON = [0, 2, 3, 2, 1, 2, 3, 1]          # índices del acorde, en corcheas
INICIO = T["escenas"]["e2"][0]
n_compases = int((DUR - INICIO) / (4 * B)) + 1
for c in range(n_compases):
    t0 = INICIO + c * 4 * B
    ac = ACORDES[c % 4]
    suave = t0 >= T["escenas"]["e5"][0] - 0.1          # la mañana: más tranquila
    final = t0 >= 28.4
    if t0 > DUR - 1.0:
        break
    musica.add(pad([note(n) for n in ac[:3]], 4 * B + 0.4), t0, 0.33 if not suave else 0.5)
    musica.add(bass(note(BAJOS[c % 4]), 1.6 * B), t0, 0.55)
    if not final:
        musica.add(bass(note(BAJOS[c % 4]), 0.9 * B), t0 + 2.5 * B, 0.4)
    for k, idx in enumerate(PATRON):
        if suave and k % 2 == 1:
            continue
        if final and k > 4:
            continue
        tn = t0 + k * B / 2
        f = note(ac[idx]) * (2 if (c + k) % 5 == 0 else 1)
        m = marimba(f, 0.6, 0.75 + 0.25 * (k % 4 == 0))
        musica.add(m, tn, 0.9, 0.25 * np.sin(k * 1.3))
        rev.add(m, tn, 0.18)
    if not suave:
        for k in range(8):
            musica.add(shaker(), t0 + k * B / 2, 0.55 if k % 2 else 0.9, 0.35)
        musica.add(kick(0.3), t0, 0.32)
        musica.add(kick(0.3), t0 + 2.5 * B, 0.22)
        for k in (1, 3):
            musica.add(click(), t0 + k * B, 0.16, -0.25)
# acorde final, que se queda sonando
for n in ("C3", "G3", "C4", "E4", "G4", "C5", "E5"):
    b = bell(note(n), 2.6, 1.6) * 0.12
    musica.add(b, 29.15, 1.0)
    rev.add(b, 29.15, 0.5)

# ───────── efectos ─────────
def zumbido(d=0.32):
    """Teléfono vibrando sobre la mesa."""
    t = tt(d)
    s = np.sign(np.sin(2 * np.pi * 165 * t)) * 0.5 + np.sin(2 * np.pi * 82 * t)
    s = filt(s, lo=70, hi=900) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 27 * t)))
    return s * np.minimum(1, t / 0.01) * np.clip((d - t) / 0.03, 0, 1) * 0.22 + filt(rng.standard_normal(len(t)), lo=1800, hi=5000) * 0.02


def crujido(d=0.42):
    """Puerta que se abre: un quejido que sube de tono."""
    t = tt(d)
    f = 180 + 260 * (t / d) ** 1.6
    ph = np.cumsum(f) / SR
    s = 2 * (ph - np.floor(ph + 0.5)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
    return filt(s, lo=300, hi=2600) * np.sin(np.pi * t / d) ** 0.8 * 0.16


def silbido(f0, f1, d=0.28, g=0.14):
    """Silbido de dibujos animados que sube o baja."""
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.7 * g


def trino(base=3400):
    """Un pajarito: dos o tres gorjeos rápidos."""
    out = np.zeros(int(SR * 0.5))
    for k in range(rng.integers(2, 4)):
        d = rng.uniform(0.05, 0.09)
        t = tt(d)
        f = base * rng.uniform(0.9, 1.25) * (1 + 0.25 * np.sin(np.pi * t / d))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.2 * 0.1
        i = int((k * 0.11 + rng.uniform(0, 0.02)) * SR)
        out[i:i + len(s)] += s
    return out


def burbujas(d):
    out = np.zeros(int(SR * d))
    for _ in range(int(d * 16)):
        i = rng.integers(0, len(out) - 4000)
        p = pop(rng.uniform(180, 420), 0.07) * rng.uniform(0.15, 0.5)
        out[i:i + len(p)] += p
    return filt(out, hi=1800) + filt(rng.standard_normal(len(out)), lo=300, hi=1500) * 0.012


def garabatea(a, b, g=0.5):
    t = a
    while t < b:
        efectos.add(rasgueo(rng.uniform(0.05, 0.09)), t, g * rng.uniform(0.6, 1.0), 0.3)
        t += rng.uniform(0.06, 0.1)


def fx(sig, t, g=1.0, pan=0.0, r=0.0):
    efectos.add(sig, t, g, pan)
    if r:
        rev.add(sig, t, g * r)


# escena 1
fx(zumbido(), 0.50, 1.0, 0.3)
fx(zumbido(), 0.98, 1.0, 0.3)
fx(shimmer(1.2), 4.3, 0.5, 0.2, 0.5)
fx(riser(0.75), 4.85, 0.55)
fx(whoosh(0.7, 0.55, 300, 6000), 4.95, 0.9)
# escena 2
fx(thud(0.2), 5.6, 0.35)
fx(click(), 6.05, 0.5, -0.2)
fx(crujido(), 6.1, 1.0, -0.2, 0.2)
fx(pop(420, 0.12), 6.55, 0.5)
fx(whoosh(0.35, 0.2, 500, 4000), 6.55, 0.45)
fx(thud(0.18), 6.9, 0.5)
fx(pop(300, 0.1), 6.9, 0.3)
fx(thud(0.15), 9.9, 0.3)
fx(ping(note("E6"), 0.7), 10.95, 0.18, 0.0, 0.5)
# escena 3
fx(whoosh(0.3, 0.15, 500, 4000), 11.25, 0.35)
fx(burbujas(1.8), 11.3, 0.5, -0.2)
for k in range(5):
    fx(tick(900, 0.05), 11.45 + k * 0.4, 0.2, -0.25)
fx(whoosh(0.3, 0.15, 500, 4000), 13.05, 0.35)
fx(silbido(500, 1500, 0.3), 13.42, 0.9, 0.3)
fx(whoosh(0.55, 0.3, 700, 5000), 13.45, 0.45, 0.3)
fx(thud(0.16), 14.02, 0.6, 0.3)
fx(tick(1200, 0.05), 14.03, 0.5, 0.3)
fx(filt(rng.standard_normal(int(SR * 1.2)), lo=5000, hi=10000) * np.linspace(1, 0.2, int(SR * 1.2)) * 0.02, 14.1, 1.0, 0.3)
fx(silbido(1100, 380, 0.24), 14.76, 0.8)
fx(silbido(380, 1300, 0.28), 15.06, 0.8)
fx(pop(520, 0.12), 15.36, 0.55)
fx(ping(note("G6"), 0.8), 15.42, 0.22, 0.2, 0.5)
# escena 4
fx(whoosh(0.3, 0.15, 500, 4000), 16.35, 0.35)
for t0 in (16.5, 17.3):
    fx(filt(rng.standard_normal(int(SR * 0.25)), lo=1500, hi=6000) * np.hanning(int(SR * 0.25)) * 0.07, t0, 1.0, 0.2)
fx(whoosh(0.25, 0.12, 600, 4000), 18.05, 0.3)
garabatea(18.12, 18.5)
fx(silbido(900, 600, 0.16, 0.06), 18.52, 1.0, 0.3)
garabatea(18.75, 19.3)
fx(silbido(900, 600, 0.16, 0.06), 19.32, 1.0, 0.3)
garabatea(19.6, 20.25)
fx(pop(480, 0.12), 20.5, 0.6)
fx(shimmer(0.9), 20.5, 0.55, 0.0, 0.5)
for k, n in enumerate(("C6", "E6", "G6")):
    fx(bell(note(n), 0.9, 4.5) * 0.14, 20.52 + k * 0.07, 1.0, 0.0, 0.5)
fx(pop(240, 0.14), 21.97, 0.45)
fx(whoosh(0.25, 0.12, 600, 4000), 22.3, 0.3)
t = 22.44
while t < 22.96:
    fx(filt(rng.standard_normal(int(SR * 0.08)), lo=700, hi=2600) * np.hanning(int(SR * 0.08)) * 0.11, t, 1.0, 0.3)
    t += 0.105
garabatea(23.02, 23.58)
fx(pop(560, 0.12), 23.65, 0.55)
fx(ping(note("C7"), 0.8), 23.7, 0.2, 0.2, 0.5)
fx(thud(0.15), 24.0, 0.35)
# escena 5: mañana, pajaritos
for _ in range(11):
    t0 = rng.uniform(24.3, 30.2)
    fx(trino(rng.uniform(2800, 4200)), t0, rng.uniform(0.25, 0.6), rng.uniform(-0.8, 0.8), 0.6)
fx(whoosh(0.5, 0.3, 400, 3000), 24.55, 0.3)
fx(bell(note("A6"), 0.5, 9) * 0.1, 25.15, 1.0, -0.2, 0.4)
fx(bell(note("E7"), 0.5, 9) * 0.07, 25.22, 1.0, -0.2, 0.4)
fx(pop(520, 0.1), 27.18, 0.3)
fx(whoosh(0.3, 0.15, 500, 4000), 28.45, 0.3)
fx(thud(0.22), 29.0, 0.3)
fx(shimmer(1.4), 29.1, 0.45, 0.0, 0.6)

# ───────── mezcla: la música se aparta cuando hay voz ─────────
n = int(SR * DUR)
duck = 1 - 0.72 * np.clip(env_voz / 0.03, 0, 1)
k = int(SR * 0.12)
duck = np.convolve(duck, np.ones(k) / k, mode="same")
rl, rr = reverb(rev)
L = voces.L * 1.0 + musica.L * 0.62 * duck + efectos.L * 0.85 + rl * 0.9
R = voces.R * 1.0 + musica.R * 0.62 * duck + efectos.R * 0.85 + rr * 0.9
habla = env_voz[:n] > 0.01
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print("con voz  → voz %.1f dB · música %.1f dB · efectos %.1f dB" % (db(voces.L[:n][habla]), db((musica.L[:n] * 0.62 * duck[:n])[habla]), db(efectos.L[:n][habla] * 0.85)))
print("sin voz  → música %.1f dB · efectos %.1f dB" % (db((musica.L[:n] * 0.62 * duck[:n])[~habla]), db(efectos.L[:n][~habla] * 0.85)))
os.makedirs("public/audio", exist_ok=True)
escribir("work/mezcla_cruda.wav", L, R, n, cola=0.9)
