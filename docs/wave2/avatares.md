# Inventário de Avatares — BBB 3D vs. Casa dos Artistas

## Escopo verificado
- `~/workspace/bbb-3d/installed/app/gfx/avatars`
- `~/workspace/casa-dos-artistas/installed/app/gfx/avatars`

Identificação de arquivo: `file` confirmou `*.b3d` como **Blitz3D Model, version 1**. Os `*.lod` do BBB foram reportados como `data` (formato não identificado automaticamente). As texturas são JPEG (`*_default.jpg`, `*_swimming.jpg`).

## BBB 3D — 13 personagens nomeados

| Personagem | Modelo | LOD | Texturas |
|---|---|---|---|
| barbara | barbara.b3d (71.009 B) | barbara.lod (10.113 B) | barbara_default.jpg, barbara_swimming.jpg |
| caio | caio.b3d (69.363 B) | caio.lod (8.965 B) | caio_default.jpg, caio_swimming.jpg |
| cynthia | cynthia.b3d (72.249 B) | cynthia.lod (10.139 B) | cynthia_default.jpg, cynthia_swimming.jpg |
| fabio | fabio.b3d (69.365 B) | fabio.lod (9.353 B) | fabio_default.jpg, fabio_swimming.jpg |
| ferreira | ferreira.b3d (69.371 B) | ferreira.lod (9.169 B) | ferreira_default.jpg, ferreira_swimming.jpg |
| francisco | francisco.b3d (69.645 B) | francisco.lod (9.177 B) | francisco_default.jpg, francisco_swimming.jpg |
| juliana | juliana.b3d (72.689 B) | juliana.lod (10.163 B) | juliana_default.jpg, juliana_swimming.jpg |
| karina | karina.b3d (71.671 B) | karina.lod (10.099 B) | karina_default.jpg, karina_swimming.jpg |
| patricia | patricia.b3d (70.859 B) | patricia.lod (9.929 B) | patricia_default.jpg, patricia_swimming.jpg |
| ricardo | ricardo.b3d (69.654 B) | ricardo.lod (9.009 B) | ricardo_default.jpg, ricardo_swimming.jpg |
| viktor | viktor.b3d (69.655 B) | viktor.lod (8.953 B) | viktor_default.jpg, viktor_swimming.jpg |
| walkiria | walkiria.b3d (71.699 B) | walkiria.lod (10.425 B) | walkiria_default.jpg, walkiria_swimming.jpg |

Contagem BBB: 13 `.b3d`, 13 `.lod`, 26 `.jpg` (13 default + 13 swimming). Total 52 arquivos.

## Casa dos Artistas — 14 personagens genéricos

| Personagem | Modelo | Texturas |
|---|---|---|
| player01 | player01.b3d (72.703 B) | player01_default.jpg, player01_swimming.jpg |
| player02 | player02.b3d (70.327 B) | player02_default.jpg, player02_swimming.jpg |
| player03 | player03.b3d (72.479 B) | player03_default.jpg, player03_swimming.jpg |
| player04 | player04.b3d (70.076 B) | player04_default.jpg, player04_swimming.jpg |
| player05 | player05.b3d (73.015 B) | player05_default.jpg, player05_swimming.jpg |
| player06 | player06.b3d (70.107 B) | player06_default.jpg, player06_swimming.jpg |
| player07 | player07.b3d (73.015 B) | player07_default.jpg, player07_swimming.jpg |
| player08 | player08.b3d (70.192 B) | player08_default.jpg, player08_swimming.jpg |
| player09 | player09.b3d (72.875 B) | player09_default.jpg, player09_swimming.jpg |
| player10 | player10.b3d (69.910 B) | player10_default.jpg, player10_swimming.jpg |
| player11 | player11.b3d (73.810 B) | player11_default.jpg, player11_swimming.jpg |
| player12 | player12.b3d (70.161 B) | player12_default.jpg, player12_swimming.jpg |
| player13 | player13.b3d (71.570 B) | player13_default.jpg, player13_swimming.jpg |
| player14 | player14.b3d (69.968 B) | player14_default.jpg, player14_swimming.jpg |

Contagem Casa: 14 `.b3d`, 0 `.lod`, 28 `.jpg` (14 default + 14 swimming). Total 42 arquivos.

## Modelos e animações
- Modelos: todos os avatares usam formato Blitz3D (`.b3d`, version 1), identificado por `file`.
- Animações: não foram extraídas nem identificadas nos arquivos inspecionados (inspeção limitada a `file` e listagem; chunks internos de animação do `.b3d` não foram decodificados). Nenhuma animação nomeada foi verificada.

## Diferenças entre jogos
- Nomenclatura: BBB usa nomes próprios (13); Casa usa identificadores genéricos `player01`..`player14` (14).
- LOD: BBB inclui `.lod` para cada personagem; Casa não possui `.lod`.
- Texturas: ambos seguem o padrão `*_default.jpg` e `*_swimming.jpg`.
- Datas dos arquivos: BBB (dez/2002–jan/2003); Casa (jul/2004).
- Tamanhos dos `.b3d`: ambos na faixa ~69–74 KB.
- Total de personagens: BBB 13, Casa 14.
- Total de arquivos de avatar: BBB 52, Casa 42.
