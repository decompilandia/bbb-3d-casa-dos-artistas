# Decompilação — digest-17 (12 funções)

Fonte: `docs/wave3/data/digest-17.txt`. Análise baseada apenas no digest (endereço, tamanho, chamadas, início do C). Sem strings disponíveis; classificações são inferências cautelosas.

## 10083afc — size 1825
- Assinatura: `int FUN_10083afc(undefined4 param_1, byte *param_2, undefined4 *param_3)`.
- Evidências: buffer local de 511 bytes (`local_24c`); manipulação de ponteiros byte/short; chama `FUN_10080fe1` e helpers `FUN_1008423d/272/2a3/2db/2e8/2f8`, além de recursão.
- Provável função: processador/parser de fluxo de bytes (param_2) com saída em param_3, usando buffer temporário de 511 bytes e helpers da mesma faixa.
- Sistema: **utilidade/runtime** (processamento de buffer); possível uso em rede se o buffer for pacote, mas não confirmado.

## 10082555 — size 846
- Assinatura: `uint FUN_10082555(int param_1)`.
- Evidências: muitas variáveis `uint` (uVar1..uVar21), recursão e chamada a `FUN_1008609a`.
- Provável função: cálculo numérico/hash/checksum sobre `param_1` (operações de 32 bits).
- Sistema: **utilidade** (possível hash/CRC), sem evidência de subsistema específico.

## 10081323 — size 809
- Assinatura: `void FUN_10081323(uint *param_1, int param_2)`.
- Evidências: `param_2 - param_1[3] >> 0xf`, blocos de `0x204`, ponteiro `param_2 + -4`, chamada `FUN_10076990`.
- Provável função: gerenciamento de heap/blocos de memória (liberação/coalescimento em buckets).
- Sistema: **runtime/utilidade** (alocador de memória).

## 1008164c — size 777
- Assinatura: `int * FUN_1008164c(uint *param_1)`.
- Evidências: alinhamento a 16 bytes (`(int)param_1 + 0x17 & 0xfffffff0`); uso de `DAT_1012f7fc + DAT_1012f7f8 * 5`; chama `FUN_10081955`, `FUN_10081a06`.
- Provável função: alocação alinhada consultando tabela global de blocos.
- Sistema: **runtime/utilidade** (alocador de memória).

## 10081b01 — size 758
- Assinatura: `undefined4 FUN_10081b01(uint *param_1, int param_2, int param_3)`.
- Evidências: `param_2 - param_1[3] >> 0xf`, `param_3 + 0x17 & 0xfffffff0`, leitura de `*(int *)(param_2 + -4)`, blocos de `0x204`.
- Provável função: liberação/redimensionamento de bloco de heap (coalescimento/merge).
- Sistema: **runtime/utilidade** (alocador de memória).

## 1007ec32 — size 691
- Assinatura: `void FUN_1007ec32(uint *param_1, uint *param_2, uint param_3, uint param_4, undefined8 *param_5, undefined8 *param_6)`.
- Evidências: bits de `param_3` (0x10, 2, 1) setam bits em `param_1[1]` e atribuem `param_3` valores `0xc000008f`, `0xc0000093`, `0xc0000091` (códigos de status de ponto flutuante).
- Provável função: inicialização/configuração de estado de exceção de ponto flutuante.
- Sistema: **runtime/utilidade** (matemática/FP).

## 1007fde6 — size 647
- Assinatura: `void FUN_1007fde6(void)`.
- Evidências: chama `FUN_1007ac83(0xc)`, `FUN_1007ace4(0xc)`, `FUN_10076e61(&DAT_100d2bc4)`, `DAT_100d1150(&DAT_100fe978)`; globals `DAT_100e5ba8`, `DAT_100e5b98`, `DAT_100fe970`.
- Provável função: rotina de inicialização de subsistema/biblioteca (lookup de string e callback em global).
- Sistema: **runtime** (inicialização), subsistema específico não confirmado.

## 10082e7a — size 581
- Assinatura: `undefined4 FUN_10082e7a(void)`.
- Evidências: guard `DAT_100fe7e8 == 0`; atribui `PTR_DAT_100e549c/54a0 = &DAT_100e54a6`; buffer `local_22[14]`; chama `FUN_10079cd3`, `FUN_1008433f`, `FUN_1008609a`, `FUN_100861d2`.
- Provável função: inicialização de recurso/estado (ponteiros globais e buffer pequeno), possivelmente sockets/rede dado padrão de init, mas não confirmado.
- Sistema: **runtime** (possível rede — incerto).

## 1007eee5 — size 535
- Assinatura: `bool FUN_1007eee5(uint param_1, double *param_2, uint param_3)`.
- Evidências: máscara `param_1 & 0x1f`, bits 8 e 4; chama `FUN_1007f3a8(1/4)`; opera com `double`.
- Provável função: manipulação de flags de ponto flutuante/exceções (atualiza estado de FP).
- Sistema: **runtime/utilidade** (matemática/FP).

## 100820ef — size 520
- Assinatura: `int * FUN_100820ef(uint param_1)`.
- Evidências: `PTR_LOOP_100e7be0`, blocos de `0x1000`, busca por `param_1` em tabela de blocos; chama `FUN_10081df7`, `FUN_100822f7`.
- Provável função: localização de bloco de memória em tabela global por endereço.
- Sistema: **runtime/utilidade** (gerenciador de memória).

## 1007df26 — size 518
- Assinatura: `undefined4 FUN_1007df26(undefined4 param_1, uint param_2, ushort param_3)`.
- Evidências: comparações com `0x7fff`, `0x700`, `0x7800`, uso de `float10`, `ABS`, pilha com valores de 16 bits.
- Provável função: operação matemática de comparação/escalamento de ponto flutuante.
- Sistema: **runtime/utilidade** (matemática).

## 10083496 — size 516
- Assinatura: `uint FUN_10083496(undefined4 param_1)`.
- Evidências: `FUN_10083a87(param_1)` (resolução de nome/endereço), `FUN_10080380`, callback `DAT_100feab8` com flags `0x1002/0x1001`, buffer `local_7c[120]`, globals `DAT_100feaa4/8/c`.
- Provável função: resolução/consulta de endereço de rede (estilo getaddrinfo/gethostbyname) com fallback.
- Sistema: **rede**.
---

Observação: nenhuma string estava disponível no digest; subsistemas GUI/avatar/cena não puderam ser confirmados para estas funções.
