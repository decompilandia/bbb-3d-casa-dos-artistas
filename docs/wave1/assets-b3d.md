# Assets e formato B3D (wave1)

Fonte de contagem: árvores `installed/` de cada jogo
(`/home/hatch/workspace/bbb-3d/installed` e
`/home/hatch/workspace/casa-dos-artistas/installed`). Soma confere com
`docs/wave1/data/assets-ext.txt`.

## Contagem por extensão (separada por jogo)

| Extensão | BBB | Casa dos Artistas | Total |
|---|---:|---:|---:|
| png | 288 | 477 | 765 |
| jpg | 222 | 169 | 391 |
| luv | 103 | 118 | 221 |
| b3d | 79 | 77 | 156 |
| bmp | 103 | 3 | 106 |
| ogg | 40 | 54 | 94 |
| PNG | 43 | 0 | 43 |
| wav | 13 | 13 | 26 |
| htm | 0 | 16 | 16 |
| lod | 12 | 0 | 12 |
| html | 8 | 1 | 9 |
| JPG | 6 | 1 | 7 |
| exe | 2 | 2 | 4 |
| dat | 2 | 2 | 4 |
| css | 1 | 3 | 4 |
| avi | 2 | 2 | 4 |
| ttf | 1 | 1 | 2 |
| raw | 1 | 1 | 2 |
| lng | 1 | 1 | 2 |
| glw | 1 | 1 | 2 |
| dll | 1 | 1 | 2 |
| xml | 0 | 1 | 1 |
| mpg | 0 | 1 | 1 |
| mp3 | 0 | 1 | 1 |
| gif | 0 | 1 | 1 |
| cfg | 1 | 0 | 1 |
| bin | 0 | 1 | 1 |

Totais de arquivos: BBB = 930, Casa = 948, soma = 1878.

## Inspeção `od` de um `.b3d` por jogo

Comando usado (resumido): `od -A d -c <arquivo> | head` e busca de
marcadores com `grep -aboE 'BB3D|TEXS|NODE|MESH|BRUS|TRIS|VRTS'`.

### BBB — `installed/app/gfx/scene/moveis/chair.b3d`

Cabeçalho observado: magic `BB3D`, em seguida chunk `TEXS` (offset 12),
com caminhos de textura (ex.: `garden_grass.JPG`, `room_blue_ground.jpg`,
`room_yellow_ground.jpg`, `room_yellow_wall.jpg`) e chunk `BRUS` em
offset 2946.

Marcadores encontrados (offsets em bytes):

| Marcador | Offset |
|---|---:|
| BB3D | 0 |
| TEXS | 12 |
| BRUS | 2946 |
| NODE | 8563 |
| MESH | 8616 |
| VRTS | 8628 |
| TRIS | 9288 |
| TRIS | 9348 |
| TRIS | 9432 |

### Casa dos Artistas — `installed/app/gfx/avatars/player01.b3d`

Cabeçalho observado: magic `BB3D`, chunk `TEXS` (offset 12) com textura
`./player01_default.jpg`, chunk `BRUS` (offset 71), `NODE` (124) com nome
`ROOT`, `MESH` (177), `VRTS` (189). Vários nós `NODE` adicionais ao
longo do arquivo.

Marcadores encontrados (offsets em bytes, primeiros e contagem):

| Marcador | Offsets (primeiros) |
|---|---|
| BB3D | 0 |
| TEXS | 12 |
| BRUS | 71 |
| NODE | 124, 18949, 22656, 26826, 31279, 35092, 38669, 42271, 46193, 49879, 53542, 56777, 59983, 63097, 66341, 69624 |
| MESH | 177 |
| VRTS | 189 |
| TRIS | 9989 |

Observação: formato B3D (Blitz3D) confirmado pelo magic `BB3D` e pelos
chunks `TEXS/BRUS/NODE/MESH/VRTS/TRIS`; estrutura consistente nos dois
jogos. Caminhos de textura no BBB apontam para diretórios de desenvolvimento
(`E:\GreenLand\Projects\Brasoft\BBB\3d\texturas\...`), indicando assets
exportados sem rebase de caminhos.
