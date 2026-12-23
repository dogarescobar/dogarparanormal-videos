# Prueba de estilo: apertura de "Lo que duerme bajo el manglar" (0–23 s) con el motor de recortes.
import math, random, subprocess, sys
import numpy as np, cairocffi as cairo
import rig

W, H, FPS = 1920, 1080, 24
T_END = 23.2
WW, WH, BS = 2600, 1200, 2          # mundo y escala del fondo prerenderizado
GROUND = 860                         # línea de la orilla
rms = np.load('rms.npy')

# ------------------------------------------------------------------ fondo
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW * BS, WH * BS)
    cr = cairo.Context(s); cr.scale(BS, BS)
    g = cairo.LinearGradient(0, 0, 0, 700)
    g.add_color_stop_rgb(0, .03, .05, .12); g.add_color_stop_rgb(1, .10, .15, .26)
    cr.set_source(g); cr.rectangle(0, 0, WW, WH); cr.fill()
    rnd = random.Random(3)
    for _ in range(160):
        cr.arc(rnd.uniform(0, WW), rnd.uniform(0, 520), rnd.uniform(.6, 1.8), 0, 6.3)
        cr.set_source_rgba(1, 1, .95, rnd.uniform(.3, .9)); cr.fill()
    # luna con halo
    for r, a in ((190, .05), (130, .08), (95, .12)):
        cr.arc(1900, 210, r, 0, 6.3); cr.set_source_rgba(.85, .9, 1, a); cr.fill()
    cr.arc(1900, 210, 70, 0, 6.3); cr.set_source_rgb(.93, .94, .88); cr.fill()
    # agua
    g = cairo.LinearGradient(0, 640, 0, WH)
    g.add_color_stop_rgb(0, .07, .11, .18); g.add_color_stop_rgb(1, .02, .04, .07)
    cr.set_source(g); cr.rectangle(0, 640, WW, WH - 640); cr.fill()
    for k in range(40):   # reflejo de la luna
        y = 660 + k * 13; w = 160 - k * 2.5 + rnd.uniform(-30, 30)
        cr.rectangle(1900 - w / 2 + rnd.uniform(-15, 15), y, w, 3)
        cr.set_source_rgba(.8, .85, .9, .35 - k * .007); cr.fill()
    # manglar lejano (siluetas)
    def mangrove(x, base, h, sc, col):
        cr.set_source_rgba(*col)
        for i in range(7):     # raíces en arco
            rx = x + (i - 3) * 26 * sc
            cr.move_to(x + (i - 3) * 6 * sc, base - h * .35)
            cr.curve_to(rx, base - h * .2, rx + 10 * sc, base - 10, rx + 14 * sc, base)
            cr.set_line_width(5 * sc); cr.stroke()
        cr.move_to(x - 8 * sc, base - h * .35); cr.line_to(x - 5 * sc, base - h * .8); cr.line_to(x + 5 * sc, base - h * .8); cr.line_to(x + 8 * sc, base - h * .35)
        cr.fill()
        for j in range(9):
            cr.arc(x + rnd.uniform(-70, 70) * sc, base - h * .85 + rnd.uniform(-45, 30) * sc, rnd.uniform(35, 60) * sc, 0, 6.3); cr.fill()
    for x in range(-60, WW + 100, 150):
        mangrove(x + rnd.uniform(-30, 30), 655, rnd.uniform(170, 260), .8, (.03, .06, .07, 1))
    # orilla de barro (izquierda) que baja al agua
    cr.move_to(0, GROUND - 40); cr.curve_to(500, GROUND - 60, 1000, GROUND - 40, 1250, GROUND)
    cr.curve_to(1350, GROUND + 30, 1420, GROUND + 120, 1480, WH); cr.line_to(0, WH); cr.close_path()
    g = cairo.LinearGradient(0, GROUND - 60, 0, WH); g.add_color_stop_rgb(0, .16, .13, .1); g.add_color_stop_rgb(1, .06, .05, .04)
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(.02, .02, .02); cr.set_line_width(5); cr.stroke()
    # árboles grandes del primer plano a los lados
    for x, sc in ((80, 1.9), (2450, 2.1)):
        mangrove(x, GROUND + 80, 520, sc, (.02, .035, .04, 1))
    # carpa
    cr.move_to(330, GROUND - 40); cr.line_to(470, GROUND - 230); cr.line_to(640, GROUND - 40); cr.close_path()
    cr.set_source_rgb(.30, .33, .22); cr.fill_preserve(); cr.set_source_rgb(.02, .02, .02); cr.set_line_width(5); cr.stroke()
    cr.move_to(470, GROUND - 230); cr.line_to(440, GROUND - 40); cr.line_to(510, GROUND - 40); cr.close_path()
    cr.set_source_rgb(.12, .12, .08); cr.fill()
    # canoa en la orilla
    cr.move_to(1050, GROUND + 40); cr.curve_to(1120, GROUND + 75, 1300, GROUND + 75, 1360, GROUND + 30)
    cr.line_to(1340, GROUND + 15); cr.line_to(1070, GROUND + 25); cr.close_path()
    cr.set_source_rgb(.26, .16, .09); cr.fill_preserve(); cr.set_source_rgb(.02, .02, .02); cr.set_line_width(4); cr.stroke()
    # tronco donde se sienta
    cr.save(); cr.translate(650, GROUND - 52); cr.scale(1, .45); cr.arc(0, 0, 60, 0, 6.3); cr.restore()
    cr.set_source_rgb(.25, .17, .1); cr.fill_preserve(); cr.set_source_rgb(.02, .02, .02); cr.set_line_width(4); cr.stroke()
    # farol
    cr.rectangle(700, GROUND - 95, 26, 36); cr.set_source_rgb(1, .78, .35); cr.fill_preserve()
    cr.set_source_rgb(.05, .04, .03); cr.set_line_width(4); cr.stroke()
    return s

BG = build_bg()

# ------------------------------------------------------------------ reparto
nar = rig.Char('narrador', skin=(.36, .23, .15), shirt=(.55, .5, .33), pants=(.22, .21, .2), strap=True,
               init=dict(x=640, y=GROUND - 30, crouch=1, lsh=20, lel=-70, rsh=25, rel=-70, lean=8, lookx=-.5, eye=.9))
eus = rig.Char('eusebio', skin=(.30, .19, .12), shirt=(.86, .85, .8), pants=(.28, .26, .2), hat=(.78, .64, .38), old=True,
               init=dict(x=-200, y=GROUND - 30, brow=.6))
mama = rig.Char('mama', skin=(.72, .78, .84), shirt=(.82, .88, .94), hair=(.25, .28, .32), long_hair=True, ghost=True,
                init=dict(x=1980, y=1010, face=-1, alpha=0, scale=.95, eye=.7, lsh=-10, rsh=10))
mama.talk = [(5.0, 6.9)]
eus.talk = [(17.6, 19.4), (20.4, 22.4)]

# S1: sentado junto al farol; voltea al agua; se levanta de golpe
nar.key(1.9, .6, hturn=.6, lookx=1, eye=1.1)
nar.key(2.4, .4, brow=.8)
nar.key(3.7, .35, 'back', crouch=0, lean=-4, lsh=-8, lel=10, rsh=8, rel=-10, eye=1.35, brow=1.3)
nar.key(4.3, .5, hturn=0, lean=6)
nar.shakes.append((3.9, 4.9, 1.6))
# S2: la mamá sube del agua y llama con la mano
mama.key(5.3, 1.0, 'out', alpha=.78, y=930)
for k, tt in enumerate((5.4, 5.75, 6.1, 6.45, 6.8)):
    mama.key(tt, .17, rsh=(95 if k % 2 == 0 else 70), rel=(60 if k % 2 == 0 else 20))
mama.key(7.3, .4, htilt=-8)
# S3: camina hacia el agua con la mano estirada
nar.key(7.6, .3, hturn=0, eye=1.05, brow=1.0, lean=4)
nar.key(10.3, 2.6, 'lin', x=930)
nar.key(8.4, .6, rsh=70, rel=-25, lookx=.6, looky=.2)
nar.key(9.4, .5, htilt=6, lsh=-15, lel=10)
# S4: primer plano: tristeza; mira abajo, labios que tiemblan
nar.key(10.9, .5, looky=.6, lookx=.2, eye=.75, brow=1.6, smile=-.9, htilt=-5)
nar.key(12.3, .5, looky=0, lookx=1, eye=1.0)
# S5: sigue hacia la orilla; don Eusebio corre y lo agarra del brazo
nar.key(15.5, 2.5, 'lin', x=1120)
nar.key(13.4, .4, rsh=85, rel=-10, looky=.1, brow=1.1, smile=-.3)
eus.key(13.2, .01, x=420)
eus.key(15.5, 2.0, 'out', x=950, lean=14)
eus.key(15.0, .4, rsh=60, rel=-20, brow=1.4, eye=1.3)
eus.key(15.6, .2, 'snap', rsh=88, rel=-4, lean=-6)
nar.key(15.75, .25, 'snap', x=1095, lean=-10, rsh=60, eye=1.4, brow=1.5, crouch=.15)
nar.key(16.3, .05, face=-1, hturn=0, lookx=.4)
nar.key(16.6, .4, lean=0, crouch=0, rsh=12, rel=-8)
nar.shakes.append((15.7, 16.2, 4))
eus.key(16.8, .5, lean=0, rsh=40, rel=-30)
# S6: don Eusebio habla: niega con la cabeza y señala el agua
for k, tt in enumerate(np.arange(17.8, 19.4, .3)):
    eus.key(float(tt), .15, htilt=(7 if k % 2 == 0 else -7))
eus.key(19.6, .2, htilt=0)
eus.key(19.9, .3, 'back', lsh=-20, lel=10, rsh=100, rel=-5, lookx=1, brow=1.8, eye=1.4, lean=4)
eus.key(20.6, .35, lookx=-1, hturn=-.2, brow=1.5)
eus.key(21.6, .4, rsh=40, rel=-60, htilt=-4)
nar.key(19.9, .3, hturn=.5, lookx=1, eye=1.4, brow=1.6)
nar.key(21.0, .4, hturn=0, lookx=-1)
nar.shakes.append((20.5, 23, 1.2))
mama.key(13.0, .01, alpha=0, y=1050)
mama.key(20.0, 1.2, 'out', alpha=.35, y=960, x=2050)
mama.key(22.6, .5, 'in', alpha=0, y=1040)

# ------------------------------------------------------------------ planos
# (t0, t1, (cx0,cy0,z0), (cx1,cy1,z1), personajes a dibujar)
SHOTS = [
    (0.0, 5.0,  (1150, 640, .92), (760, 700, 1.15)),
    (5.0, 7.4,  (1975, 740, 1.5), (1975, 700, 1.8)),
    (7.4, 10.4, (840, 640, 1.55), (960, 640, 1.65)),
    (10.4, 13.0,(930, 520, 2.7), (930, 505, 3.1)),
    (13.0, 17.6,(880, 650, 1.05), (1040, 650, 1.30)),
    (17.6, 20.4,(1020, 600, 1.75), (1010, 600, 1.9)),
    (20.4, T_END,(980, 590, 1.95), (955, 520, 2.8)),
]
SHAKE = [(15.65, 16.1, 14), (20.4, 20.7, 6)]

def cam(t):
    for t0, t1, a, b in SHOTS:
        if t0 <= t < t1:
            u = rig.ease((t - t0) / (t1 - t0), 'io')
            cx, cy, z = [a[i] + (b[i] - a[i]) * u for i in range(3)]
            cx += math.sin(t * 1.3) * 4 + math.sin(t * 2.9) * 2; cy += math.sin(t * 1.7) * 3
            for s0, s1, amp in SHAKE:
                if s0 <= t <= s1:
                    k = (1 - (t - s0) / (s1 - s0)) * amp; cx += math.sin(t * 77) * k; cy += math.cos(t * 91) * k
            hw, hh = W / 2 / z, H / 2 / z
            cx = min(max(cx, hw), WW - hw); cy = min(max(cy, hh), WH - hh)
            return cx, cy, z
    return SHOTS[-1][3]

def mouth_for(ch, t):
    for a, b in ch.talk:
        if a <= t <= b:
            i = int(t * FPS); v = float(np.mean(rms[max(0, i - 1):i + 2]))
            m = min(1.0, max(0.0, (v - 0.025) * 11))
            return round(m * 3) / 3       # 4 posiciones de boca, como en la TV
    return 0.0

def ripples(cr, t):
    for x, y, t0 in ((1980, 960, 5.0), (1980, 960, 5.9), (1980, 960, 6.8), (1250, 900, 15.6), (2050, 975, 20.2), (2050, 975, 21.4)):
        a = t - t0
        if 0 < a < 2.5:
            cr.save(); cr.translate(x, y); cr.scale(1, .25)
            cr.arc(0, 0, 40 + a * 120, 0, 6.3); cr.restore()
            cr.set_source_rgba(.75, .85, .95, .35 * (1 - a / 2.5)); cr.set_line_width(3); cr.stroke()

FOG = [(random.Random(i).uniform(0, WW), random.Random(i + 9).uniform(600, 1000), random.Random(i + 5).uniform(150, 320)) for i in range(10)]

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cx, cy, z = cam(t)
    cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-cx, -cy)
    cr.save(); cr.scale(1 / BS, 1 / BS); cr.set_source_surface(BG, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()
    ripples(cr, t)
    rig.draw_char(cr, mama, t, mouth_for(mama, t))
    for ch in (eus, nar):
        rig.draw_char(cr, ch, t, mouth_for(ch, t))
    # luz del farol (cálida) y niebla
    g = cairo.RadialGradient(713, GROUND - 80, 10, 713, GROUND - 80, 420)
    g.add_color_stop_rgba(0, 1, .7, .3, .28); g.add_color_stop_rgba(1, 1, .6, .2, 0)
    cr.set_source(g); cr.set_operator(cairo.OPERATOR_ADD); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
    for i, (fx, fy, fr) in enumerate(FOG):
        x = (fx + t * (12 + i * 3)) % (WW + 400) - 200
        g = cairo.RadialGradient(x, fy, 0, x, fy, fr * 1.6)
        g.add_color_stop_rgba(0, .6, .68, .78, .10); g.add_color_stop_rgba(1, .6, .68, .78, 0)
        cr.set_source(g); cr.paint()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[:, :, :3].astype(np.float32)
    # luz de luna: tinte azul nocturno + viñeta
    a *= GRADE
    return np.clip(a, 0, 255).astype(np.uint8)

yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.38 * (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
GRADE = (np.clip(vig, .45, 1)[:, :, None] * np.array([1.05, .93, .86], np.float32)).astype(np.float32)  # BGR

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        import cv2
        for t in [float(x) for x in sys.argv[2:]]:
            cv2.imwrite(f'st_{t:05.2f}.jpg', frame(t))
        sys.exit()
    n = int(T_END * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-ss', '0', '-t', str(T_END), '-i', 'a60.wav',
                          '-vf', "drawtext=fontfile=/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf:text='FICCIÓN · ANIMACIÓN CON IA':fontsize=30:fontcolor=0xF2C230:x=40:y=34",
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-shortest', '-movflags', '+faststart', 'prueba_manglar_tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.ascontiguousarray(frame(i / FPS)).tobytes())
    p.stdin.close(); p.wait()
    import os; os.replace('prueba_manglar_tmp.mp4', 'prueba_manglar.mp4')
