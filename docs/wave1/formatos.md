# Formatos observados (wave1)

## GLW (`house.glw`)
- Magic textual: `GLWF` (bytes `47 4c 57 46`).
- Estrutura em chunks legíveis: `ENVI`, `AMBL`, `SKYB`, `CAM...`, `FOGP`, `CMSH`, `MESHX`, `MESHf`.
- Referências a meshes externos `.b3d` (ex.: `mesh.casa_BBB.b3d`, `moveis\armchair_red.b3d`).
- Hipótese: arquivo de cena/scene binário com chunks nomeados (container de nível/cena).

## LUV (`almof_hall.luv`)
- Sem magic textual; inicia com inteiros pequenos (`01 00 00 00`, `86 00 00 00`, `1e 00 00 00`) seguidos de floats little-endian (coordenadas/UV e valores).
- Binário puro, sem chunks legíveis.
- Hipótese: lightmap/UV data (dados de iluminação pré-calculada).

## DAT (`bbb3d.dat`, `bbb.dat`)
- `bbb3d.dat` (72798 bytes): bytes no range imprimível baixo (`0x20`–`0x5f`), com `0d 0a` (CRLF) intercalados; sem magic/chunks legíveis.
- `bbb.dat` (12297 bytes): listado em `installed/app`.
- Hipótese: dados ofuscados/empacotados ou tabela de recursos (não decifrado aqui).

## Contagens em `formatos-lista.txt`
- ocorrências de `luv`: 221
- ocorrências de `glw`: 2

## Arquivos .dat em `installed/app`
- `bbb.dat` (12297 bytes)
- `bbb3d.dat` (72798 bytes)
