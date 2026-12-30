# Síntese BBB3D — mapa de sistemas por faixa de endereço

Fontes verificadas: `docs/wave3/decomp-00.md` … `docs/wave3/decomp-23.md` (288 funções decompiladas, 12 por digest), mais `docs/wave1/*` e `docs/wave2/*` (inventário `_f`, rede, avatares, minigames, runtime Blitz).  
Observação: a decompilação cobre amostra; classificações são inferências a partir de endereço, tamanho, chamadas, strings e padrões do digest, não confirmação de símbolos.

## 1. Escala do binário e papel do runtime Blitz

- Executável `bbb3d.exe`: 750.080 B, image base `0x10000000`, desempacotado ~2,9 MB (`docs/AUTOPSIA-bbb3d.md`).
- Engine: Blitz3D/Blitz Basic. Evidências verificadas: `blitzsys.dll` idêntica nos dois jogos, comandos Blitz3D (`docs/blitz-commands-bbb.txt`, 163 comandos), strings `Unable to run Blitz Basic module`, `blitz3d_create failed`, imports DirectDraw/DirectInput/DirectXFile/DirectPlay/Winsock/MSACM/WINMM.
- A maior parte da imagem é runtime Blitz3D; a lógica do jogo aparece como Blitz Basic compilado sem símbolos, com funções nomeadas por prefixo `_f...` no inventário (1420 funções `_f` no BBB; comuns com Casa: 1404).
- Portanto, funções de baixo nível (alocação, containers, strings, tabelas, despacho) tendem a ser runtime/infraestrutura; funções com nomes `_f...` e strings de UI/rede/cena são lógica de jogo, mas seus endereços não foram mapeados nesta wave.

## 2. Mapa por faixa de endereço (funções decompiladas)

Contagem de 288 funções amostradas, agrupadas por faixa de 64 KiB. Categoria normalizada a partir do campo "Sistema" do digest.

| Faixa de endereço | n | Categorias dominantes (amostra) |
|---|---:|---|
| `0x10000000–0x1000ffff` | 35 | cena 25, runtime 4, GUI 2, avatar 2, rede 1, utilidade 1 |
| `0x10010000–0x1001ffff` | 35 | runtime 16, utilidade 8, cena 4, GUI 3, avatar 3, rede 1 |
| `0x10020000–0x1002ffff` | 34 | runtime 15, indeterminado 7, avatar 4, GUI 4, utilidade 3, rede 1 |
| `0x10030000–0x1003ffff` | 16 | cena 5, runtime 4, GUI 3, avatar 2, utilidade 2 |
| `0x10040000–0x1004ffff` | 20 | runtime 11, avatar 5, rede 4 |
| `0x10050000–0x1005ffff` | 13 | avatar 7, runtime 4, cena 1, GUI 1 |
| `0x10060000–0x1006ffff` | 25 | cena 8, utilidade 8, runtime 7, avatar 2 |
| `0x10070000–0x1007ffff` | 30 | runtime 19, utilidade 10, rede 1 |
| `0x10080000–0x1008ffff` | 22 | rede 7, utilidade 6, runtime 6, avatar 2, GUI 1 |
| `0x10090000–0x1009ffff` | 13 | rede 8, avatar 3, utilidade 2 |
| `0x100a0000–0x100affff` | 10 | cena 4, avatar 3, rede 2, GUI 1 |
| `0x100b0000–0x100bffff` | 21 | utilidade 11, runtime 4, rede 4, avatar 1, cena 1 |
| `0x100c0000–0x100cffff` | 14 | runtime 4, utilidade 3, rede 3, cena 2, avatar 2 |

## 3. Onde parece estar runtime Blitz vs. lógica do jogo

### Faixas mais ligadas a runtime/infraestrutura (amostra)

- `0x10001000–0x10005fff`: inicialização (`bbWinMain` em `0x1000147e`), registro de tipos Blitz (`FUN_1000501e`), coleções/estruturas globais (`DAT_100fa6c8`, `DAT_100fa6d8`, `DAT_100fa6e0`), strings e subsistemas básicos (`FUN_10003923`). Predomínio de runtime/utilidade e containers.
- `0x10010000–0x1002ffff`: inicialização de subsistemas e manipulação de entidades/coleções (`DAT_100fa968`…`DAT_100fa9a0`), além de helpers de memória/alocação e matemática 3D. Mistura de runtime e cena, com 7 funções "indeterminado" na faixa `0x1002`.
- `0x10040000–0x1005ffff`: containers/vetores, parsers de buffer (`FUN_100480a0`, `FUN_10048630`), transformações de avatar/cena e processamento de dados. Predomínio de runtime/utilidade + avatar/cena.
- `0x10060000–0x1007ffff`: matemática de cena, estruturas de dados, runtime de objetos e um registro grande de comandos da engine 3D (`FUN_1000bedf`, 2767 bytes, em `0x1000bedf`, comandos como `RenderWorld`, `UpdateWorld`, `CreateTexture`, `Collisions`). A faixa `0x1007` é dominada por runtime/utilidade e tem 1 função classificada como rede.

### Faixas com mais sinais de lógica de jogo (amostra)

- `0x10000000–0x1000ffff`: maior concentração de cena na amostra (25/35), incluindo terreno/heightmap (`FUN_10009824`, "Unable to load heightmap image") e matrizes.
- `0x10080000–0x1009ffff`: maior concentração de rede na amostra (15/35 funções classificadas como rede), além de avatar/cena e utilidade. Digests 17–19 cobrem esta faixa.
- `0x100a0000–0x100cffff`: mistura de cena/renderização, avatar/animação, rede (decodificação/montagem de pacotes) e processamento de imagem; também utilidade/compressão e runtime de recursos.

### Limite da inferência

- A decompilação amostra 288 funções de um binário com milhares; não foi possível, nesta wave, mapear endereços das funções `_f...` do inventário. A fronteira "runtime vs. lógica" acima é uma hipótese estatística por faixa, não uma separação confirmada.

## 4. Próximos alvos de tradução (prioridade)

1. **Rede / multiplayer** — faixas `0x1008`–`0x1009` e digests 17–23, onde a amostra concentra classificações de rede (inicialização de sessão, processamento/montagem/decodificação de pacotes, reset de conexão). Cruzar com strings de console/rede (`creategame`, `joingame`, `_fcreategame`, `_fjoingame`, `_finfoclientquerylan`, `_fmase_*`) e o manual (LAN autocontida).
2. **Cena / avatares / animação** — faixas `0x1000`, `0x1003`, `0x1005`, `0x1006`, `0x100a`, com funções de transformação, matrizes, heightmap/terreno e buffers de vértices. Cruzar com avatares `.b3d`/texturas e `.glw`/`.luv`.
3. **Minigames/tarefas** — strings `_ftaskslobby*`, `_fserverstarttask`, `_fprovapaint`, `_fprovatimer` e assets `gfx/tasks`; endereços ainda não mapeados.
4. **Infraestrutura de runtime** — containers, strings, tabelas e alocadores (faixas `0x1001`, `0x1004`, `0x1007`, `0x100b`) são importantes para suporte, mas de menor prioridade para tradução de lógica; podem ser tratados como engine Blitz.
5. **Comparação BBB ↔ Casa** — 1404 funções `_f` comuns e 102 novas na Casa (globais: 27 removidas, 114 novas). Reusar o mapeamento do BBB para a Casa, ajustando os 102 acréscimos (ex.: `_fcreategamewon`, `_fpvs*`, `_fservervoteinternet`).
6. **Desempacotar o executável** (UPX modificado) continua pré-requisito para mapear `_f...` → endereços e validar as hipóteses acima; sem isso, a tradução por faixa permanece aproximada.

## 5. Limitações

- Sem símbolos: todos os nomes `FUN_...` são gerados; "Sistema" é inferência do digest.
- A amostra de 288 funções não é estatisticamente representativa de todo o binário de ~2,9 MB.
- Não foram executados jogos nem desempacotado o PE nesta análise.