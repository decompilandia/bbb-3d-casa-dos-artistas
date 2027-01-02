#!/bin/bash
cd ~/workspace/bbb-casa-3d
W=230
while true; do
python3 - <<EOF
import json,os,re,glob,sys
# done por jogo (prefixo bbb/cas): enderecos iguais nos dois jogos nao se
# escondem mais (antes 69 funcoes restantes ficavam invisiveis ao loop)
done={'bbb':set(),'cas':set()}
for p in glob.glob('docs/wave*/*.md'):
    m=re.search(r'(bbb|cas)-(100[0-9a-f]{5})\.md',p)
    if m: done[m.group(1)].add(m.group(2))
out=[]; rest=0
for game in ['bbb-3d','casa-dos-artistas']:
    scored=[]
    for f in os.listdir(os.path.expanduser(f'~/workspace/{game}/decomp')):
        if not f.endswith('.c') or f[:-2] in done[game[:3]]: continue
        sz=os.path.getsize(os.path.expanduser(f'~/workspace/{game}/decomp/{f}'))
        if sz<0: continue
        scored.append((sz,f))
    scored.sort(reverse=True); rest+=len(scored)
    for i,(sz,f) in enumerate(scored[:36]):
        out.append({"name":f"{game[:3]}-{f[:-2]}","outfile":f"docs/wave$W/{game[:3]}-{f[:-2]}.md","input":f"~/workspace/{game}/decomp/{f}",
          "provider":"nemotron" if (i+$W)%2 else "beam",
          "brief":"Traduza esta função decompilada (Ghidra) de jogo Blitz3D (BBB3D/Casa dos Artistas) para relatório legível em português: nome provável, parâmetros, passo a passo, globais/estruturas (offsets), chamadas importantes e pseudocódigo limpo no fim. Marque inferências."})
print('wave $W itens',len(out),'restam',rest,'traduzidas',sum(len(v) for v in done.values()))
if not out: sys.exit(3)
os.makedirs('docs/wave$W',exist_ok=True)
json.dump(out,open('tools/tasks-wave$W.json','w'),ensure_ascii=False)
EOF
[ $? -eq 3 ] && { echo "faixa zerada (sem filtro de tamanho)"; break; }
python3 tools/nemotron-beam-swarm.py tools/tasks-wave$W.json ~/workspace/bbb-casa-3d > /tmp/wave$W.log 2>&1
git add -A && git commit -q -m "onda $W" && echo "wave $W commitada $(ls docs/wave$W/*.md 2>/dev/null | wc -l)"
W=$((W+1))
done
