# BBB 3D + Casa dos Artistas — preservação/decomp

Par de jogos da Green Land Studios em Blitz3D, trabalhados juntos (~70% do
código/assets em comum):

- **Big Brother Brasil 3D Online** (2003, Brasoft/Globo)
- **Casa dos Artistas** (2004, Cia. do Software/SBT)

Projeto de preservação/estudo. Assets e binários originais **não** são
versionados aqui (Globo/SBT vivos); ficam fora do repo em
`~/workspace/bbb-3d/` e `~/workspace/casa-dos-artistas/`.

## Estado

- Autópsia estática completa dos dois: `docs/AUTOPSIA-bbb3d.md`,
  `docs/AUTOPSIA-casa.md`.
- **Exes desempacotados (2026-12-29)**: UPX modificado (magic/seções
  renomeados, UPX oficial recusa). Rota usada: emular o stub descompressor
  com Unicorn até o OEP e reconstruir o PE — `unpack-upx-emu.py`
  (requer `unicorn`).
  - `bbb3d.exe` 750.080 B → `bbb3d-unpacked.exe` 2.896.896 B, OEP RVA 0x147e
  - `casa3d.exe` 828.416 B → `casa3d-unpacked.exe` 3.326.976 B, OEP RVA 0x1473
  - Strings legíveis: ~29,7 mil (BBB) / ~34,2 mil (Casa)
- SHA-256:
  - bbb3d.exe empacotado `961baed328f80746510058776570db90b2df129b112514b72f7fe3bf17e68498`
  - bbb3d-unpacked.exe `4aa74b885611b3162da1207cef99d1ac43e2770597dabe3b2a78a9af92fe01f1`
  - casa3d.exe empacotado `60dcb255ab5fafab9a6069fa398c2e7b23076f1c89bbdd5de340d3ead4db7e22`
  - casa3d-unpacked.exe `1b691308edfc3ab1987a896437c68b81710a5acd925e934c93a49c8fc4f25f25`

## Rota

Reimplementar a lógica reusando assets/strings/manual originais (fora do
repo), BBB3D primeiro (menor). Rede LAN host-cliente confirmada; servidor
central morto não mata o jogo.
