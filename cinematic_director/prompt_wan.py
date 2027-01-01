#!/usr/bin/env python3
"""Traductor toma (contrato JSON) -> prompt y parámetros para Wan 2.2.

Reglas (de la auditoría F1):
- La acción principal va PRIMERO y con verbos físicos; el ambiente va al final y corto.
- Prohibidas como acción principal: slowly, gently, softly, subtle, steady lighting, flicker, drift, dust, cinematic movement.
- 'static camera' solo si la toma lo pide; nunca mezclado con push-in.
- Identidad del personaje repetida igual en cada toma (continuity.descriptor_personaje).
- Máximo 81 cuadros (el modelo se entrenó a 81; a 113 el movimiento bajó en E034/E035).

Uso: python3 prompt_wan.py registry/piloto_puerta.json pilot/piloto_puerta.json > wan_jobs.json
"""
import json, re, sys
from continuity import cargar, descriptor_personaje

PROHIBIDAS = [r"\bslow(ly)?\b", r"\bgentl(e|y)\b", r"\bsoft(ly)?\b", r"\bsubtle\b", r"steady( consistent)? lighting",
              r"\bflicker", r"\bdrift", r"\bdust\b", r"cinematic movement", r"subtle animation", r"\bsway(s)? gently"]

CAMARA = {
    "fija": "locked-off camera, the character moves inside the frame",
    "travelling_seguimiento": "tracking shot, the camera follows the character at the same speed",
    "travelling_adelante": "the camera dollies forward toward the character as she acts",
    "travelling_atras": "the camera dollies backward in front of the character as she walks toward it",
    "paneo_izq": "the camera pans left following the action",
    "paneo_der": "the camera pans right following the action",
    "tilt_arriba": "the camera tilts up following the movement",
    "tilt_abajo": "the camera tilts down following the movement",
    "camara_en_mano": "handheld camera with small natural shake, reacting to the action",
    "grua": "crane shot rising over the scene",
}

ENCUADRE = {
    "primerisimo_primer_plano": "extreme close-up", "primer_plano": "close-up", "plano_medio": "medium shot",
    "plano_americano": "medium-long shot from the knees up", "plano_general": "wide shot", "detalle": "insert detail shot",
}

ESTILO = "Dark 2D animated horror film, clean ink lines, flat colors with soft shading, fluid character animation"

NEG_EXTRA = "static image, still frame, slideshow, zoom only, frozen character, morphing, face changing, extra limbs, deformed hands"


def lint(texto):
    return [p for p in PROHIBIDAS if re.search(p, texto, re.I)]


def prompt_de(t, reg):
    quien = []
    for p in t["personajes"]:
        ident = descriptor_personaje(reg, p["id"]) if p["id"] in reg["personajes"] else p["id"]
        s = f"{ident}, starting {p['estado_inicial']}, {p['posicion']}"
        if p.get("desplazamiento"): s += f"; {p['desplazamiento']}"
        if p.get("expresion"): s += f"; face: {p['expresion']}"
        if p.get("mirada"): s += f"; eyes: {p['mirada']}"
        if p.get("dialogo"): s += "; she speaks, mouth clearly moving with the words"
        quien.append(s)
    partes = [ESTILO + ".", ENCUADRE.get(t.get("encuadre", "plano_medio"), "medium shot") + ".",
              "ACTION: " + t["accion_principal"].rstrip(".") + "."]
    partes.append("Character: " + " | ".join(quien) + ".")
    if t.get("interaccion_objetos"): partes.append("Interaction: " + "; ".join(t["interaccion_objetos"]) + ".")
    if t.get("movimientos_secundarios"): partes.append("Secondary motion: " + "; ".join(t["movimientos_secundarios"]) + ".")
    partes.append("Camera: " + CAMARA[t["camara"]["tipo"]] + (f", {t['camara']['motivo']}" if t["camara"].get("motivo") else "") + ".")
    partes.append("Lighting: " + t["iluminacion"] + ".")
    if t.get("ambiente"): partes.append("Background: " + "; ".join(t["ambiente"][:2]) + ".")
    partes.append("Ends with: " + t["estado_final"] + ".")
    return " ".join(partes)


def trabajo(t, reg, w=480, h=832):
    pr = prompt_de(t, reg)
    avisos = lint(t["accion_principal"])
    fr = min(int(t.get("cuadros", 81)), 81)
    return {"name": t["id"], "motor": t["motor"], "img": t.get("imagen_inicio"), "img_fin": t.get("imagen_fin"),
            "guia": t.get("guia_movimiento"), "prompt": pr, "neg_extra": NEG_EXTRA, "w": w, "h": h, "frames": fr,
            "seed": t.get("semilla", 47), "lint": avisos, "qc_min": t.get("qc_min", {})}


if __name__ == "__main__":
    reg = cargar(sys.argv[1]); d = json.load(open(sys.argv[2]))
    w, h = d.get("resolucion", [480, 832])
    jobs = [trabajo(t, reg, w, h) for t in d["tomas"]]
    malos = [(j["name"], j["lint"]) for j in jobs if j["lint"]]
    if malos:
        sys.stderr.write("PALABRAS PROHIBIDAS en acción principal: %s\n" % malos)
    json.dump(jobs, sys.stdout, ensure_ascii=False, indent=1)
