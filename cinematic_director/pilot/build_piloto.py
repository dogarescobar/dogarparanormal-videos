#!/usr/bin/env python3
"""Genera pilot/piloto_puerta.json (guion técnico del piloto de 60 s, contrato por toma)."""
import json
def P(estado, pos, desp=None, expr=None, mir=None, dial=None):
    d = {"id": "marta", "estado_inicial": estado, "posicion": pos}
    if desp: d["desplazamiento"] = desp
    if expr: d["expresion"] = expr
    if mir: d["mirada"] = mir
    if dial: d["dialogo"] = dial; d["audio_dialogo"] = "pilot/audio/marta_mama.mp3"
    return d
LUZ = "warm floor lamp on the right, cold blue TV light from the left"
T = [
 dict(id="t01", encuadre="plano_general", duracion_s=5, personajes=[P("sitting on the sofa with legs tucked up, mug in both hands", "center of frame, facing camera", expr="tired, calm", mir="at the TV on the left")],
      accion_principal="She lifts the mug, blows on it and takes a sip, then lowers it to her lap and leans back against the sofa",
      movimientos_secundarios=["steam rises from the mug", "her chest rises with a breath"], ambiente=["TV light changes color on the wall"],
      camara={"tipo": "travelling_adelante", "motivo": "slow approach to establish her alone", "velocidad": "lenta"}, estado_final="leaning back on the sofa, mug on her lap", enlace_siguiente="corte", motor="wan_i2v"),
 dict(id="t02", encuadre="detalle", duracion_s=3, personajes=[],
      accion_principal="The front door shakes three times as something knocks hard on it from outside, the door handle rattles",
      interaccion_objetos=["the door vibrates in its frame with each knock"], ambiente=["the chain lock swings"],
      camara={"tipo": "fija"}, estado_final="door still, chain lock swinging", motor="wan_i2v"),
 dict(id="t03", encuadre="plano_medio", duracion_s=4, personajes=[P("leaning back on the sofa, mug on her lap", "center, facing camera", expr="eyes widen, eyebrows rise, mouth opens slightly", mir="snaps toward the door on the right")],
      accion_principal="She jerks upright and turns her head and shoulders sharply to the right toward the door, the mug tilts and coffee spills on her sweater",
      movimientos_secundarios=["hair swings with the turn", "she holds her breath"], camara={"tipo": "fija"},
      estado_final="sitting upright, torso turned right, staring at the door", enlace_siguiente="continuidad_ultimo_cuadro", motor="wan_i2v"),
 dict(id="t04", encuadre="plano_americano", duracion_s=5, personajes=[P("sitting upright, torso turned right", "center", desp="stands up and walks four steps to the right toward the door", expr="worried, lips pressed", mir="fixed on the door")],
      accion_principal="She puts the mug on the table, pushes herself up from the sofa with both hands and walks four steps toward the door, arms close to her body",
      movimientos_secundarios=["sweater sleeves move with her arms", "socks slide on the wooden floor"],
      camara={"tipo": "travelling_seguimiento", "motivo": "follows her from the side as she walks", "velocidad": "media"},
      estado_final="standing one step from the door, facing it, right side of frame", enlace_siguiente="corte", motor="wan_i2v"),
 dict(id="t05", encuadre="primer_plano", duracion_s=4, personajes=[P("standing facing the door", "in profile, right of frame", expr="squints one eye, breath held", mir="into the peephole")],
      accion_principal="She places her left palm flat on the door, leans forward and brings her right eye to the peephole, closing the other eye",
      interaccion_objetos=["left hand pressed on the door", "eye against the peephole"], camara={"tipo": "travelling_adelante", "motivo": "moves in with her lean", "velocidad": "lenta"},
      estado_final="eye against the peephole, hand on the door", motor="wan_i2v"),
 dict(id="t06", encuadre="plano_general", duracion_s=3, personajes=[],
      accion_principal="Fisheye view through the peephole: the empty building corridor, the hallway light switches off and on once, nobody is there",
      ambiente=["a moth circles the corridor light"], camara={"tipo": "fija"}, estado_final="empty corridor", motor="wan_i2v"),
 dict(id="t07", encuadre="plano_medio", duracion_s=5, personajes=[P("eye against the peephole, hand on the door", "right of frame, profile", desp="steps back two steps from the door", expr="confused, then a nervous short laugh", mir="at the door, then down")],
      accion_principal="She pulls her face away from the door, steps back two steps, shakes her head and lets out a nervous laugh, rubbing her arms with both hands",
      movimientos_secundarios=["shoulders drop as she exhales"], camara={"tipo": "fija"},
      estado_final="two steps from the door, arms crossed, turning toward the sofa", enlace_siguiente="continuidad_ultimo_cuadro", motor="wan_i2v"),
 dict(id="t08", encuadre="plano_americano", duracion_s=4, personajes=[P("arms crossed, two steps from the door", "right third", desp="walks away from the door toward the camera and the sofa", expr="relieved but tense", mir="down at the floor")],
      accion_principal="She turns her back to the door and walks toward the camera, three steps, uncrossing her arms",
      camara={"tipo": "travelling_atras", "motivo": "retreats in front of her as she walks", "velocidad": "media"},
      estado_final="mid-step in the center of the room, door behind her out of focus", motor="wan_i2v"),
 dict(id="t09", encuadre="plano_medio", duracion_s=3, personajes=[P("mid-step in the center of the room", "center, facing camera", expr="freezes, eyes wide, mouth open", mir="straight ahead, then over her shoulder")],
      accion_principal="Three loud knocks sound again; she freezes mid-step, her whole body flinches and she spins her head over her right shoulder",
      movimientos_secundarios=["hair whips with the turn", "hands jump up to her chest"], camara={"tipo": "camara_en_mano", "motivo": "small jolt with each knock"},
      estado_final="frozen, head turned over her right shoulder toward the door", motor="wan_i2v"),
 dict(id="t10", encuadre="detalle", duracion_s=4, personajes=[],
      accion_principal="Under the door, the shadow of two feet moves side to side in the thin strip of corridor light",
      camara={"tipo": "fija"}, estado_final="shadow stops in the middle", motor="wan_i2v"),
 dict(id="t11", encuadre="primer_plano", duracion_s=6, personajes=[P("head turned toward the door", "center, three-quarter view", expr="tears fill her eyes, chin trembles, lips part", mir="at the door", dial="¿Mamá?")],
      accion_principal="A frail old woman's voice calls her name from behind the door; her face collapses from fear into grief, her chin trembles and she whispers the word 'Mamá'",
      movimientos_secundarios=["a tear runs down her left cheek", "her hand rises slowly to cover her mouth"],
      camara={"tipo": "travelling_adelante", "motivo": "pushes in on her face as she recognizes the voice", "velocidad": "lenta"},
      estado_final="hand over her mouth, eyes on the door", motor="infinitetalk", qc_min={"requiere_boca": True}),
 dict(id="t12", encuadre="plano_general", duracion_s=6, personajes=[P("hand over her mouth", "left of frame, facing the door", desp="takes one step toward the door, then stops", expr="torn between fear and longing", mir="at the door handle")],
      accion_principal="She takes one shaking step toward the door and reaches her right hand out toward the handle; the handle starts turning by itself",
      interaccion_objetos=["her fingers stop an inch from the handle", "the door handle turns slowly downward"],
      camara={"tipo": "fija"}, estado_final="arm extended, frozen, handle fully turned down", motor="wan_i2v"),
 dict(id="t13", encuadre="detalle", duracion_s=4, personajes=[],
      accion_principal="The chain lock stretches tight as the door opens two inches; gray wrinkled fingers slide through the gap and curl around the edge of the door",
      camara={"tipo": "fija"}, estado_final="fingers gripping the door edge, darkness in the gap", motor="wan_i2v"),
]
for t in T:
    t["escena"] = "apto"; t.setdefault("iluminacion", LUZ); t["cuadros"] = 81; t["semilla"] = 47
    t.setdefault("imagen_inicio", f"pilot/img/{t['id']}.png")
d = {"titulo": "Piloto 60 s — La voz detrás de la puerta", "resolucion": [832, 480], "fps_salida": 24, "tomas": T}
json.dump(d, open("pilot/piloto_puerta.json", "w"), ensure_ascii=False, indent=1)
print(len(T), "tomas", sum(t["duracion_s"] for t in T), "s")
