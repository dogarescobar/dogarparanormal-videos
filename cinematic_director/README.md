# cinematic_director — motor de dirección cinematográfica (rama `estudio-cortos`)

Módulo independiente. No toca producción (`wantest/`, `micro_vid.py`, `render_largo.py`, Metricool).

| Archivo | Qué hace | Estado |
|---|---|---|
| `schema/toma.schema.json` | Contrato JSON por toma: personajes, estado inicial y final, acción principal, movimientos secundarios, expresión, mirada, interacción con objetos, desplazamiento, cámara, iluminación, duración, enlace con la toma siguiente, motor y umbrales de QC | **Probado**: valida las 13 tomas del piloto |
| `continuity.py` | Registro persistente de personaje y escena (cara, pelo, vestuario, complexión, edad, accesorios, objetos, luz), chequeo antes de generar y extracción del último cuadro útil para encadenar | **Probado**: `check` sobre el piloto. `ultimo` solo probado con ffmpeg en local |
| `prompt_wan.py` | Traduce cada toma a un prompt de Wan: acción física primero, identidad fija repetida, cámara explícita, un máximo de 81 cuadros y un linter de palabras prohibidas | **Probado** en texto (genera `pilot/wan_jobs.json`). **No probado en GPU** |
| `qc_anim.py` | QC que separa cámara (zoom/paneo) de movimiento local, con clases ACCION, AMBIENTE, SOLO_CAMARA y QUIETO, y hoja de contacto para la revisión visual | **Probado** con clips reales (ver F1). Pose, cara y boca **no medidas**: los modelos de MediaPipe no se pueden descargar aquí (403) |
| `pilot/build_piloto.py` y `piloto_puerta.json` | Guion técnico del piloto de 60 s: 13 tomas, 56 s | Escrito. **No generado** (espera presupuesto) |
| `registry/piloto_puerta.json` | Fichas de Marta y del apartamento | Escrito. Faltan las hojas de modelo (Gemini) |

Uso:
```
python3 continuity.py check registry/piloto_puerta.json pilot/piloto_puerta.json
python3 prompt_wan.py registry/piloto_puerta.json pilot/piloto_puerta.json > pilot/wan_jobs.json
python3 qc_anim.py clip1.mp4 clip2.mp4
```

Falta: el ejecutor de GPU por motor (FLF2V, Animate, InfiniteTalk) y el montaje del piloto. Se hacen en la fase 6, con el presupuesto aprobado.
