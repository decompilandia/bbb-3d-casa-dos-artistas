# Síntese — Casa dos Artistas 3D (Blitz3D): mapa de sistemas por faixa de endereço e diferenças vs BBB

Fontes verificadas: `docs/wave4/casa-*.md` (23 relatórios, ~276 funções), `docs/wave4/data/digest-*.txt`, `docs/wave4/data/globals-bbb.txt`/`globals-casa.txt`, `docs/wave5/globals-diff.md`, `docs/AUTOPSIA-casa.md`, `docs/blitz-commands-bbb.txt`/`blitz-commands-casa.txt`. Classificações são inferências probabilísticas; onde não há strings, a confiança é baixa.

## 1. Mapa por faixa de endereço (digest → faixa inicial → sistemas predominantes)

| Digest | Faixa inicial | Sistemas predominantes (segundo relatórios wave4) |
|---|---|---|
| 00 | 0x10005e30 | Runtime/utilidade: bootstrap de subsistemas básicos (basic/math/string create), containers/árvores ordenadas, registro de API/VM Blitz (`_bbIntType`, `_bbStr*`), gerenciamento de memória. |
| 01 | 0x1001aca0 | Runtime: registro de comandos gráficos 3D (LoaderMatrix, HWMultiTex, GfxDriverCaps3D, RenderWorld, CreateTexture…); cena: coleções/listas de nós; carregamento de recursos (modelo/mesh). |
| 02 | 0x10028e80 | Runtime/GUI: binding de comandos gráficos (CountGfxDrivers, Graphics3D, SetGamma…), inicialização gráfica (400×300); utilidade: containers; cena/avatar: cálculos com floats (incerto); bootstrap de subsistema (possível rede, baixa confiança). |
| 03 | 0x1003b050 | Runtime/utilidade: dispatch condicional, strings/buffers, iteradores de coleções, fábricas/alocação, validação de buffer. |
| 04 | 0x10040d20 | Misto: runtime/cena (inicialização de objetos, cálculos float); GUI (clipping/viewport, desenho de texto/sprite); rede (handlers de mensagem, padrão de dispatch, baixa confiança); avatar/cena. |
| 05 | 0x10047e80 | Runtime/utilidade: orquestração de estruturas, containers/coleções; cena: iteração sobre coleção de objetos/entidades. |
| 06 | 0x1005b7e0 | Cena/avatar: processamento hierárquico com floats, atualização/render; GUI/utilidade: formatação float→string; runtime: orquestrador/recursão; rede/runtime (baixa confiança). |
| 07 | 0x10061170 | Avatar/cena: atualização/posicionamento com floats, processamento recursivo; runtime/utilidade: construtores de containers, cleanup de recursos, cálculos (colisão/posicionamento). |
| 08 | 0x1006ba50 | Cena/avatar: manipulação geométrica/transformações, malhas/índices, animação/ossos, colisão; runtime/utilidade: containers/iteradores. |
| 09 | 0x10075d90 | Cena: processamento de malha/vértices, colisão/raycast, bounding box, interpolação de posição; runtime: traversão de estruturas encadeadas. |
| 10 | 0x1007fc70 | Cena: construção de objeto com campos numéricos, cálculo geométrico, colisão/visibilidade; runtime/utilidade: traversão de listas. |
| 11 | 0x1008d452 | Runtime/utilidade: alocação/inicialização de estruturas, registro de classe/tabela, buffers de IDs, parsing iterativo; GUI: formatação de texto em stream. |
| 12 | 0x1009315b | Runtime/utilidade: parsers, buffers, alocação/objetos. |
| 13 | 0x1009707e | Runtime/utilidade: parse/validação de dados, memmove, processamento de shorts, conversão de case. |
| 14 | 0x1009bd4a | Runtime: dispatcher por caractere, interpretador de comandos, sincronização/lock, seletor de modo; GUI: entrada/atalho; utilidade: memmove, classificação de bytes. |
| 15 | 0x100a6d21 | Rede (provável): parser/desserializador de buffer; runtime/utilidade: alocador de memória, bootstrap/teardown, init de ponteiros globais, matemática/FPU. |
| 16 | 0x100ac25c | Runtime/utilidade: bootstrap de subsistema/codec, criação de superfície/bitmap, processamento de buffers/shorts (possível áudio), matemática float, configuração chave=valor, enumeração de dispositivo. |
| 17 | 0x100b3dc5 | Runtime: carregamento de assets/imagem (processamento de linhas, conversão de cor, leitura de cabeçalho de stream). |
| 18 | 0x100bc798 | Utilidade: decodificador PNG (zlib/inflate, Huffman, scanlines, paleta, chunks, zTXt). |
| 19 | 0x100c883a | Runtime: áudio (init de dispositivo com taxa/buffer, criação de stream/canal FMOD, configuração de modo/flags); utilidade: processamento de pacotes/mensagens (campos 16 bits, baixa confiança); cálculo numérico. |
| 20 | 0x100d0309 | Rede: decodificação/processamento de dados com ponteiros, validação de URL/HTTP; cena/render: processamento gráfico (vértices/texturas), interpolação/posicionamento físico; GUI/input: init de input, layout; runtime/IO: leitura de stream. |
| 21 | 0x100e06e1 | *(sem relatório dedicado `casa-21.md` nos arquivos lidos; digest-21.txt existe mas não foi sintetizado nesta pasta)* |
| 22 | 0x100eb9c0 | Cena/avatar: processamento de arrays numéricos, atualização de transformações/posições; rede: leitura/deserialização de pacotes; GUI/runtime: atualização de estado/interface (incerto). |
| 23 | 0x100f9904 | Runtime: áudio (Ogg Vorbis: configuração/decodificação, liberação de recursos, DSP/transformação de amostras); rede: leitura/decodificação de buffer (baixa confiança). |

## 2. Padrões transversais observados

- **Runtime Blitz3D**: 0x1000xxxx (bootstrap de API/VM e containers), 0x1001xxxx (registro de comandos 3D), 0x1002xxxx (subsistema gráfico e containers).
- **Cena/avatar**: 0x1004xxxx–0x100a (construtores, coleções de nós, geometria, malhas, animação, ossos, colisão, interpolação, visibilidade).
- **GUI**: 0x1002xxxx (init gráfico), 0x1004xxxx (clipping/desenho de texto/sprite), 0x1009xxxx (dispatcher de comandos/entrada), 0x100a/0x100d (layout/input).
- **Rede**: 0x1004xxxx (handlers de mensagem, padrão de dispatch), 0x100a6d21 (parser de buffer), 0x100d1430/0x100d1850/0x100d1eaf, 0x100e45bd/0x100e5ffa, 0x100f9904. Incerteza alta (sem strings na maioria).
- **Áudio**: 0x100c326a (init de dispositivo), 0x100c5c0b/0x100c853c (FMOD), 0x100fxxxx (Ogg Vorbis).
- **Imagem**: 0x100b3dc5–0x100c2xxx (PNG, incl. zTXt).
- **Utilidade/runtime transversal**: containers/árvores em 0x1000/0x1002/0x1004/0x1005/0x1006/0x1007/0x1008; alocadores em 0x1009/0x100a; parsers/buffers em 0x1009–0x100d.

## 3. Diferenças Casa vs BBB (verificado)

Fontes: `docs/wave5/globals-diff.md`, `docs/AUTOPSIA-casa.md`, `docs/blitz-commands-*.txt`.

### 3.1 Binário e engine

- Casa: `casa3d.exe` 828.416 B, PE timestamp 2004-05-17, image ~3,3 MB; BBB: `bbb3d.exe` 750.080 B, timestamp 2002-12-02, image ~2,9 MB.
- Mesma engine Blitz3D: imports idênticos (13 DLLs), `blitzsys.dll` idêntica byte a byte, `bbb3d.dat` = `casa3d.dat` idêntico (72.798 B). Ambos empacotados com UPX modificado.
- Comandos Blitz expostos: diferenças mínimas — `EntityRadius` ganhou `y_radius`; `VertexColor` ganhou `alpha`; adicionados `SetCubeMode`/`SetCubeFace`. Indica mesma engine com versão ligeiramente mais nova.

### 3.2 Assets e conteúdo

- Casa: 477 PNG (vs 331), 170 JPG (vs 228), 3 BMP (vs 103), 77 `.b3d` (vs 79), 118 `.luv` (vs 103), 54 OGG (vs 40), mais 1 MPG e 1 MP3.
- Avatares: Casa 14 genéricos (`player01`…) vs BBB 12 nomeados (barbara, caio…). Casa adiciona minigame `guess`; sem `.lod`; `house.glw` menor (38.771 B vs 47.744 B).
- Strings: `pt-br.lng` Casa 38.113 B/1.150 linhas vs BBB 15.235 B/290 linhas (~2,5×).

### 3.3 Globais (nomes)

Comparação por nome (endereços diferem por build): 896 comuns; 27 removidas na Casa; 114 novas.

- **Removidas na Casa** (presentes no BBB): CD/mídia (`fcdrom_exists`, `fiscd_inserted`, `fopencddoor`); janelas de login (`createloginwindow`, `freeloginwindow`, `loginwindowevent`, `ttloginmulti`); janela de e-mail pop (`createpopemailwindow`, `freepopemailwindow`, `popemailwindowevent`, `ttpopemail`); matemática (`finalize_math`, `initialize_math`, `update_math`, `ttgame_math`, `vg_tmath`); debug/stats/gráficos/tela (`debuglog`, `runtimestats`, `graphics`, `vl_screen`, `activetextures`); arquivos/utilitários (`filesize`, `chr`, `entityclass`); MASE (`mase_clientcommand`, `mase_register`); execução (`runbbb`).
- **Novas na Casa**: cliente/rede (`connectclient`, `createclient`, `freeclient`, `netconnection*`, `hostip`, `counthostips`, `clmsg_oninetvote`, `clmsg_onsetloser`, `server*`, `srvmsg_onadjustspeed`); avatar/LOD/câmera (`clientavatarlod`, `setlodlevel`, `clientupdatecamera`, `clientupdatereport`, `clientstopbot`, `clientendcurrenttask`); água/ripples/balão (`clientcreatewaterripple`, `clientfreewaterripples`, `clientupdatewaterripples`, `clientfreeballon`, `clientupdateballon`); jogo ganho (`creategamewon`, `freegamewonwnd`, `gamewonwndevent`, `vg_gamewon`, `ttgamewon`); tarefas/lobby/paredes (`freetaskslobbywindow`, `freewallwnd`, `vg_lastwallstage`); censura de áreas (`freecensorarea`, `movecensorarea`, `resizecensorarea`); sprites/texturas (`createsprite`, `createtexture`, `positiontexture`, `texturebuffer`); imagem/buffer/retângulos; mundo GL/grid; HUD/janelas/logs; CD key/CD (`scr_checkcdkey`, `is_cd_inserted`); entidades/picking; MD5/tempo/clock; entrada (teclado/mouse); save/load (`loadgame`, `savedgamedesc`, `savegame`); diversos (`dampvalue`, `openbitstream`, `update_duck_shot`, `updateclient`, `runcasa3d`); rotação/bots/mesh/PVS/texto.

### 3.4 Rede

- BBB usava MASE (`mase_clientcommand`, `mase_register`) como cliente de rede; Casa remove MASE e adiciona cliente/rede próprio (`connectclient`, `createclient`, `netconnection*`, `hostip` etc.) e mensagens de servidor (`serveradjustclock`, `servervoteinternet`, `serversendwinner/loser`, `serverstarttask/wall`).
- Ambos mantêm LAN/host-cliente (console por IP: `creategame`, `joingame <IP> [senha]`, `kick`, `ban`, `players`, `exec`); offline/LAN não depende de servidor central. (Autópsia.)

### 3.5 Funcionalidades removidas/substituídas

- CD: Casa remove `fcdrom_exists`/`fiscd_inserted`/`fopencddoor` mas adiciona `is_cd_inserted` e `scr_checkcdkey` (mudança de verificação de CD/chave).
- Janelas de login e e-mail pop removidas (UI diferente).
- Módulo matemático (`finalize/initialize/update_math`) removido.
- Debug/stats/gráficos/tela (`debuglog`, `runtimestats`, `graphics`, `screen`, `activetextures`) removidos.
- Utilitários `filesize`, `chr`, `entityclass` removidos.

## 4. Lacunas e limitações

- `docs/wave4/casa-21.md` não existe (digest-21.txt não foi sintetizado nesta pasta); 12 funções não incluídas.
- Classificações de rede/GUI/avatar/cena na maioria dos digests são inferências; sem strings, não verificáveis. Funções com strings (PNG, Ogg, FMOD, comandos Blitz) têm maior confiança.
- Os 23 digests cobrem 276 funções de amostra; o executável contém milhares de funções. O mapa é parcial.
- Nenhum jogo foi executado; análise é estática.
