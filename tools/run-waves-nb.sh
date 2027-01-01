#!/bin/bash
cd ~/workspace/bbb-casa-3d
W=110
while true; do
python3 - <<EOF
import json,os,re,glob,sys
done=set()
for p in glob.glob('docs/wave*/*.md'):
    m=re.search(r'(100[0-9a-f]{5})\.md',p)
    if m: done.add(m.group(1))
out=[]; rest=0
for game in ['bbb-3d','casa-dos-artistas']:
    scored=[]
    for f in os.listdir(os.path.expanduser(f'~/workspace/{game}/decomp')):
        if not f.endswith('.c') or f[:-2] in done: continue
        sz=os.path.getsize(os.path.expanduser(f'~/workspace/{game}/decomp/{f}'))
        if sz<500: continue
        scored.append((sz,f))
    scored.sort(reverse=True); rest+=len(scored)
    for sz,f in scored[:36]:
        out.append({"name":f"{game[:3]}-{f[:-2]}","outfile":f"docs/wave$W/{game[:3]}-{f[:-2]}.md","input":f"~/workspace/{game}/decomp/{f}",
          "provider":"nemotron" if sz>=6000 else ("qwen" if sz>=2000 else "beam"),
          "brief":"Traduza esta função decompilada (Ghidra) de jogo Blitz3D (BBB3D/Casa dos Artistas) para relatório legível em português: nome provável, parâmetros, passo a passo, globais/estruturas (offsets), chamadas importantes e pseudocódigo limpo no fim. Marque inferências."})
print('wave $W itens',len(out),'restam>=500B',rest,'traduzidas',len(done))
if not out: sys.exit(3)
os.makedirs('docs/wave$W',exist_ok=True)
json.dump(out,open('tools/tasks-wave$W.json','w'),ensure_ascii=False)
EOF
[ $? -eq 3 ] && { echo "faixa >=500B zerada"; break; }
python3 tools/nemotron-beam-swarm.py tools/tasks-wave$W.json ~/workspace/bbb-casa-3d > /tmp/wave$W.log 2>&1
git add -A && git commit -q -m "onda $W ultra+qwen+beam" && echo "wave $W commitada $(ls docs/wave$W/*.md 2>/dev/null | wc -l)"
W=$((W+1))
done
