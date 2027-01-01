#!/bin/sh
# Uso: sh setup.sh <shots.json> <carpetas separadas por coma>
set -e
SH=$1; DIRS=$2
mkdir -p /workspace/m /workspace/in /workspace/out
cd /workspace/m
export HF_HUB_ENABLE_HF_TRANSFER=1 HF_XET_HIGH_PERFORMANCE=1
R=Comfy-Org/Wan_2.2_ComfyUI_Repackaged
hf download $R split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors split_files/vae/wan_2.1_vae.safetensors --local-dir /workspace/m &
hf download Comfy-Org/Wan_2.1_ComfyUI_repackaged split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors --local-dir /workspace/m &
hf download lightx2v/Wan2.2-Distill-Loras wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors --local-dir /workspace/m/loras &
B=https://raw.githubusercontent.com/dogarescobar/dogarparanormal-videos/main/wantest
cd /workspace/in
curl -sfo run_wan.py $B/run_wan.py; curl -sfo run_wan2.py $B/run_wan2.py; curl -sfo shots.json $B/$SH
python3 - "$DIRS" <<'PY'
import json,sys,urllib.request
B='https://raw.githubusercontent.com/dogarescobar/dogarparanormal-videos/main/wantest'
for s in json.load(open('shots.json')):
    urllib.request.urlretrieve(f"{B}/{s['dia']}/{s['name']}.png", s['img'])
PY
wait
echo DLDONE
cd /workspace/m && mkdir -p models/diffusion_models models/vae models/text_encoders models/loras
ln -sf /workspace/m/split_files/diffusion_models/* models/diffusion_models/
ln -sf /workspace/m/split_files/vae/* models/vae/
ln -sf /workspace/m/split_files/text_encoders/* models/text_encoders/
ln -sf /workspace/m/loras/*.safetensors models/loras/
printf 'w:\n  base_path: /workspace/m/models\n  diffusion_models: diffusion_models\n  vae: vae\n  text_encoders: text_encoders\n  loras: loras\n' > extra.yaml
cd /opt/comfyui-baked && nohup python3 main.py --listen 127.0.0.1 --port 8188 --extra-model-paths-config /workspace/m/extra.yaml > /workspace/m/comfy.log 2>&1 &
for i in $(seq 1 60); do curl -s 127.0.0.1:8188/system_stats >/dev/null && break; sleep 2; done
echo COMFYUP
cd /workspace/in && python3 run_wan2.py shots.json
