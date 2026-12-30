# Síntese Casa 3D — mapa de sistemas por faixa de endereço

Fontes verificadas: `docs/wave4/casa-00.md` … `docs/wave4/casa-23.md` (23 relatórios; `casa-21.md` ausente), mais `docs/wave4/data/globals-casa.txt` e `docs/wave5/globals-diff.md`. Amostra: 276 funções decompiladas (12 por digest, exceto o digest 21 sem relatório). Classificações são inferências a partir de assinaturas, chamadas, strings e padrões do digest, não confirmação de símbolos.

## 1. Mapa por faixa de endereço (64 KiB)

| Faixa | Digests | Sistemas dominantes na amostra |
|---|---|---|
| `0x10000000–0x1000ffff` | 00 | runtime/utilidade: containers, bootstrap, registro de API Blitz |
| `0x10010000–0x1001ffff` | 01 | runtime 3D (comandos da engine) + cena/avatar |
| `0x10020000–0x1002ffff` | 02 | runtime/utilidade + cena/avatar + GUI (init) |
| `0x10030000–0x1003ffff` | 03 | runtime/utilidade (dispatch, buffers, iteração) |
| `0x10040000–0x1004ffff` | 04–05 | mistura: cena/avatar, GUI, rede, runtime/utilidade, containers |
| `0x10050000–0x1005ffff` | 06 | mistura de baixa confiança: runtime/utilidade, cena/avatar, GUI, rede |
| `0x10060000–0x1006ffff` | 07–08 | avatar/cena (geometria, malhas, animação) + runtime/utilidade |
| `0x10070000–0x1007ffff` | 09–10 | cena (geometria, colisão, movimento) + runtime/GUI |
| `0x10080000–0x1008ffff` | 11 | runtime/utilidade (factories, parsing, singletons) |
| `0x10090000–0x1009ffff` | 12–14 | utilidade/runtime + GUI (despacho/comandos) |
| `0x100a0000–0x100affff` | 15–16 | rede/runtime (deserialização) + runtime/utilidade/codec |
| `0x100b0000–0x100bffff` | 17–18 | imagem (PNG) + utilidade (decodificação/PNG/zlib) |
| `0x100c0000–0x100cffff` | 19 | runtime (áudio/FMOD) + rede/cena/utilidade |
| `0x100d0000–0x100effff` | 20–22 | rede (pacotes/URLs/HTTP) + runtime/IO + render/cena/geometria; digest 21 sem relatório |
| `0x100f0000–0x100ffffff` | 23 | runtime (áudio/Ogg Vorbis) + rede/utilidade |

## 2. Diferenças vs BBB

- Engine comum: Blitz3D/Blitz Basic; `blitzsys.dll` idêntica; 1404 funções `_f` comuns entre BBB e Casa (`globals-diff.md`).
- Globais: 896 comuns; 27 removidos na Casa; 114 novos na Casa.
- Removidos na Casa (temas): CD/mídia; janelas de login e pop email; matemática; debug/estatísticas/gráficos/tela; arquivos/utilitários/entidades; cliente MASE; `_frunbbb`.
- Novos na Casa (temas): rede cliente/servidor e votação; avatar/LOD/câmera; água/ripples/balão; gamewon; tarefas/lobby/paredes; áreas de censura; sprites/texturas; buffers de imagem; mundo GL/grid; HUD/janelas/logs; CD key; entidades/picking; MD5/tempo/clock; entrada; save/load; `_fruncasa3d`; PVS.
- Evidências específicas na amostra Casa: decodificação PNG (`digests 17–18`) e áudio Ogg Vorbis/FMOD (`digests 19, 23`). A síntese BBB por faixa não destaca esses subsistemas explicitamente.
- Rede: no BBB a amostra concentra rede em `0x1008–0x1009`; na Casa aparece em `0x1004`, `0x100a`, `0x100c`, `0x100d/0x100e`, além de 114 globais novos de rede/cliente/servidor.
- Cena/avatar: BBB concentra cena em `0x1000`; Casa mostra cena/avatar em `0x1001`, `0x1006`, `0x1007`, com acréscimos de água/ripples/balão/gamewon.

## 3. Limitações

- Amostra pequena (276 de milhares de funções); sem símbolos; `Sistema` é inferência.
- `docs/wave4/casa-21.md` não existe; digest 21 (`0x100e06e1`) não foi classificado por relatório wave4.
- Sem desempacotar/executar o PE; endereços das funções `_f...` não foram mapeados nesta wave.
