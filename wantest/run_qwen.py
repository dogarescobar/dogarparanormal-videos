#!/usr/bin/env python3
"""Prueba A/B: genera imagenes con Qwen-Image (Apache 2.0) + Lightning 8 pasos via ComfyUI local.
Uso: python3 run_qwen.py qwen.json -> /workspace/qout/<name>.png y /workspace/qout/log.json"""
import json, sys, time, os, glob, urllib.request
API='http://127.0.0.1:8188'; OUT='/workspace/qout'; os.makedirs(OUT, exist_ok=True)
M='/workspace/m/models'; COUT='/opt/comfyui-baked/output'
def find(sub,key):
    fs=[os.path.relpath(f,f'{M}/{sub}') for f in glob.glob(f'{M}/{sub}/**/*',recursive=True) if key in os.path.basename(f)]
    if not fs: raise SystemExit(f'falta {sub} {key}')
    return fs[0]
def post(d): 
    r=urllib.request.Request(API+'/prompt',data=json.dumps({'prompt':d}).encode(),headers={'Content-Type':'application/json'})
    return json.loads(urllib.request.urlopen(r).read())['prompt_id']
def g(p,seed,name,w,h):
    return {
    '1':{'class_type':'UNETLoader','inputs':{'unet_name':find('diffusion_models','qwen_image_fp8'),'weight_dtype':'default'}},
    '2':{'class_type':'LoraLoaderModelOnly','inputs':{'model':['1',0],'lora_name':find('loras','Qwen-Image-Lightning-8steps'),'strength_model':1.0}},
    '3':{'class_type':'ModelSamplingAuraFlow','inputs':{'model':['2',0],'shift':3.1}},
    '4':{'class_type':'CLIPLoader','inputs':{'clip_name':find('text_encoders','qwen_2.5_vl'),'type':'qwen_image'}},
    '5':{'class_type':'CLIPTextEncode','inputs':{'clip':['4',0],'text':p}},
    '6':{'class_type':'CLIPTextEncode','inputs':{'clip':['4',0],'text':'text, letters, watermark, blurry, deformed'}},
    '7':{'class_type':'VAELoader','inputs':{'vae_name':find('vae','qwen_image_vae')}},
    '8':{'class_type':'EmptySD3LatentImage','inputs':{'width':w,'height':h,'batch_size':1}},
    '9':{'class_type':'KSampler','inputs':{'model':['3',0],'seed':seed,'steps':8,'cfg':1.0,'sampler_name':'euler','scheduler':'simple','positive':['5',0],'negative':['6',0],'latent_image':['8',0],'denoise':1.0}},
    '10':{'class_type':'VAEDecode','inputs':{'samples':['9',0],'vae':['7',0]}},
    '11':{'class_type':'SaveImage','inputs':{'images':['10',0],'filename_prefix':f'qw_{name}'}}}
log=[]
for s in json.load(open(sys.argv[1])):
    t=time.time(); pid=post(g(s['prompt'],s.get('seed',7),s['name'],s.get('w',928),s.get('h',1664)))
    while True:
        time.sleep(2); h=json.loads(urllib.request.urlopen(f'{API}/history/{pid}').read())
        if pid in h:
            st=h[pid].get('status',{})
            if st.get('status_str')=='error': raise SystemExit(json.dumps(st)[:1500])
            if st.get('completed'): break
    f=sorted(glob.glob(f'{COUT}/qw_{s["name"]}_*.png'))[-1]; __import__("shutil").move(f,f'{OUT}/{s["name"]}.png')
    r={'name':s['name'],'seg':round(time.time()-t,1)}; log.append(r); print(json.dumps(r),flush=True)
    json.dump(log,open(f'{OUT}/log.json','w'))
print('QLISTO',flush=True)
