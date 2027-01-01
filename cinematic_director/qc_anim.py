#!/usr/bin/env python3
"""QC de animación (punto 8): separa movimiento de CÁMARA del movimiento LOCAL (cuerpo/escenario).

Método por par de cuadros (320 px de ancho):
  1. Flujo óptico denso (Farneback).
  2. Modelo de cámara: transformación de similitud (zoom + rotación + traslación) estimada con RANSAC
     sobre puntos LK. Es lo que produce un zoom/paneo/parallax simple.
  3. Residuo = flujo denso − flujo que predice la cámara. El residuo es lo que se movió DENTRO de la escena
     (cuerpo, ropa, objetos, agua). Un zoom puro deja residuo ~0, así que no puede inflar la nota corporal.
Métricas:
  cam_zoom_pct      zoom acumulado del clip (%)
  cam_pan_px        paneo acumulado (px a 320 de ancho)
  mov_local         mediana del residuo (px/cuadro) en la zona que se mueve (p90 por cuadro)
  area_local_pct    % del cuadro con residuo > 0,6 px (cuánta superficie actúa)
  quieto_pct        % de pares casi congelados (flujo total < 0,05 px)
  clase             ACCION | AMBIENTE | SOLO_CAMARA | QUIETO
Lo que NO mide (requiere revisión visual o modelos de pose/cara, por ahora bloqueados en este espacio):
  identidad, deformaciones de manos/cara, vestuario, boca. Se genera hoja de contacto para revisarlo.

Uso: python3 qc_anim.py clip.mp4 [clip2.mp4 ...]  -> JSON por clip (+ hoja _qc.jpg)
"""
import sys, json, math, os
import cv2
import numpy as np

W = 320


def frames(path):
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, im = cap.read()
        if not ok: break
        h = int(im.shape[0] * W / im.shape[1])
        out.append(cv2.resize(im, (W, h), interpolation=cv2.INTER_AREA))
    return out


def camara(g0, g1):
    p0 = cv2.goodFeaturesToTrack(g0, 400, 0.01, 6)
    if p0 is None or len(p0) < 12: return None
    p1, st, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None)
    ok = st.ravel() == 1
    if ok.sum() < 12: return None
    M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
    return M


def analizar(path, hoja=True):
    fr = frames(path)
    if len(fr) < 3: return {"clip": path, "error": "muy corto"}
    gs = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    h, w = gs[0].shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    zoom = 1.0; pan = 0.0; loc = []; area = []; quietos = 0
    for a, b in zip(gs[:-1], gs[1:]):
        flow = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        tot = np.linalg.norm(flow, axis=2)
        if tot.mean() < 0.05: quietos += 1
        M = camara(a, b)
        if M is None:
            res = tot
        else:
            s = math.hypot(M[0, 0], M[1, 0]); zoom *= s; pan += math.hypot(M[0, 2] + (M[0, 0] - 1) * w / 2, M[1, 2] + (M[1, 1] - 1) * h / 2)
            px = M[0, 0] * xx + M[0, 1] * yy + M[0, 2] - xx
            py = M[1, 0] * xx + M[1, 1] * yy + M[1, 2] - yy
            res = np.hypot(flow[..., 0] - px, flow[..., 1] - py)
        # ignorar bordes (artefactos de flujo)
        r = res[8:-8, 8:-8]
        loc.append(float(np.percentile(r, 90)))
        area.append(float((r > 0.6).mean() * 100))
    n = len(gs) - 1
    out = {
        "clip": os.path.basename(path), "cuadros": len(fr),
        "cam_zoom_pct": round((zoom - 1) * 100, 1), "cam_pan_px": round(pan, 1),
        "mov_local": round(float(np.median(loc)), 2), "area_local_pct": round(float(np.median(area)), 1),
        "quieto_pct": round(quietos / n * 100, 1),
    }
    if out["quieto_pct"] > 50 or (out["mov_local"] < 0.25 and abs(out["cam_zoom_pct"]) < 3):
        out["clase"] = "QUIETO"
    elif out["mov_local"] < 0.45 and abs(out["cam_zoom_pct"]) >= 3:
        out["clase"] = "SOLO_CAMARA"
    elif out["area_local_pct"] < 6:
        out["clase"] = "AMBIENTE"
    else:
        out["clase"] = "ACCION"
    out["revision_visual"] = "pendiente: identidad, manos, cara, vestuario, boca, acción pedida vs observada"
    if hoja:
        idx = np.linspace(0, len(fr) - 1, 6).astype(int)
        sheet = np.hstack([cv2.resize(fr[i], (W // 2, fr[i].shape[0] // 2)) for i in idx])
        p = os.path.splitext(path)[0] + "_qc.jpg"
        try:
            cv2.imwrite(p, sheet); out["hoja"] = p
        except Exception:
            pass
    return out


def aprobar(m, umbral=None):
    u = {"mov_local_min": 0.6, "zoom_max_pct": 15}
    u.update(umbral or {})
    fallas = []
    if m.get("clase") in ("QUIETO", "SOLO_CAMARA"): fallas.append(f"clase {m['clase']}")
    if m.get("mov_local", 0) < u["mov_local_min"]: fallas.append(f"mov_local {m['mov_local']} < {u['mov_local_min']}")
    if abs(m.get("cam_zoom_pct", 0)) > u["zoom_max_pct"]: fallas.append(f"zoom {m['cam_zoom_pct']}% > {u['zoom_max_pct']}%")
    # aprobar aquí es solo el filtro automático: la revisión visual sigue siendo obligatoria
    return {"pasa_filtro_auto": not fallas, "fallas": fallas, "nota": "no es aprobación final; falta revisión visual"}


if __name__ == "__main__":
    res = []
    for p in [a for a in sys.argv[1:] if not a.startswith("--")]:
        m = analizar(p, hoja="--sin-hoja" not in sys.argv)
        m["filtro"] = aprobar(m); res.append(m)
        print(json.dumps(m, ensure_ascii=False), flush=True)
