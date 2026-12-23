# Motor de recortes estilo caricatura de TV (South Park / Padre de Familia).
# Personajes planos con contorno, articulaciones que se doblan suave (miembros
# dibujados como trazos entre articulaciones), cara expresiva, pistas de
# animación con curvas y capas procedurales (respirar, parpadear, caminar).
import math, random
import cairocffi as cairo

def ease(t, kind='io'):
    t = max(0.0, min(1.0, t))
    if kind == 'lin': return t
    if kind == 'in': return t * t * t
    if kind == 'out': return 1 - (1 - t) ** 3
    if kind == 'back':
        c = 1.70158; t -= 1; return 1 + (c + 1) * t ** 3 + c * t ** 2
    if kind == 'snap': return 1 - (1 - t) ** 5
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2

class Track:
    """Canal con claves (t, valor, curva). La curva es la de llegada a esa clave."""
    def __init__(self, v0): self.k = [(0.0, v0, 'io')]
    def to(self, t, v, dur=0.35, kind='io'):
        # mantiene el valor anterior hasta t-dur y llega a v en t
        prev = self.at(t - dur)
        self.k.append((t - dur, prev, 'hold'))
        self.k.append((t, v, kind)); self.k.sort(key=lambda x: x[0]); return self
    def at(self, t):
        k = self.k
        if t <= k[0][0]: return k[0][1]
        for i in range(1, len(k)):
            if t <= k[i][0]:
                t0, v0, _ = k[i - 1]; t1, v1, kd = k[i]
                if kd == 'hold' or t1 == t0: return v0
                return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0), kd)
        return k[-1][1]

CH = ['x', 'y', 'face', 'lean', 'htilt', 'hturn', 'lookx', 'looky', 'brow', 'eye', 'smile',
      'lsh', 'lel', 'rsh', 'rel', 'crouch', 'scale', 'alpha', 'jaw']

class Char:
    def __init__(self, name, **kw):
        self.name = name
        self.skin = kw.get('skin', (0.45, 0.3, 0.2)); self.shirt = kw.get('shirt', (0.6, 0.55, 0.35))
        self.pants = kw.get('pants', (0.2, 0.22, 0.28)); self.hair = kw.get('hair', (0.08, 0.06, 0.05))
        self.shoe = kw.get('shoe', (0.12, 0.1, 0.08))
        self.hat = kw.get('hat'); self.old = kw.get('old', False); self.ghost = kw.get('ghost', False)
        self.strap = kw.get('strap', False); self.long_hair = kw.get('long_hair', False)
        self.size = kw.get('size', 1.0)
        d = dict(x=0, y=0, face=1, lean=0, htilt=0, hturn=0, lookx=0, looky=0, brow=0, eye=1, smile=0,
                 lsh=-12, lel=8, rsh=12, rel=-8, crouch=0, scale=1, alpha=1, jaw=0)
        d.update(kw.get('init', {}))
        self.tr = {c: Track(d[c]) for c in CH}
        self.talk = []   # (t0, t1) intervalos en que habla (boca con el audio)
        self.walk_dist = 0; self._lastx = None; self._phase = 0
        self.rng = random.Random(hash(name) & 0xffff)
        self.blinks = sorted(self.rng.uniform(0, 60) for _ in range(30))
        self.shakes = []  # (t0, t1, amp) temblor de miedo
    def key(self, t, dur=0.35, kind='io', **v):
        for c, val in v.items(): self.tr[c].to(t, val, dur, kind)
        return self
    def pose(self, t):
        return {c: self.tr[c].at(t) for c in CH}

# ----------------------------------------------------------- dibujo
def _shape(cr, fill, lw=4.0, alpha=1.0):
    cr.set_source_rgba(*fill, alpha); cr.fill_preserve()
    cr.set_source_rgba(0.04, 0.03, 0.03, alpha); cr.set_line_width(lw); cr.stroke()

def _limb(cr, pts, w, col, alpha=1.0, lw=4.0):
    # trazo grueso con contorno: primero negro más ancho, luego color
    for width, c in ((w + lw * 2, (0.04, 0.03, 0.03)), (w, col)):
        cr.set_source_rgba(*c, alpha); cr.set_line_width(width)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(*pts[0])
        if len(pts) == 3:
            # curva suave por el codo/rodilla
            (x0, y0), (x1, y1), (x2, y2) = pts
            cr.curve_to(x0 + (x1 - x0) * .8, y0 + (y1 - y0) * .8, x1 + (x2 - x1) * .2, y1 + (y2 - y1) * .2, x2, y2)
        else:
            for p in pts[1:]: cr.line_to(*p)
        cr.stroke()

def _arm(sx, sy, a_sh, a_el, L1, L2, face):
    a1 = math.radians(a_sh); a2 = math.radians(a_sh + a_el)
    ex = sx + math.sin(a1) * L1 * face; ey = sy + math.cos(a1) * L1
    hx = ex + math.sin(a2) * L2 * face; hy = ey + math.cos(a2) * L2
    return (sx, sy), (ex, ey), (hx, hy)

def draw_char(cr, ch, t, mouth=0.0):
    p = ch.pose(t)
    face = p['face']; S = p['scale'] * ch.size; A = p['alpha']
    if A <= 0.01: return
    # caminata: fase por distancia recorrida (pie que no desliza)
    if ch._lastx is not None:
        dx = abs(p['x'] - ch._lastx); ch._phase += dx / (62.0 * S)
    ch._lastx = p['x']
    moving = abs(ch.tr['x'].at(t + 0.05) - ch.tr['x'].at(t - 0.05)) > 0.5
    ph = ch._phase * math.pi
    breath = math.sin(t * 2.1 + len(ch.name)) * 1.6
    shake = 0
    for a, b, amp in ch.shakes:
        if a <= t <= b: shake = math.sin(t * 61) * amp
    grp = A < 0.99
    if grp: cr.push_group(); A_out = A; A = 1.0
    cr.save()
    cr.translate(p['x'] + shake, p['y'])
    cr.scale(S, S)
    crouch = p['crouch']
    bob = (abs(math.sin(ph)) * -6 if moving else 0)
    hipy = -150 + crouch * 88 + bob
    # piernas
    for side in (-1, 1):
        sw = math.sin(ph + (0 if side < 0 else math.pi)) if moving else 0
        hx = side * 17
        lift = max(0, math.sin(ph + (0 if side < 0 else math.pi))) * 18 if moving else 0
        fx = hx + sw * 34 * face + crouch * 38 * face; fy = -6 - lift
        kx = (hx + fx) / 2 + (10 + crouch * 46) * face; ky = (hipy + fy) / 2 - 4 - crouch * 26
        if ch.ghost: continue
        _limb(cr, [(hx, hipy), (kx, ky), (fx, fy)], 30, ch.pants, A)
        cr.save(); cr.translate(fx + 9 * face, fy + 2); cr.scale(1.6, 0.75)
        cr.arc(0, 0, 13, 0, 2 * math.pi); _shape(cr, ch.shoe, 3, A); cr.restore()
    # torso (inclinado)
    lean = math.radians(p['lean'] * face)
    nx = math.sin(lean) * 140; ny = hipy - math.cos(lean) * 140 + breath
    cr.save(); cr.translate(0, hipy); cr.rotate(lean)
    h = 140 - breath
    cr.move_to(-31, 6); cr.curve_to(-38, -h * .4, -40, -h * .8, -36, -h)
    cr.curve_to(-20, -h - 10, 20, -h - 10, 36, -h); cr.curve_to(40, -h * .8, 38, -h * .4, 31, 6)
    cr.close_path(); _shape(cr, ch.shirt, 4, A if not ch.ghost else A * .85)
    if ch.ghost:
        # falda/vestido largo que se deshace en niebla
        cr.move_to(-31, 0); cr.curve_to(-60, 60, -40, 120, -10, 150); cr.curve_to(10, 120, 50, 110, 31, 0)
        cr.close_path(); cr.set_source_rgba(*ch.shirt, A * .5); cr.fill()
    if ch.strap:
        cr.move_to(-28, -h + 4); cr.line_to(26, -8); cr.set_source_rgba(.22, .15, .1, A); cr.set_line_width(7); cr.stroke()
    if not ch.ghost and ch.old:
        # cuello de camisa abierto
        cr.move_to(-14, -h); cr.line_to(0, -h + 30); cr.line_to(14, -h)
        cr.set_source_rgba(*ch.skin, A); cr.fill_preserve(); cr.set_source_rgba(.04, .03, .03, A); cr.set_line_width(3); cr.stroke()
    cr.restore()
    # brazos (el de atrás primero)
    order = [('l', -1), ('r', 1)] if face > 0 else [('r', 1), ('l', -1)]
    arm_pts = {}
    for nm, side in order:
        sx = nx + side * 30 * math.cos(lean); sy = ny + 14 + side * 30 * math.sin(lean)
        a_sh = p[nm + 'sh']; a_el = p[nm + 'el']
        sw = (math.sin(ph + (math.pi if side < 0 else 0)) * 22 if moving else 0)
        sh0, el, hd = _arm(sx, sy, (a_sh if side > 0 else -a_sh) * 0 + a_sh + sw, a_el, 60, 56, face)
        arm_pts[nm] = (sh0, el, hd)
    def draw_arm(nm):
        sh0, el, hd = arm_pts[nm]
        _limb(cr, [sh0, el, hd], 24, ch.shirt if not ch.ghost else ch.skin, A)
        cr.arc(hd[0], hd[1], 12, 0, 2 * math.pi); _shape(cr, ch.skin, 3, A)
    draw_arm(order[0][0])
    # cabeza
    cr.save()
    cr.translate(nx, ny - 6)
    cr.rotate(math.radians(p['htilt'] * face) + lean * .4)
    turn = p['hturn']  # -1 perfil izquierda .. 0 frente .. 1 perfil derecha
    fx = turn * 22 * face
    # cuello
    cr.rectangle(-12, -4, 24, 16); cr.set_source_rgba(*ch.skin, A); cr.fill()
    hw, hh = 52, 60
    if ch.long_hair:
        cr.save(); cr.translate(0, -hh + 10); cr.scale(1.15, 1.25); cr.arc(0, 8, 50, 0, 2 * math.pi)
        cr.restore(); _shape(cr, ch.hair, 4, A * (.6 if ch.ghost else 1))
    # orejas
    for side in (-1, 1):
        ex = side * hw * (1 - abs(turn) * .5) - fx * .2
        if side * turn * face > 0.5: continue
        cr.save(); cr.translate(ex, -hh + 6); cr.scale(.6, 1); cr.arc(0, 0, 13, 0, 2 * math.pi); cr.restore(); _shape(cr, ch.skin, 3, A)
    cr.save(); cr.translate(0, -hh); cr.scale(1 - abs(turn) * .08, 1); cr.arc(0, 0, hw, 0, 2 * math.pi); cr.restore()
    cr.save(); cr.translate(0, -hh + 6); cr.scale(1, hh / hw); cr.arc(0, 0, hw, 0, 2 * math.pi); cr.restore()
    _shape(cr, ch.skin, 4, A)
    # pelo
    if not ch.hat:
        cr.save(); cr.translate(0, -hh); cr.arc(0, 0, hw + 2, math.pi * 1.05, math.pi * 1.95)
        cr.curve_to(hw - 6, -30, -hw + 6, -30, -hw * .98, -12); cr.close_path(); cr.restore()
        _shape(cr, ch.hair, 3, A * (.7 if ch.ghost else 1))
    elif ch.old:
        for side in (-1, 1):
            cr.save(); cr.translate(side * (hw - 6) - fx * .2, -hh + 2); cr.scale(.7, 1.1); cr.arc(0, 0, 13, 0, 2 * math.pi); cr.restore()
            _shape(cr, (.78, .76, .72), 2, A)
    # cara
    eye_open = p['eye']
    bt = [b for b in ch.blinks if b <= t]
    if bt and t - bt[-1] < 0.12: eye_open = 0.08
    lx, ly = p['lookx'], p['looky']
    for side in (-1, 1):
        ex = side * 19 + fx; ey = -hh - 4
        if side * turn * face > 0.6: continue
        cr.save(); cr.translate(ex, ey); cr.scale(1, max(0.08, eye_open) * 1.25)
        cr.arc(0, 0, 13, 0, 2 * math.pi); cr.restore(); _shape(cr, (0.97, 0.96, 0.92), 3, A)
        if eye_open > 0.2:
            px = ex + lx * 5 + turn * 3 * face; py = ey + ly * 5
            r = 5.2 if eye_open < 1.3 else 3.8
            cr.arc(px, py, r, 0, 2 * math.pi); cr.set_source_rgba(.05, .04, .04, A); cr.fill()
            cr.arc(px - 1.5, py - 1.8, 1.4, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, A); cr.fill()
        # ceja
        b = p['brow']  # + preocupado/miedo, - enojo
        cr.move_to(ex - 12, ey - 20 - b * 2 * side * 0 + (b * 4 if side < 0 else -b * 0));
        cr.move_to(ex - 13, ey - 19 + (-b * 5 if side > 0 else b * 5) * 0.0 - abs(b) * 2)
        cr.line_to(ex + 13, ey - 19 + (b * 6 * -side))
        cr.set_source_rgba(*(ch.hair if not ch.old else (.75, .73, .7)), A); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    if ch.old:
        for k in range(2):
            cr.move_to(-18 + fx, -hh - 34 - k * 6); cr.curve_to(-6 + fx, -hh - 37 - k * 6, 6 + fx, -hh - 37 - k * 6, 18 + fx, -hh - 34 - k * 6)
            cr.set_source_rgba(.25, .15, .1, A * .6); cr.set_line_width(2); cr.stroke()
    # nariz
    cr.move_to(fx + 2 * face, -hh + 4); cr.curve_to(fx + 10 * face, -hh + 14, fx + 6 * face, -hh + 20, fx - 3 * face, -hh + 18)
    cr.set_source_rgba(.04, .03, .03, A * .8); cr.set_line_width(3); cr.stroke()
    # boca
    m = max(mouth, p['jaw']); sm = p['smile']
    mx = fx * 1.05; my = -hh + 32
    if m > 0.08:
        cr.save(); cr.translate(mx, my); cr.scale(1, 0.4 + m * 1.1); cr.arc(0, 0, 11 + m * 3, 0, 2 * math.pi); cr.restore()
        _shape(cr, (0.28, 0.06, 0.06), 3, A)
    else:
        cr.move_to(mx - 13, my - sm * 5); cr.curve_to(mx - 4, my + sm * 6, mx + 4, my + sm * 6, mx + 13, my - sm * 5)
        cr.set_source_rgba(.04, .03, .03, A); cr.set_line_width(3.5); cr.stroke()
    if ch.hat:
        cr.save(); cr.translate(0, -hh - 36); cr.scale(1.0, 0.28); cr.arc(0, 0, 92, 0, 2 * math.pi); cr.restore(); _shape(cr, ch.hat, 3, A)
        cr.move_to(-46, -hh - 38); cr.curve_to(-46, -hh - 92, 46, -hh - 92, 46, -hh - 38); cr.close_path(); _shape(cr, ch.hat, 3, A)
        cr.move_to(-45, -hh - 48); cr.line_to(45, -hh - 48); cr.set_source_rgba(.35, .2, .1, A); cr.set_line_width(6); cr.stroke()
    cr.restore()
    draw_arm(order[1][0])
    cr.restore()
    if grp:
        cr.pop_group_to_source(); cr.paint_with_alpha(A_out)
