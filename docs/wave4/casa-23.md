# Relatório wave4 — digest-23 (Casa dos Artistas / Blitz3D)

Baseado apenas no digest fornecido (12 funções). Classificações são probabilísticas.

## 1. `0x100f9904` (size=2597)
- **Provável função:** rotina de leitura/decodificação de buffer de bytes (`byte *param_2`) em estrutura/saída (`undefined4 *param_3`), com buffers locais e chamadas auxiliares `FUN_100fa329/360/37a/391`.
- **Sistema:** rede (provável desserialização de pacote/mensagem).

## 2. `0x100f0ed1` (size=1364)
- **Provável função:** processamento numérico/recursivo sobre dados `float *`, com muitas variáveis float e chamada a si mesma.
- **Sistema:** runtime (provável processamento de áudio/DSP).

## 3. `0x100f4f3f` (size=918)
- **Provável função:** configuração/decodificação de estrutura de áudio Ogg Vorbis, chamando rotinas auxiliares da família `FUN_100f4xxx`.
- **Sistema:** runtime (áudio/Ogg Vorbis).

## 4. `0x100f6995` (size=869)
- **Provável função:** processamento float/int com chamada a `FUN_100f5dd9`, provável etapa de DSP/transformação de amostras.
- **Sistema:** runtime (áudio).

## 5. `0x100f0c16` (size=699)
- **Provável função:** inicialização de stream/estrutura de áudio Ogg Vorbis, com alocação e referência explícita a `F:\dev\fmodsrc372win\ogg_vorbis`.
- **Sistema:** runtime (áudio).

## 6. `0x100f0901` (size=678)
- **Provável função:** liberação/limpeza de recursos de áudio (`FUN_100f673e`, `FUN_100d2588`) associados à estrutura.
- **Sistema:** runtime (áudio).

## 7. `0x100f7901` (size=618)
- **Provável função:** leitura/parsing de dados em `uint *`, usando rotinas auxiliares (`FUN_100f53d0`, `FUN_100f07bd`), provável processamento de páginas/blocos Ogg.
- **Sistema:** runtime (áudio).

## 8. `0x100f5488` (size=581)
- **Provável função:** parsing de codebook Vorbis (verificação de assinatura `0x564342`) e alocação via `FUN_100d244c`.
- **Sistema:** runtime (áudio).

## 9. `0x100f5dd9` (size=571)
- **Provável função:** transformação/DSP sobre arrays float (`float *param_1`, `float *param_2`, `int param_3`).
- **Sistema:** runtime (áudio).

## 10. `0x100f18e0` (size=558)
- **Provável função:** rotina numérica com muitos ponteiros float, provável transformada/FFT/MDCT ou estágio de decodificação.
- **Sistema:** runtime (áudio).

## 11. `0x100f5b73` (size=535)
- **Provável função:** rotina float/int com chamadas auxiliares (`FUN_100f8fc4`, `FUN_100f9094`, `FUN_100f9144`), provável reamostragem ou síntese.
- **Sistema:** runtime (áudio).

## 12. `0x100fa57a` (size=498)
- **Provável função:** rotina recursiva com ponteiro de código (`code *pcVar1`) e estruturas de pilha, provável dispatch/chamada indireta ou tratamento de fluxo.
- **Sistema:** runtime/utilidade (classificação incerta; sem strings no digest).
