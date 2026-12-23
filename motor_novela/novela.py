# Prueba estilo B "terror de novela gráfica": apertura de "Lo que duerme bajo el manglar" (0–23 s).
# Capas con profundidad (parallax), agua viva, niebla, partículas, luz de farol que parpadea,
# luz de luna en el borde de los personajes, silueta parcial de la "mamá", parpadeo y boca con la voz.
import math, random, subprocess, sys, os
import numpy as np, cv2, cairocffi as cairo

W, H, FPS, T_END = 1920, 1080, 24, 23.2
rng = np.random.default_rng(7)
rms = np.load('/home/claude/toon/rms.npy')
AUDIO = '/home/claude/toon/a60.wav'
F = lambda p: cv2.imread(p).astype(np.float32)

LAGO, MANGLE = F('lago_c.png'), F('mangle_c.png')
CH = {}
for k in ('diego', 'eus'):
    m = cv2.imread(k + '_mask.png', 0).astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 1.6)[:, :, None]
    CH[k] = dict(img=F(k + '_c.png'), mask=m, bg=F(k + '_bg.png'))
EYES = {'diego': [(867, 447, 47, 21), (1047, 453, 41, 20)], 'eus': [(903, 541, 31, 15), (1030, 537, 34, 14)]}
for k, ev in EYES.items():
    im = CH[k]['img']
    CH[k]['lid'] = [im[int(y - ry * 2.4):int(y - ry * 1.6), int(x - rx * .5):int(x + rx * .5)].reshape(-1, 3).mean(0) for x, y, rx, ry in ev]
MOUTH = (957, 679, 30)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def view_map(cx, cy, z, depth=None, par=(0, 0), wave=None, t=0):
    mx = cx + (xx - W / 2) / z; my = cy + (yy - H / 2) / z
    if depth is not None:
        mx = mx + par[0] * depth; my = my + par[1] * depth
    if wave is not None:
        mx = mx + wave * (np.sin(my * .045 + t * 2.3) * 2.2 + np.sin(my * .11 - t * 3.1) * 1.1)
    return mx, my

def rm(img, mx, my, border=cv2.BORDER_REFLECT):
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=border)

# profundidad y agua por placa
def plate_info(img, horizon):
    d = np.clip((yy - horizon) / (H - horizon), 0, 1) ** 1.3          # más cerca abajo
    lum = img.mean(2)
    water = ((yy > horizon + 6) & (lum > 18)).astype(np.float32)
    water = cv2.GaussianBlur(water, (0, 0), 6) * np.clip((yy - horizon) / 80, 0, 1)
    return d.astype(np.float32), water.astype(np.float32)
LAGO_D, LAGO_W = plate_info(LAGO, 430)
MANG_D, MANG_W = plate_info(MANGLE, 545)

# primer plano: ramas colgantes y raíces negras (para el parallax fuerte)
def foreground(seed):
    r = random.Random(seed); S = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2400, 1350); c = cairo.Context(S)
    c.set_source_rgba(0.01, 0.012, 0.015, 1)
    for side in (0, 1):
        x0 = 0 if side == 0 else 2400
        for i in range(9):
            c.move_to(x0, r.uniform(-50, 300)); sx = (1 if side == 0 else -1)
            c.curve_to(x0 + sx * r.uniform(150, 350), r.uniform(0, 200), x0 + sx * r.uniform(250, 520), r.uniform(150, 420), x0 + sx * r.uniform(300, 640), r.uniform(300, 640))
            c.set_line_width(r.uniform(4, 14)); c.stroke()
            for j in range(26):
                lx = x0 + sx * r.uniform(30, 620); ly = r.uniform(-20, 520)
                c.save(); c.translate(lx, ly); c.rotate(r.uniform(0, 6.28)); c.scale(1, .38); c.arc(0, 0, r.uniform(16, 34), 0, 6.3); c.restore(); c.fill()
    for i in range(7):    # raíces del borde inferior
        bx = r.uniform(-100, 2500)
        for k in range(6):
            c.move_to(bx, 1350); c.curve_to(bx + r.uniform(-60, 60), 1220, bx + r.uniform(-140, 140), 1180, bx + r.uniform(-240, 240), 1350)
            c.set_line_width(r.uniform(10, 22)); c.stroke()
    a = np.frombuffer(S.get_data(), np.uint8).reshape(1350, 2400, 4).astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 5)
    return a
FG = foreground(4)

def fog_tex(seed, scale):
    g = np.random.default_rng(seed).random((H // scale + 4, W // scale + 4)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 3); g = (g - g.min()) / (g.max() - g.min())
    g = cv2.resize(g, (W * 2, H + 40 * 4), interpolation=cv2.INTER_CUBIC)
    return np.clip((g - .45) * 2.2, 0, 1)
FOG = [fog_tex(1, 22), fog_tex(2, 40)]
GRAIN = [rng.normal(0, 1, (H, W)).astype(np.float32) for _ in range(6)]

# silueta de la mamá (blanca, borrosa), dibujada una vez
_GC = {}
def ghost_full(raise_=0.0):
    key = round(raise_, 1)
    if key in _GC: return _GC[key]
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 520); c = cairo.Context(S)
    c.set_source_rgba(1, 1, 1, 1)
    c.save(); c.translate(150, 52); c.scale(.78, 1); c.arc(0, 0, 25, 0, 6.3); c.restore(); c.fill()          # cabeza
    c.move_to(126, 40); c.curve_to(110, 100, 106, 170, 112, 215); c.line_to(132, 120); c.close_path(); c.fill()  # pelo
    c.move_to(174, 40); c.curve_to(190, 100, 194, 170, 188, 215); c.line_to(168, 120); c.close_path(); c.fill()
    c.rectangle(143, 72, 14, 20); c.fill()                                                                  # cuello
    c.move_to(118, 98); c.curve_to(132, 90, 168, 90, 182, 98)
    c.curve_to(186, 180, 196, 330, 212, 520); c.line_to(88, 520); c.curve_to(104, 330, 114, 180, 118, 98); c.close_path(); c.fill()
    c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(121, 106); c.curve_to(110, 160, 108, 205, 112, 250); c.stroke()                                # brazo caído
    ang = math.radians(10 + raise_ * 100)
    ex, ey = 179 + math.sin(ang) * 60, 106 + math.cos(ang) * 60
    c.move_to(179, 106); c.line_to(ex, ey); c.line_to(ex + math.sin(ang + .5) * 55, ey + math.cos(ang + .5) * 55); c.stroke()
    a = np.frombuffer(S.get_data(), np.uint8).reshape(520, 300, 4).astype(np.float32) / 255
    a[:, :, 3] *= np.clip(1.25 - np.linspace(0, 1, 520)[:, None] * 1.1, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 1.6); _GC[key] = a
    return a
GHOST = ghost_full(0)

def paste_rgba(dst, spr, x, y, alpha, scale=1.0, tint=(14, 10, 8)):
    if alpha <= 0.003: return
    if scale != 1.0: spr = cv2.resize(spr, None, fx=scale, fy=scale)
    h, w = spr.shape[:2]; x0, y0 = int(x - w / 2), int(y - h)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0]; a = s[:, :, 3:4] * alpha
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + np.array(tint, np.float32) * a

# ---------------------------------------------------------------- planos
SHOTS = [  # t0, t1, tipo, (cx,cy,z) inicio, fin, parallax final (px)
    (0.0, 4.9, 'lago', (960, 560, 1.02), (1010, 600, 1.16), (40, 0)),
    (4.9, 10.45, 'mangle', (960, 520, 1.05), (1010, 470, 1.38), (-50, 0)),
    (10.45, 13.0, 'diego', (960, 540, 1.04), (950, 500, 1.16), (30, 0)),
    (13.0, T_END, 'eus', (960, 560, 1.00), (965, 610, 1.42), (-25, 0)),
]
SUBS = [(0.0, 1.25, "LA PRIMERA NOCHE,"), (1.38, 1.88, "DESDE EL AGUA"), (1.88, 3.1, "NEGRA DEL MANGLAR,"), (3.12, 3.62, "ESCUCHÉ A MI"),
        (3.75, 4.62, "MAMÁ LLAMÁNDOME."), (5.0, 5.75, "DIEGO,"), (5.75, 6.38, "MIJO,"), (6.38, 7.0, "VENGA."), (7.38, 8.38, "ERA SU VOZ."),
        (8.62, 9.25, "SU FORMA DE"), (9.25, 10.38, "DECIR MIJO."), (10.75, 11.38, "MI MAMÁ MURIÓ"), (11.38, 12.62, "HACE DOCE AÑOS."),
        (13.0, 13.88, "DON EUSEBIO,"), (13.88, 14.88, "EL PESCADOR,"), (14.88, 15.38, "ME AGARRÓ DEL"), (15.38, 16.12, "BRAZO ANTES DE"),
        (16.12, 16.62, "QUE ME METIERA"), (16.62, 17.0, "AL AGUA Y"), (17.0, 17.62, "ME DIJO:"), (17.88, 18.62, "NO CONTESTE,"),
        (18.75, 19.25, "DOCTOR."), (19.25, 19.88, "ESO NO ES"), (19.88, 20.75, "SU MAMÁ."), (20.75, 22.25, "ESO ESTÁ APRENDIENDO.")]
EUS_TALK = [(17.88, 22.3)]
BLINKS = {'diego': [10.9, 12.3], 'eus': [13.6, 15.0, 17.4, 19.1, 21.3]}
SHAKE = [(14.95, 15.6, 9)]

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def lantern(t):  # parpadeo del farol
    return .78 + .12 * math.sin(t * 9.1) + .07 * math.sin(t * 23.7 + 1) + (.15 if 14.95 < t < 15.15 else 0)

def mouth(t):
    for a, b in EUS_TALK:
        if a <= t <= b:
            i = int(t * FPS); v = float(np.mean(rms[max(0, i - 1):i + 2]))
            return min(1, max(0, (v - .03) * 9))
    return 0.0

def char_frame(k, t):
    c = CH[k]; img = c['img'].copy()
    # parpadeo
    bl = any(0 <= t - b < .13 for b in BLINKS[k])
    if bl:
        for (x, y, rx, ry), col in zip(EYES[k], c['lid']):
            cv2.ellipse(img, (x, y), (rx + 5, ry + 6), 0, 0, 360, col.tolist(), -1, cv2.LINE_AA)
            cv2.ellipse(img, (x, y + ry // 2), (rx + 3, 4), 0, 0, 180, (25, 20, 22), 3, cv2.LINE_AA)
    if k == 'eus':
        m = mouth(t)
        if m > .05:
            x, y, hw = MOUTH
            reg = (slice(y - 10, y + 150), slice(x - 110, x + 110))
            sub = img[reg]; h_, w_ = sub.shape[:2]
            gy, gx = np.mgrid[0:h_, 0:w_].astype(np.float32)
            fall = np.exp(-((gx - 110) / 70) ** 2) * np.clip(1 - (gy - 10) / 140, 0, 1) * (gy > 10)
            sub2 = cv2.remap(sub, gx, gy - m * 13 * fall, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            img[reg] = sub2
            cv2.ellipse(img, (x, y + 2 + int(m * 5)), (int(hw * (.75 + .15 * m)), max(2, int(m * 10))), 0, 0, 360, (28, 18, 34), -1, cv2.LINE_AA)
    return img

def text_layer(t):
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(S)
    c.select_font_face('Anton');
    c.set_font_size(30); c.move_to(42, 64); c.set_source_rgb(.95, .76, .19); c.show_text('FICCIÓN · ANIMACIÓN CON IA')
    for a, b, s in SUBS:
        if a <= t < b:
            c.set_font_size(58); e = c.text_extents(s); x = W / 2 - e[2] / 2 - e[0]; y = 1000
            c.move_to(x, y); c.text_path(s); c.set_source_rgb(0, 0, 0); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
            c.set_source_rgb(1, 1, 1); c.fill()
    return np.frombuffer(S.get_data(), np.uint8).reshape(H, W, 4).copy()

def grade(a, t, i):
    # novela gráfica: líneas marcadas, sombras frías, luces cálidas, contraste alto, viñeta y grano
    blur = cv2.GaussianBlur(a, (0, 0), 2.2); a = a + (a - blur) * .9
    lum = a.mean(2, keepdims=True) / 255
    a = a * (1 + .12) - 10
    a = a * (1 - .18) + lum * 255 * .18                         # algo menos saturado
    sh = np.clip(1 - lum * 2.2, 0, 1)
    a += sh * np.array([14, 6, -6], np.float32)                 # sombras azul-verdosas (BGR)
    a = 255 * (np.clip(a, 0, None) / 255) ** 1.12
    a *= VIG
    a += GRAIN[i % 6][:, :, None] * 6
    return a

VIG = (np.clip(1 - .55 * (((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .58)) ** 2), .3, 1))[:, :, None].astype(np.float32)
WARM = np.exp(-(((xx - 150) / 1100) ** 2 + ((yy - 1250) / 900) ** 2))[:, :, None].astype(np.float32)

PART = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.6, 2.2), rng.uniform(-8, 8), rng.uniform(-6, 2)) for _ in range(70)]
FLIES = [(rng.uniform(200, 1700), rng.uniform(450, 800), rng.uniform(0, 6)) for _ in range(9)]

def frame(t, i):
    for t0, t1, kind, a0, a1, par in SHOTS:
        if t0 <= t < t1: break
    u = ease((t - t0) / (t1 - t0)); cx, cy, z = [a0[j] + (a1[j] - a0[j]) * u for j in range(3)]
    px, py = par[0] * u, par[1] * u
    cx += math.sin(t * .9) * 3; cy += math.sin(t * 1.3) * 2
    for s0, s1, amp in SHAKE:
        if s0 <= t <= s1:
            k = (1 - (t - s0) / (s1 - s0)) * amp; cx += math.sin(t * 70) * k; cy += math.cos(t * 83) * k
    if kind in ('lago', 'mangle'):
        img, D, Wm = (LAGO, LAGO_D, LAGO_W) if kind == 'lago' else (MANGLE, MANG_D, MANG_W)
        mx, my = view_map(cx, cy, z, D, (px, py), None, t)
        wv = rm(Wm, mx, my)
        mx2 = mx + wv * (np.sin(my * .045 + t * 2.3) * 2.6 + np.sin(my * .12 - t * 3.3) * 1.2)
        a = rm(img, mx2, my)
        # destellos del agua
        if kind == 'mangle':   # la mamá: silueta negra sobre el reflejo de la luna
            gal = ease((t - 5.0) / .9) * (1 - ease((t - 9.6) / .7)) * (.88 + .08 * math.sin(t * 11))
            gx = (985 - cx) * z + W / 2 + px * .5; gy = (790 - cy) * z + H / 2
            spr = ghost_full(ease((t - 6.2) / 1.3))
            halo = cv2.GaussianBlur(spr, (0, 0), 9)
            paste_rgba(a, halo, gx, gy, gal * .35, .62 * z, (230, 215, 200))
            paste_rgba(a, spr, gx, gy, gal, .62 * z)
            refl = cv2.flip(spr, 0)
            paste_rgba(a, refl, gx, gy + spr.shape[0] * .62 * z * .62, gal * .3, .62 * z)
        # primer plano negro con parallax fuerte
        fs = 1.0 + (z - 1) * 1.4
        M = np.float32([[fs, 0, W / 2 - fs * 1200 + px * -2.4 - (cx - 960) * fs * 1.3], [0, fs, H / 2 - fs * 675 - (cy - 540) * fs * 1.3]])
        fg = cv2.warpAffine(FG, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = a * (1 - fg[:, :, 3:4])
        # luciérnagas
        for (fx, fy, ph) in FLIES:
            b = max(0, math.sin(t * 2 + ph)) ** 3
            x = int((fx + math.sin(t * .7 + ph) * 40 - cx) * z + W / 2); y = int((fy + math.cos(t * .5 + ph) * 25 - cy) * z + H / 2)
            if 0 < x < W and 0 < y < H and b > .05:
                cv2.circle(a, (x, y), 7, (120 * b, 230 * b, 255 * b), -1, cv2.LINE_AA)
        a = cv2.GaussianBlur(a, (0, 0), .6)
    else:
        c = CH[kind]
        bgm = view_map(cx - px * .8, cy, z * .97)
        a = rm(c['bg'], *bgm)
        if kind == 'eus':      # silueta lejana detrás de don Eusebio al final
            gal = ease((t - 20.4) / 1.0) * (1 - ease((t - 22.4) / .5)) * .8
            gx = (1330 - cx) * z + W / 2; gy = (660 - cy) * z + H / 2
            paste_rgba(a, cv2.GaussianBlur(GHOST, (0, 0), 9), gx, gy, gal * .55, .5 * z, (230, 215, 200))
            paste_rgba(a, GHOST, gx, gy, gal, .5 * z)
        a = cv2.GaussianBlur(a, (0, 0), 2)
        # personaje: respira y se mece un poco
        br = 1 + .006 * math.sin(t * 2.2); rot = .5 * math.sin(t * .8)
        Mc = cv2.getRotationMatrix2D((cx, 1080), rot, z * br)
        Mc[0, 2] += W / 2 - cx; Mc[1, 2] += H / 2 - cy + (1080 - 1080 * br) * 0
        ci = cv2.warpAffine(char_frame(kind, t), Mc, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        cm = cv2.warpAffine(c['mask'], Mc, (W, H), flags=cv2.INTER_LINEAR)[:, :, None]
        # luz de luna en el borde (arriba a la derecha) + luz cálida del farol desde abajo a la izquierda
        sh = np.float32([[1, 0, -9], [0, 1, 7]])
        rim = np.clip(cm - cv2.warpAffine(cm, sh, (W, H))[:, :, None], 0, 1)
        lt = lantern(t)
        ci = ci * (.86 + .0) + WARM * np.array([30, 85, 170], np.float32) * lt * .55
        ci = ci + rim * np.array([210, 190, 160], np.float32) * .55
        a = a * (1 - cm) + ci * cm
        a += WARM * np.array([10, 30, 60], np.float32) * lt * .5
    # niebla en dos capas que se desplazan
    for j, fg_ in enumerate(FOG):
        off = int((t * (28 + j * 22) + j * 300) % W)
        f = fg_[:H, off:off + W] * (.18 if j == 0 else .12)
        if kind == 'mangle': f = f * (1.6 if 5 < t < 10 else 1)
        a = a * (1 - f[:, :, None]) + f[:, :, None] * np.array([175, 160, 140], np.float32)
    # polvo/mosquitos
    for (x0, y0, r, vx, vy) in PART:
        x = int((x0 + vx * t * 6) % W); y = int((y0 + vy * t * 6) % H)
        cv2.circle(a, (x, y), max(1, int(r)), (150, 160, 170), -1, cv2.LINE_AA)
    a = grade(a, t, i)
    # fundidos
    if t < .6: a *= ease(t / .6)
    if t > T_END - .5: a *= 1 - ease((t - (T_END - .5)) / .5)
    for t0 in (10.45, 13.0):
        if abs(t - t0) < .12: a *= .35 + abs(t - t0) / .12 * .65
    a = np.clip(a, 0, 255).astype(np.uint8)
    tl = text_layer(t)
    al = tl[:, :, 3:4].astype(np.float32) / 255
    a = (a * (1 - al) + tl[:, :, :3] * 1.0).astype(np.uint8)
    return a

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[2:]]:
            cv2.imwrite(f'st_{t:05.2f}.jpg', frame(t, int(t * FPS)))
        sys.exit()
    n = int(T_END * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-t', str(T_END), '-i', AUDIO, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'prueba_novela_tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.ascontiguousarray(frame(i / FPS, i)).tobytes())
    p.stdin.close(); p.wait()
    os.replace('prueba_novela_tmp.mp4', 'prueba_novela.mp4')
