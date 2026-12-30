# Relatório wave4 — digest-19 (Casa dos Artistas / Blitz3D)

Baseado exclusivamente no conteúdo de `docs/wave4/data/digest-19.txt`.

## 1. `FUN_100c883a` (size=3366)
- **Assinatura:** `int FUN_100c883a(int param_1, char *param_2, uint param_3, int param_4, code *param_5)`
- **Observações:** função grande; usa buffer local de 256 bytes e ponteiros de função (`code *`); chama várias rotinas internas (`FUN_100c7270`, `FUN_100c853c`, `FUN_100c968d`, `FUN_100c9c5c`, `FUN_100c9d31`, `FUN_100ce919`, `FUN_100d0d4c`, `FUN_100d1430`, `FUN_10099c40`).
- **Provável função:** rotina de carregamento/processamento de recurso ou stream com callback (param_5), possivelmente leitura/decodificação de arquivo em memória.
- **Sistema:** runtime/utilidade.

## 2. `FUN_100c326a` (size=1615)
- **Assinatura:** `undefined4 FUN_100c326a(int param_1, int param_2, uint param_3)`
- **Observações:** valida parâmetros (param_2<0, param_1<4000, limites superiores); em erro seta `DAT_101337d8=0xe`; inicializa estrutura global `PTR_DAT_1011b8c4` (campos 0x20, 0x1c via `FUN_100ce919`, 0xaf8=0x100, 0xad8=param_2, 0x38=param_1).
- **Provável função:** inicialização de dispositivo/subsistema de áudio (parâmetros de taxa/buffer).
- **Sistema:** runtime (áudio).

## 3. `FUN_100c9d31` (size=1470)
- **Assinatura:** `undefined4 FUN_100c9d31(uint param_1, int param_2, undefined4 param_3, undefined4 param_4)`
- **Observações:** usa estruturas locais com campos de 16 bits (`local_18`, `local_16`, `local_14`); chama `FUN_100ceb22`, `FUN_100d1c5b`, `FUN_100d2588`, `FUN_100c9c4c`, `FUN_100c9c5c`.
- **Provável função:** processamento de pacote/mensagem ou decodificação de dados binários com campos de cabeçalho.
- **Sistema:** rede ou runtime (não conclusivo; sem strings).

## 4. `FUN_100c6197` (size=1401)
- **Assinatura:** `int FUN_100c6197(int param_1, int param_2, undefined1 *param_3, uint param_4, uint param_5, int param_6)`
- **Observações:** manipula ponteiros `undefined1 *` e `undefined2 *`; chama `FUN_100c5f98`, `FUN_100c6028`, `FUN_100c6afd`, `FUN_100c6baa`, `FUN_100c6c47`, `FUN_100c6dfb`, `FUN_100d0f28`, `FUN_100d1850`.
- **Provável função:** decodificação/conversão de dados (possivelmente áudio ou buffer) com múltiplos estágios.
- **Sistema:** runtime/utilidade.

## 5. `FUN_100c7c52` (size=1138)
- **Assinatura:** `undefined4 FUN_100c7c52(uint param_1, ushort *param_2, uint param_3)`
- **Observações:** itera sobre buffer `ushort *` (`param_3` vezes); acessa `iVar2 + 0x380`; chama `FUN_100c9d31`.
- **Provável função:** processamento em lote de amostras/entradas de 16 bits, delegando a `FUN_100c9d31`.
- **Sistema:** runtime (áudio) ou utilidade.

## 6. `FUN_100c4716` (size=988)
- **Assinatura:** `int FUN_100c4716(uint param_1, uint *param_2, int param_3, int param_4, uint param_5, char param_6)`
- **Observações:** usa variável `float local_1c`; chama `FUN_100c4ec0`, `FUN_100c4f6b`, `FUN_100c5053`, `FUN_100c5220`, `FUN_100c57d9`, `FUN_100c5a42`, `FUN_100d6c3c`.
- **Provável função:** cálculo/transformação numérica (possivelmente física/posicionamento) com saída float.
- **Sistema:** avatar/cena ou utilidade (não conclusivo).

## 7. `FUN_100c2a92` (size=970)
- **Assinatura:** `void FUN_100c2a92(int param_1, int param_2, short *param_3, int *param_4, int param_5)`
- **Observações:** usa vários arrays locais de int (`local_128[16]`, `local_e8[8]`, etc.); sem chamadas externas além de si mesma.
- **Provável função:** transformação de vértices/coordenadas ou processamento de geometria em blocos.
- **Sistema:** cena.

## 8. `FUN_100cd523` (size=834)
- **Assinatura:** `int FUN_100cd523(undefined4 *param_1, undefined1 param_2)`
- **Observações:** buffers locais `local_364[520]` e `local_15c[76]`; chama `FUN_10099c40`.
- **Provável função:** formatação/preparo de dados para exibição ou serialização em buffer.
- **Sistema:** GUI ou utilidade.

## 9. `FUN_100c853c` (size=766)
- **Assinatura:** `int FUN_100c853c(int param_1, undefined4 param_2, int param_3, uint param_4, int param_5, undefined4 param_6, int param_7)`
- **Observações:** compara `*(int *)(PTR_DAT_1011b8c4 + 0x1c)` com `FUN_100ce919()`; aloca via `FUN_100d25e1` com string `s_F__dev_fmodsrc372win_src_fsound__1011ba24` (caminho FMOD); define `*(param_1+0x340)=0xffffffff`; normaliza `param_5<1` para 1.
- **Provável função:** criação/inicialização de stream/canal de som FMOD.
- **Sistema:** runtime (áudio).

## 10. `FUN_100cc33a` (size=734)
- **Assinatura:** `undefined4 FUN_100cc33a(int param_1)`
- **Observações:** variáveis locais com campos de 16 bits (`local_1c`, `local_1a`, `local_10`, `local_e`, `local_c`); chama `FUN_100ce9ae`, `FUN_100ce9fd`, `FUN_100cbf92`, `FUN_100cc14d`.
- **Provável função:** processamento de estrutura/pacote com cabeçalho de 16 bits.
- **Sistema:** rede ou runtime (não conclusivo).

## 11. `FUN_100c5c0b` (size=727)
- **Assinatura:** `int FUN_100c5c0b(int param_1, uint param_2)`
- **Observações:** verifica `PTR_DAT_1011b8c4` e campos 0xaf0/0xadc; ajusta bits de `param_2` (flags de modo) conforme condições.
- **Provável função:** configuração de modo/flags de canal de áudio.
- **Sistema:** runtime (áudio).

## 12. `FUN_100c2e5c` (size=715)
- **Assinatura:** `undefined4 FUN_100c2e5c(uint param_1, uint param_2, int param_3, int param_4, int param_5, byte *param_6)`
- **Observações:** lê bytes de `param_6` (`local_c`, `local_8`); acessa `param_5 + 0x34` e `param_5 + 0x1c`; processa bytes.
- **Provável função:** decodificação/descompressão de dados binários em buffer.
- **Sistema:** utilidade/runtime.
