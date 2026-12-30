# Autópsia — Big Brother Brasil 3D (2003) + Casa dos Artistas 3D (2004)

Análise estática, 2026-12-29. Nenhum instalador/jogo executado.
Relatório comparativo idêntico em `~/workspace/casa-dos-artistas/AUTOPSIA.md`.

## Cadeia de extração

- BBB3D: `bbb3d.7z` (63.682.801 B) → `BBB3D_ONLINE.mdf` (70.543.536 B, setores crus de 2352 B, dados ISO9660/Joliet em +16) + `.mds`.
- Casa: `casa.7z` (50.299.537 B) → `CASA_ARTISTAS_3D.iso` (53.350.400 B, ISO9660/Joliet).
- Discos contêm só: instalador Inno Setup (BBB 3.0.3, Casa 4.2.6), pasta DirectX (idêntica nos dois), ícone, autorun e `setup.glp` (vídeo: BBB AVI 640×480 7,65 MB; Casa ASF 1,39 MB).
- Instaladores extraídos com innoextract 1.9 (sem executar): BBB 930 arquivos / 37.099.088 B instalados; Casa 948 arquivos / 32.606.900 B. Extraídos em `installed/app/` de cada pasta; discos em `disc/`.

## Executáveis

| | bbb3d.exe | casa3d.exe |
|---|---|---|
| Tamanho | 750.080 B | 828.416 B |
| Data arquivo | 2003-02-03 | 2004-08-18 |
| PE timestamp | 2002-12-02 19:22:43 | 2004-05-17 03:11:25 |
| ImageBase | 0x10000000 | 0x10000000 |
| SizeOfImage (desempacotado) | 0x2c4000 (~2,9 MB) | 0x32d000 (~3,3 MB) |
| Seções | 3 (2 sem nome + .rsrc) | 3 (2 sem nome + .rsrc) |
| Debug/símbolos | nenhum (diretório debug vazio) | nenhum |

- **Empacotados com UPX modificado**: seção 0 virtual 0x20c000/0x261000 sem dados crus, seção 1 crua com entropia 7,92/7,90, entry point dentro da seção empacotada, imports reduzidos a 1 função por DLL (stub). UPX 4.2.4 reconhece a estrutura mas recusa: "file is modified/hacked/protected" — magic/assinatura alterados. No updater.exe/atualizador.exe as seções se chamam `GLP0`/`GLP1` (renomeação do UPX0/UPX1, provavelmente "Green Land Packer" só no nome). Desempacotar exige dump de memória rodando (Wine) ou restaurar magic do UPX — viável, é compressão, não criptografia forte.
- Rich header presente nos dois (toolchain MSVC da época, via Blitz).
- **Engine: Blitz3D** (Blitz Basic). Evidências: `blitzsys.dll` (12.800 B, idêntica byte a byte nos dois, timestamp 2002-05-31, exports só por ordinal), modelos `.b3d` (magic `BB3D`, chunks TEXS etc.), imports DirectDraw/DirectInput/DirectXFile (`d3dxof.dll`, formato .x), DirectPlay (`DPLAYX.dll`) + Winsock (`WSOCK32.dll`), MSACM/WINMM (áudio), ADVAPI32 (registro).
- Imports idênticos nos dois jogos (13 DLLs, mesma lista, mesmo stub de 1 função/DLL): KERNEL32, ADVAPI32, d3dxof, DDRAW, DINPUT, DPLAYX, GDI32, MSACM32, ole32, SHELL32, USER32, WINMM, WSOCK32.
- Updater: BBB `updater.exe` 286.208 B; Casa `atualizador.exe` 323.072 B; mesmo packer, timestamp PE falso 1992-06-19 nos dois.
- Estimativa de funções: não contável empacotado. Desempacotado ~2,9/3,3 MB de imagem, dos quais a maior parte é runtime Blitz3D (conhecido/documentado) e não lógica do jogo. Lógica própria provavelmente dezenas de milhares de linhas de Blitz Basic compilado.

## Assets — tudo solto, sem pacote nem criptografia

Estrutura idêntica nos dois: `gfx/` (avatars, common, fonts, interface, lobby, menu/{single,multiplayer/{lan,join,lobby,login,registro,multi},main_menu}, popup, scene/{lmaps,moveis,sky,sprites,textures}, tasks/{duck,hangman,memory,puzzle,...}), `sfx/{game,gui,tasks}`, `manual/` HTML.

- BBB: 331 PNG, 228 JPG, 103 BMP, 79 `.b3d`, 103 `.luv`, 12 `.lod`, 40 OGG, 13 WAV, 2 AVI.
- Casa: 477 PNG, 170 JPG, 3 BMP, 77 `.b3d`, 118 `.luv`, 54 OGG, 13 WAV, 2 AVI + 1 MPG + 1 MP3.
- `.b3d` = modelo Blitz3D padrão (documentado, conversores existem). Avatares: BBB 12 nomeados (barbara, caio, cynthia, fabio...) + texturas `_default`/`_swimming`; Casa 14 genéricos (player01...).
- `.luv` = lightmap/UV próprio (binário float, sem magic), um por móvel/cômodo em `scene/lmaps`.
- `gfx/scene/house.glw` = cena da casa, formato chunk próprio Green Land (magic `GLWF`, chunks ENVI/AMBL/SKYB...): BBB 47.744 B, Casa 38.771 B.
- `pt-br.lng` = todas as strings do jogo em texto puro (BBB 15.235 B/290 linhas; Casa 38.113 B/1.150 linhas) — inclui console de rede completo.
- `config.cfg` texto puro (BBB). `*.dat`: `bbb3d.dat`/`casa3d.dat` idênticos byte a byte (72.798 B, ofuscado/XOR, provavelmente dados/tabelas compartilhadas); `bbb.dat` (12.297 B) e `CA3D.dat` (12.142 B) com cabeçalho quase igual, ofuscados.
- Vídeos de abertura AVI soltos; fonte Courier New TTF solta; manual HTML completo nos dois.

## Rede / modos (strings + manual, sem executar)

- Single player contra IA, multiplayer online (login/registro/lobby/lista de servidores) e **LAN confirmado**: pasta `gfx/menu/multiplayer/lan`, string Casa `menumultilantip="Clique para jogar em sua rede local"`, manual BBB: "Clicando em Rede Local... Clique em Hospedar para criar um novo jogo em sua rede local".
- Console embutido: `creategame`, `joingame <IP> [senha]`, `kick`, `ban`, `players`, `exec` — host pelo próprio cliente, sem servidor dedicado obrigatório. Servidor central era só login/lista; jogo em si é host-cliente (DirectPlay/Winsock). Offline/LAN não depende de servidor morto.

## Comparação — mesma engine, mesmo código-base

- Mesma árvore de pastas, mesmos imports, mesmo packer, `blitzsys.dll` idêntica, `bbb3d.dat`=`casa3d.dat` idêntico.
- 366 caminhos em comum; 90 arquivos idênticos byte a byte (11.551.975 B, incl. vídeo Green Land 7.686.128 B, sons, fonte); 276 mesmo caminho com conteúdo alterado (pele/arte); 564 só BBB, 582 só Casa (avatares nomeados vs genéricos, menus).
- Casa é evolução de 1 ano: exe +78 KB, strings 2,5×, mais PNG/OGG, minigame `guess` novo, sem `.lod`/BMP de lightmap (lmaps viraram `.luv` puros).

## Veredito de dificuldade

- **Assets: trivial.** Tudo solto em formatos padrão/documentados (PNG/JPG/OGG/WAV/B3D) exceto `.glw`/`.luv`/`.dat` pequenos e com estrutura chunk legível.
- **Código: médio.** Passo 1 desempacotar (dump via Wine ou restaurar magic UPX). Passo 2: binário Blitz3D — runtime conhecido e grande, lógica do jogo é Blitz Basic compilado sem símbolos; decompilar função a função no Ghidra é viável mas a fronteira runtime/jogo exige mapear a API Blitz (documentada). Alternativa pragmática: reimplementar a lógica observando strings/manual/assets, reusando assets originais — o jogo é simulação social de uma casa + minigames, escopo pequeno.
- **Rede: favorável.** Host-cliente com LAN e console por IP; nada essencial morreu com o servidor central.
- **Ordem sugerida:** BBB3D primeiro (menor, strings menores) ou Casa (mais completa)? Tecnicamente BBB; o que for feito num, ~70% transfere pro outro.
- Risco jurídico: Globo (BBB) e SBT (Casa) vivos — preservação/estudo, sem distribuir assets.
