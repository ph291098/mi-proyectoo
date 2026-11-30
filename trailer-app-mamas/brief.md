# Tráiler de la app compañera para mamás ocupadas

Estado: pendiente de generar (sin créditos en Higgsfield el 30-11-2026). Referencia del personaje: `ref/criatura.jpg`.

## Encargo (texto de Pablo, tal cual)

A trailer for a mobile companion app for busy mothers. The star
is the creature in the attached reference image: keep its exact
design and colors in every shot. It lives in its own little home
inside the phone and helps a bilingual Latina mom by voice.
3D animated feature film look, expressive and funny. Bright
clean daylight, vivid saturated character colors against a soft
pale home, so the creature is always the most colorful thing on
screen. Vertical 9:16. No on-screen text, logos or subtitles.

SCENE 1 - HEAD FULL
A mom in a busy kitchen, hands full, phone buzzing, backpack on
the floor. She sighs: "I can't keep all of this in my head."
Her phone glows on the counter. Slow push-in.

SCENE 2 - MEETING
Inside the phone, the creature opens its front door, waves and
says "Hola! Tell me everything. I'll carry it." The mom smiles.

SCENE 3 - HANDS FREE
Stirring a pot with both hands, she says "Doce minutos para la
pasta." The creature flips a sand timer in its own tiny kitchen
and holds up the next recipe step like a cue card. Quick cuts.

SCENE 4 - IT NEVER FORGETS
She dictates a long shopping list. The creature writes every
item in a big notebook and proudly shows the full page. She
says "oat milk, not almond"; it erases and fixes it, thumbs up.

SCENE 5 - ITS WORLD, AND IT COMES TO YOU
Morning. The creature, wearing a silly new hat, peeks out of its
house holding a note and whispers "School form is due today.
You've got this." The mom smiles and hugs her kid at the door.

## Plan de producción

Duración prevista: 28 s (escenas de 5, 5, 5, 7 y 6 s), un clip por escena para poder repetir solo la que falle.

1. Fotogramas clave con GPT Image 2.6 a partir de `ref/criatura.jpg`: la mamá, la casita dentro del teléfono
   y un fotograma por escena (unos 10 créditos). Fijan el diseño de la criatura y el de la mamá.
2. Vídeo por escena con esos fotogramas como referencia, con diálogo y sonido generados.
3. Montaje con ffmpeg, audio a −14 LUFS, sin texto en pantalla.

Costes cotizados en Higgsfield para 28 s en 9:16:

| Modelo | Coste del vídeo |
|---|---|
| MAGI-2 a 1080p | 70 créditos (sin probar todavía con este personaje) |
| Seedance 2.5 a 720p | 84 de borradores + 196 del final |
| Seedance 2.5 a 1080p | 84 de borradores + 448 del final |
