# Audio: fuentes y licencias

**No hay música ni efectos de terceros.** Todo lo que suena, salvo las voces, lo sintetiza `scripts/audio.py`
con numpy (osciladores, ruido filtrado y una reverb por convolución con ruido). No se usa ningún sample,
loop ni librería de sonidos, así que no hay licencias que atribuir ni reclamaciones de copyright posibles
sobre la música o los efectos.

## Voces

| Personaje | Fuente | Notas |
|---|---|---|
| Mamá | ElevenLabs, voz de biblioteca «Yolleni Izquierdo: Bilingual Storyteller» (id `i33pxgALhuX0E1UzI9xA`), modelo `eleven_v4` | Voz nicaragüense-americana, bilingüe. |
| Criatura | ElevenLabs, voz de biblioteca «Kubie - Kid-Friendly Imaginary Character» (id `yDJNUgk9tZXFACeZjI8W`), modelo `eleven_v4` | Sin retocar el tono. |

Se generaron dos tomas por frase con tu cuenta (unos 990 créditos en total); el tráiler usa la toma «a» de cada una
(`src/datos/tiempos.json` → `tomas`). El uso comercial de las voces depende de tu plan de ElevenLabs y de las
condiciones de cada voz de biblioteca: no lo he verificado.

## Música

Marimba, bajo, colchón y percusión ligera a 100 BPM en do mayor (do · la menor · fa · sol), con una entrada
más quieta en la cocina y un final más suave por la mañana. Obra original generada para este vídeo; es tuya.

## Efectos

Todos sintetizados: vibración del teléfono, zambullida en la pantalla, puerta, saltos y aterrizajes, burbujeo de
la olla, reloj de arena, silbidos al agacharse, lápiz sobre papel, goma, destellos, pajaritos y campanas finales.

## Niveles

Mezcla final a −14 LUFS integrados con pico real por debajo de −1,5 dBTP (`scripts/normaliza.sh`).
La música queda unos 10 dB por debajo de la voz cuando alguien habla.
