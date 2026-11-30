# Tráiler de la app compañera para mamás ocupadas

Tráiler vertical (1080×1920, 30 fps, 31 s) con la criatura de `ref/criatura.jpg` como protagonista. Hecho entero
en esta máquina, sin generadores de vídeo: la criatura es una marioneta sacada de su propia imagen, los decorados
y la mamá son 3D de Blender, y Remotion lo anima y lo monta. El encargo original está en `brief.md`.

| Archivo | Qué es |
|---|---|
| `out/trailer.mp4` | El tráiler con voces, música y efectos (−14 LUFS). |
| `out/portada.jpg` | Fotograma de portada. |
| `out/hoja-de-contacto.jpg` | Un fotograma cada medio segundo, para revisar de un vistazo. |

## Cómo está hecho

1. **La criatura** (`scripts/prepara_criatura.py` → `public/criatura/`): se recorta de la imagen de referencia y se
   separa en capas (cuerpo, brazo que saluda, rizo, boca, párpados, cejas). Como cada píxel sale del original,
   el diseño y los colores son idénticos en todos los planos. A cambio, solo tiene esa pose: se mueve como una
   marioneta (saluda, salta, se inclina, parpadea, habla, sonríe con los ojos), no cambia de postura.
2. **Los decorados y la mamá** (`scripts/escenas.py`, `b3d.py`, `persona.py` → `public/capas/`): Blender con Cycles
   por CPU. Cada toma sale como imágenes fijas por capas (fondo, mamá por pose, primer plano) más un JSON con los
   puntos de anclaje (pantalla del teléfono, boca de la mamá, hueco de la puerta). La mamá y el niño son muñecos
   de esferas y cápsulas; su boca se dibuja en 2D encima.
3. **La animación** (`src/`): Remotion. `Criatura.tsx` es la marioneta, `Pantalla.tsx` mete la casita de la criatura
   en la pantalla del teléfono de cada plano, `Garabatos.tsx` dibuja los iconos (no hay texto en pantalla) y
   `escenas/E1…E5.tsx` son las cinco escenas. Los tiempos están en `src/datos/tiempos.json`.
4. **El sonido** (`scripts/audio.py`): voces de ElevenLabs y música y efectos sintetizados (ver `AUDIO-LICENCIAS.md`).

## Rehacerlo

```bash
npm install
pip install bpy==5.3.0 opencv-python-headless "rembg[cpu]"
python3 scripts/escenas.py -- todas 100 48 public/capas        # decorados (unos 40 min por CPU)
python3 scripts/prepara_criatura.py ref/criatura.jpg <recorte con alfa>.png public/criatura
python3 scripts/audio.py && bash scripts/normaliza.sh work/mezcla_cruda.wav public/audio/mezcla.wav
npx remotion render src/index.ts Trailer out/trailer.mp4
node scripts/fotos.mjs work/fotos --cada 0.5 && python3 scripts/hoja.py work/fotos out/hoja-de-contacto.jpg 10 200
```

Las voces originales (`work/voz/`) no están en el repo; la mezcla final sí (`public/audio/mezcla.wav`).
Para cambiar una frase hay que volver a generarla y ajustar `tiempos.json`.
