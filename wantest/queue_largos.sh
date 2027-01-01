#!/bin/sh
# Baja imagenes de shots_redo_e033/e035, renombra y encola run_wan2 tras terminar el lote actual.
cd /workspace/in
B=https://raw.githubusercontent.com/dogarescobar/dogarparanormal-videos/main/wantest
curl -sfo shots_e033r.json $B/shots_redo_e033.json
curl -sfo shots_e035r.json $B/shots_redo_e035.json
python3 - <<'PY'
import json, os, urllib.request
B='https://raw.githubusercontent.com/dogarescobar/dogarparanormal-videos/main/wantest'
for f in ['shots_e033r.json','shots_e035r.json']:
    d=json.load(open(f))
    for s in d:
        dst=f"/workspace/in/{s['dia']}_{s['name']}.png"
        if not os.path.exists(dst): urllib.request.urlretrieve(f"{B}/{s['dia']}/{s['name']}.png", dst)
        s['img']=dst; s['name']=f"{s['dia']}_{s['name']}"
    json.dump(d,open(f,'w'))
print('IMGOK')
PY
while pgrep -f "run_wan2.py shots.json" >/dev/null; do sleep 5; done
python3 run_wan2.py shots_e033r.json > /workspace/run_e033.log 2>&1
python3 run_wan2.py shots_e035r.json > /workspace/run_e035.log 2>&1
