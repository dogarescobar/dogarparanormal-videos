#!/bin/sh
# Baja Qwen-Image (Apache 2.0) + Lightning y corre la prueba. ComfyUI ya debe estar arriba (setup.sh).
cd /workspace/m; export HF_HUB_ENABLE_HF_TRANSFER=1 HF_XET_HIGH_PERFORMANCE=1
hf download Comfy-Org/Qwen-Image_ComfyUI split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors split_files/vae/qwen_image_vae.safetensors --local-dir /workspace/m
hf download lightx2v/Qwen-Image-Lightning Qwen-Image-Lightning-8steps-V1.0.safetensors --local-dir /workspace/m/loras
ln -sf /workspace/m/split_files/diffusion_models/* models/diffusion_models/
ln -sf /workspace/m/split_files/vae/* models/vae/
ln -sf /workspace/m/split_files/text_encoders/* models/text_encoders/
ln -sf /workspace/m/loras/*.safetensors models/loras/
echo QDL
B=https://raw.githubusercontent.com/dogarescobar/dogarparanormal-videos/main/wantest
cd /workspace/in && curl -sfo run_qwen.py $B/run_qwen.py && curl -sfo qwen.json $B/qwen_mc22.json && python3 run_qwen.py qwen.json
