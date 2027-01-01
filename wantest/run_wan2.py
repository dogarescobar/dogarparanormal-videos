#!/usr/bin/env python3
"""Wan 2.2 i2v con QC automático de movimiento (regla 1-ene-2027).
Cada shot puede traer 'variants': lista de {prompt, seed, steps, split, lhi}. Se prueban en orden
hasta que el movimiento (ffmpeg scale=160, tblend difference, YAVG promedio) sea >= MIN_MOTION.
Si ninguno llega, se queda el de mayor movimiento. Cada intento queda en /workspace/out/<name>_aN.mp4
y el elegido en /workspace/out/<name>.mp4. Log en /workspace/out/log2.json.
Uso: python3 run_wan2.py shots.json
"""
import json, sys, time, os, glob, subprocess, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_wan as RW

OUT = RW.OUT
MIN = float(os.environ.get('MIN_MOTION', '0.6'))

def graph2(img, v, w, h, frames, name):
    g = RW.graph(img, v['prompt'], w, h, frames, v.get('seed', 47), name)
    steps = v.get('steps', 4); split = v.get('split', steps // 2)
    g['13']['inputs'].update(steps=steps, end_at_step=split)
    g['14']['inputs'].update(steps=steps, start_at_step=split)
    g['3']['inputs']['strength_model'] = v.get('lhi', 1.0)
    return g

def motion(path):
    r = subprocess.run(['ffmpeg', '-i', path, '-vf', 'scale=160:-1,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG',
                        '-f', 'null', '-'], capture_output=True, text=True)
    v = [float(x) for x in re.findall(r'YAVG=([0-9.]+)', r.stderr)]
    return round(sum(v) / len(v), 3) if v else 0.0

def gen(shot, v, tag):
    t0 = time.time()
    img = RW.upload(shot['img'])
    name = f"{shot['name']}_{tag}"
    pid = RW.post('/prompt', json.dumps({'prompt': graph2(img, v, shot.get('w', 480), shot.get('h', 832),
                  shot.get('frames', 81), name)}).encode())['prompt_id']
    import urllib.request
    while True:
        time.sleep(3)
        hh = json.loads(urllib.request.urlopen(f'{RW.API}/history/{pid}').read())
        if pid in hh:
            st = hh[pid].get('status', {})
            if st.get('status_str') == 'error': raise SystemExit(json.dumps(st)[:2000])
            if st.get('completed'): break
    files = sorted(glob.glob(f'{RW.COUT}/wan_{name}_*.png'))
    d = f'/tmp/fr_{name}'; os.makedirs(d, exist_ok=True)
    for i, f in enumerate(files): os.replace(f, f'{d}/{i:04d}.png')
    out = f'{OUT}/{name}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '16', '-i', f'{d}/%04d.png', '-c:v', 'libx264',
                    '-crf', os.environ.get('WAN_CRF', '18'), '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], check=True)
    shutil.rmtree(d, ignore_errors=True)
    return out, round(time.time() - t0, 1)

if __name__ == '__main__':
    log = []
    lp = f'{OUT}/log2.json'
    if os.path.exists(lp): log = json.load(open(lp))
    done = {e['name'] for e in log}
    for s in json.load(open(sys.argv[1])):
        if s['name'] in done: continue
        vs = s.get('variants') or [{'prompt': s['prompt'], 'seed': s.get('seed', 47)}]
        best = None; tries = []
        for i, v in enumerate(vs):
            out, seg = gen(s, v, f'a{i}')
            m = motion(out); tries.append({'a': i, 'motion': m, 'seg': seg})
            print(json.dumps({'name': s['name'], 'a': i, 'motion': m, 'seg': seg}), flush=True)
            if best is None or m > best[1]: best = (out, m, i)
            if m >= MIN: break
        shutil.copy(best[0], f"{OUT}/{s['name']}.mp4")
        log.append({'name': s['name'], 'chosen': best[2], 'motion': best[1], 'tries': tries})
        json.dump(log, open(lp, 'w'))
    print('LISTO', flush=True)
