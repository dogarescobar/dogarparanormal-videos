#!/usr/bin/env python3
"""Genera clips Wan 2.2 i2v (A14B fp8 + LightX2V 4 pasos) via la API local de ComfyUI.
Uso: python3 run_wan.py shots.json   -> /workspace/out/<name>.mp4 y tiempos en /workspace/out/log.json
"""
import json, sys, time, os, glob, subprocess, urllib.request, uuid

API = 'http://127.0.0.1:8188'
OUT = '/workspace/out'; os.makedirs(OUT, exist_ok=True)
M = os.environ.get('WAN_MODELS', '/workspace/m/models')
COUT = os.environ.get('COMFY_OUT', '/opt/comfyui-baked/output')

def find(sub, key):
    fs = [os.path.relpath(f, f'{M}/{sub}') for f in glob.glob(f'{M}/{sub}/**/*', recursive=True) if key in os.path.basename(f)]
    if not fs: raise SystemExit(f'falta modelo {sub} {key}')
    return fs[0]

NEG = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，"
       "多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走, "
       "text, watermark, morphing, extra limbs, deformed face, camera shake")

def post(path, data, ctype='application/json'):
    req = urllib.request.Request(API + path, data=data, headers={'Content-Type': ctype})
    return json.loads(urllib.request.urlopen(req).read())

def upload(img):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{os.path.basename(img)}"\r\n'
            'Content-Type: image/png\r\n\r\n').encode() + open(img, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    return post('/upload/image', body, f'multipart/form-data; boundary={b}')['name']

def graph(img, prompt, w, h, frames, seed, name):
    hi, lo = find('diffusion_models', 'high_noise'), find('diffusion_models', 'low_noise')
    lhi, llo = find('loras', 'high_noise_lora'), find('loras', 'low_noise_lora')
    return {
      '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': hi, 'weight_dtype': 'default'}},
      '2': {'class_type': 'UNETLoader', 'inputs': {'unet_name': lo, 'weight_dtype': 'default'}},
      '3': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': lhi, 'strength_model': 1.0}},
      '4': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['2', 0], 'lora_name': llo, 'strength_model': 1.0}},
      '5': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['3', 0], 'shift': 5.0}},
      '6': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['4', 0], 'shift': 5.0}},
      '7': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': find('text_encoders', 'umt5'), 'type': 'wan'}},
      '8': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': prompt}},
      '9': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': NEG}},
      '10': {'class_type': 'VAELoader', 'inputs': {'vae_name': find('vae', 'wan_2.1_vae')}},
      '11': {'class_type': 'LoadImage', 'inputs': {'image': img}},
      '12': {'class_type': 'WanImageToVideo', 'inputs': {'positive': ['8', 0], 'negative': ['9', 0], 'vae': ['10', 0],
              'start_image': ['11', 0], 'width': w, 'height': h, 'length': frames, 'batch_size': 1}},
      '13': {'class_type': 'KSamplerAdvanced', 'inputs': {'model': ['5', 0], 'add_noise': 'enable', 'noise_seed': seed, 'steps': 4,
              'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['12', 0], 'negative': ['12', 1],
              'latent_image': ['12', 2], 'start_at_step': 0, 'end_at_step': 2, 'return_with_leftover_noise': 'enable'}},
      '14': {'class_type': 'KSamplerAdvanced', 'inputs': {'model': ['6', 0], 'add_noise': 'disable', 'noise_seed': seed, 'steps': 4,
              'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['12', 0], 'negative': ['12', 1],
              'latent_image': ['13', 0], 'start_at_step': 2, 'end_at_step': 10000, 'return_with_leftover_noise': 'disable'}},
      '15': {'class_type': 'VAEDecode', 'inputs': {'samples': ['14', 0], 'vae': ['10', 0]}},
      '16': {'class_type': 'SaveImage', 'inputs': {'images': ['15', 0], 'filename_prefix': f'wan_{name}'}},
    }

def run(shot):
    t0 = time.time()
    img = upload(shot['img'])
    pid = post('/prompt', json.dumps({'prompt': graph(img, shot['prompt'], shot.get('w', 480), shot.get('h', 832),
               shot.get('frames', 81), shot.get('seed', 47), shot['name'])}).encode())['prompt_id']
    while True:
        time.sleep(3)
        h = json.loads(urllib.request.urlopen(f'{API}/history/{pid}').read())
        if pid in h:
            st = h[pid].get('status', {})
            if st.get('status_str') == 'error': raise SystemExit(json.dumps(st)[:2000])
            if st.get('completed'): break
    files = sorted(glob.glob(f'{COUT}/wan_{shot["name"]}_*.png'))
    d = f'/tmp/fr_{shot["name"]}'; os.makedirs(d, exist_ok=True)
    for i, f in enumerate(files): os.replace(f, f'{d}/{i:04d}.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '16', '-i', f'{d}/%04d.png',
                    '-c:v', 'libx264', '-crf', os.environ.get('WAN_CRF', '18'), '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{OUT}/{shot["name"]}.mp4'], check=True)
    return {'name': shot['name'], 'seg': round(time.time() - t0, 1), 'frames': len(files)}

if __name__ == '__main__':
    log = []
    for s in json.load(open(sys.argv[1])):
        if os.environ.get('WAN_SKIP') and os.path.exists(f"{OUT}/{s['name']}.mp4"): continue
        r = run(s); log.append(r); print(json.dumps(r), flush=True)
        json.dump(log, open(f'{OUT}/log.json', 'w'))
    print('LISTO', flush=True)
