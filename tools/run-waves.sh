#!/bin/bash
cd ~/workspace/bbb-casa-3d
for W in 13 14 15 16; do
python3 - <<EOF
import json,os,re,glob
done=set()
for p in glob.glob('docs/wave*/*.md'):
    m=re.search(r'(100[0-9a-f]{5})\.md',p)
    if m: done.add(m.group(1))
out=[]
for game in ['bbb-3d','casa-dos-artistas']:
    scored=[]
    for f in os.listdir(os.path.expanduser(f'~/workspace/{game}/decomp')):
        if not f.endswith('.c') or f[:-2] in done: continue
        code=open(os.path.expanduser(f'~/workspace/{game}/decomp/{f}')).read()
        if len(code)<1200: continue
        dat=len(set(re.findall(r'DAT_10[0-9a-f]{6}\b',code)))
        scored.append((dat,len(code),f))
    scored.sort(reverse=True)
    for dat,sz,f in scored[:24]:
        out.append({"name":f"{game[:3]}-{f[:-2]}","outfile":f"docs/wave$W/{game[:3]}-{f[:-2]}.md","input":f"~/workspace/{game}/decomp/{f}",
          "brief":"Traduza esta função decompilada (Ghidra) de jogo Blitz3D (BBB3D/Casa dos Artistas) para relatório legível em português: nome provável, parâmetros, passo a passo, globais/estruturas (offsets), chamadas importantes e pseudocódigo limpo no fim. Marque inferências."})
os.makedirs('docs/wave$W',exist_ok=True)
json.dump(out,open('tools/tasks-wave$W.json','w'),ensure_ascii=False)
print('wave $W',len(out),'total',len(done))
EOF
python3 tools/beam-swarm.py tools/tasks-wave$W.json --parallel 16 --route freeai --model cheaperinference/beam-contributor > /tmp/wave$W.log 2>&1
git add -A && git commit -q -m "onda $W beam embed" && echo "wave $W commitada $(ls docs/wave$W/*.md | wc -l)"
done
