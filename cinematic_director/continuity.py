#!/usr/bin/env python3
"""Registro de continuidad por personaje y escena (punto 6 del encargo).

Archivo persistente: registry/<proyecto>.json con
  personajes: {id: {cara, pelo, vestuario, complexion, edad_visual, accesorios, hoja_modelo}}
  escenas:    {id: {escenario, objetos:{nombre: posicion}, iluminacion, imagen_base}}
  estado:     {personaje_id: {escena, posicion, direccion, postura, emocion, ultimo_cuadro, toma}}

Uso:
  python3 continuity.py check  registry/piloto_puerta.json pilot/piloto_puerta.json
  python3 continuity.py ultimo registry/piloto_puerta.json <toma_id> <clip.mp4>   (guarda el último cuadro útil)
"""
import json, sys, os, subprocess

CAMPOS_PERSONAJE = ["cara", "pelo", "vestuario", "complexion", "edad_visual", "accesorios", "hoja_modelo"]


def cargar(p):
    return json.load(open(p)) if os.path.exists(p) else {"personajes": {}, "escenas": {}, "estado": {}}


def guardar(reg, p):
    json.dump(reg, open(p, "w"), ensure_ascii=False, indent=2)


def descriptor_personaje(reg, pid):
    """Frase fija de identidad que se repite en TODOS los prompts del personaje."""
    c = reg["personajes"][pid]
    partes = [c.get("edad_visual"), c.get("complexion"), c.get("cara"), c.get("pelo"), c.get("vestuario"), c.get("accesorios")]
    return ", ".join(x for x in partes if x)


def chequear(reg, tomas):
    """Devuelve lista de problemas de continuidad antes de generar."""
    prob = []
    prev_final = {}
    for t in tomas:
        if t["escena"] not in reg["escenas"]:
            prob.append(f"{t['id']}: escena '{t['escena']}' no está en el registro")
        for p in t["personajes"]:
            if p["id"] not in reg["personajes"]:
                prob.append(f"{t['id']}: personaje '{p['id']}' sin ficha (cara/pelo/vestuario)")
                continue
            falt = [k for k in CAMPOS_PERSONAJE if not reg["personajes"][p["id"]].get(k)]
            if falt:
                prob.append(f"{t['id']}: ficha de {p['id']} incompleta: {falt}")
            if p["id"] in prev_final and t.get("enlace_siguiente_prev") != "corte":
                pass
        # la toma anterior define cómo debe empezar esta
        ant = prev_final.get("_toma")
        if ant and ant.get("enlace_siguiente") in ("continuidad_ultimo_cuadro", "primer_ultimo_cuadro"):
            if not t.get("imagen_inicio"):
                prob.append(f"{t['id']}: la toma {ant['id']} pide continuidad pero esta no trae imagen_inicio (último cuadro)")
        prev_final["_toma"] = t
        for p in t["personajes"]:
            prev_final[p["id"]] = t["estado_final"]
    return prob


def ultimo_cuadro(clip, salida, desde_final=3):
    """Extrae un cuadro cercano al final (evita el último si viene con desenfoque)."""
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout.strip() or 0)
    idx = max(0, n - desde_final)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-vf", f"select=eq(n\\,{idx})", "-frames:v", "1", salida], check=True)
    return salida, idx


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check":
        reg = cargar(sys.argv[2]); tomas = json.load(open(sys.argv[3]))["tomas"]
        pr = chequear(reg, tomas)
        print("\n".join(pr) if pr else "continuidad OK")
    elif cmd == "ultimo":
        reg = cargar(sys.argv[2]); tid, clip = sys.argv[3], sys.argv[4]
        out = os.path.splitext(clip)[0] + "_ultimo.png"
        p, idx = ultimo_cuadro(clip, out)
        reg["estado"].setdefault("_ultimos", {})[tid] = p
        guardar(reg, sys.argv[2]); print(p, idx)
