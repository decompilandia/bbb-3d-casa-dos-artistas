# Relatório de análise — 12 funções decompiladas (wave 3)

Fonte: `docs/wave3/data/digest-12.txt`. Análise baseada apenas nas informações do digest (endereço, tamanho, strings, chamadas, início do C). Sem strings disponíveis, as inferências são aproximadas.

## 1005bd00 (size=3086)
- Assinatura: `undefined4 * __thiscall FUN_1005bd00(undefined4 *param_1, int param_2)`.
- Chamadas: FUN_10015f69, FUN_10015fce, FUN_1001601f, FUN_10016655, FUN_10016917, FUN_100169a2, FUN_100170a5, FUN_1001711d, FUN_10027b2b, FUN_1002ec8c.
- Início: construtor/objeto com floats, bytes, ponteiros; muitas variáveis locais de ponto flutuante.
- Provável função: construção/inicialização de uma estrutura/objeto com dados numéricos (possivelmente transformação/estado geométrico).
- Sistema: cena/avatar (geometria/transform), a confirmar.

## 100604f0 (size=1771)
- Assinatura: `void FUN_100604f0(uint *param_1, int param_2, char param_3, char param_4, undefined4 param_5)`.
- Chamadas: FUN_1001c05e, FUN_10043d00, FUN_10044030, FUN_100604f0 (recursão), FUN_10060be0, FUN_10062580, FUN_100628d0, FUN_10062bd0, FUN_10069565.
- Início: processamento sobre `uint*`, com locals uint/int; chamadas recursivas.
- Provável função: processamento/iteração sobre coleção de inteiros/índices, possivelmente ordenação/filtragem.
- Sistema: utilidade/runtime (manipulação de dados), a confirmar.

## 10064d20 (size=1549)
- Assinatura: `void __thiscall FUN_10064d20(int param_1, int *param_2)`.
- Chamadas: FUN_1003e140, FUN_10062f90, FUN_10064d20 (recursão), FUN_10067d30.
- Início: muitas variáveis float; globals sobrepostos.
- Provável função: cálculo geométrico com ponto flutuante (transformação/interpolação) sobre objeto.
- Sistema: cena/avatar (geometria), a confirmar.

## 10057960 (size=1536)
- Assinatura: `undefined2 FUN_10057960(float *param_1, float *param_2, undefined4 *param_3, float *param_4, float *param_5, float param_6, float *param_7)`.
- Chamadas: FUN_10007bda, FUN_10008eb9, FUN_1000aaa5, FUN_10031070, FUN_100367a0, FUN_1003b7b0, FUN_1003c490, FUN_10057960 (recursão), FUN_10057f60.
- Início: cálculo com floats e locals float.
- Provável função: rotina matemática/geométrica (possivelmente teste/interpolação) retornando código curto.
- Sistema: cena/avatar (geometria), a confirmar.

## 1005a240 (size=1481)
- Assinatura: `undefined4 __thiscall FUN_1005a240(int param_1, int param_2, int param_3)`.
- Chamadas: FUN_10007bda, FUN_10007c5d, FUN_10008942, FUN_10008eb9, FUN_10008edc, FUN_1005a240 (recursão), FUN_1005a810, FUN_10075bff.
- Início: floats/bool/char; locals float/uint.
- Provável função: processamento condicional com floats (possivelmente colisão/visibilidade).
- Sistema: cena (render/colisão), a confirmar.

## 10057fc0 (size=1442)
- Assinatura: `byte __thiscall FUN_10057fc0(float *param_1, int param_2, float param_3, float *param_4)`.
- Chamadas: FUN_10008eb9, FUN_1000b31f, FUN_1000b81f, FUN_10031070, FUN_10032400, FUN_1003b7b0, FUN_1003c470, FUN_1003c490, FUN_10057960, FUN_10057fc0 (recursão).
- Início: muitos bytes/floats locais.
- Provável função: rotina geométrica retornando byte (possivelmente teste booleano de interseção).
- Sistema: cena/avatar (geometria), a confirmar.

## 1005a810 (size=1253)
- Assinatura: `uint FUN_1005a810(float *param_1, float *param_2)`.
- Chamadas: FUN_10008eb9, FUN_1000b31f, FUN_1000b81f, FUN_10031070, FUN_10032400, FUN_100367a0, FUN_1003b7b0, FUN_1003c470, FUN_10058570, FUN_1005a810 (recursão).
- Início: floats/bools; locals float.
- Provável função: cálculo geométrico retornando uint (possivelmente hash/índice/flags).
- Sistema: cena/avatar (geometria), a confirmar.

## 1005fba0 (size=1240)
- Assinatura: `void __fastcall FUN_1005fba0(int param_1)`.
- Chamadas: FUN_10015db9, FUN_10027b2b, FUN_1002ec8c, FUN_1002eca4, FUN_10036d90, FUN_10040f20, FUN_1005fba0 (recursão), FUN_10062740, FUN_10062f90, FUN_10064270.
- Início: ponteiros undefined4*, floats, locais com void*/uint.
- Provável função: processamento/limpeza de estrutura (possivelmente destrutor/atualização) com alocação.
- Sistema: runtime/GUI (gerenciamento de objetos), a confirmar.

## 100574a0 (size=1205)
- Assinatura: `byte FUN_100574a0(int param_1, float param_2, float *param_3, float *param_4, float *param_5)`.
- Chamadas: FUN_10008eb9, FUN_1000b31f, FUN_1000b81f, FUN_10031070, FUN_10032400, FUN_100367a0, FUN_1003b7b0, FUN_1003c470, FUN_100574a0 (recursão), FUN_10057960.
- Início: floats locais.
- Provável função: rotina geométrica retornando byte (possivelmente teste/interpolação).
- Sistema: cena/avatar (geometria), a confirmar.

## 10060080 (size=1087)
- Assinatura: `undefined4 * FUN_10060080(int param_1)`.
- Chamadas: FUN_1003e140, FUN_1005a0a0, FUN_10060080 (recursão), FUN_100604c0, FUN_100604f0, FUN_10060eb0, FUN_10062450, FUN_10062810, FUN_10062c10, FUN_10062e50.
- Início: floats/ponteiros int*, locais com ponteiros.
- Provável função: criação/alocação de estrutura (factory) e inicialização.
- Sistema: runtime/utilidade, a confirmar.

## 1005b370 (size=1021)
- Assinatura: `void __thiscall FUN_1005b370(int param_1, undefined4 *param_2, int *param_3)`.
- Chamadas: FUN_1005b320, FUN_1005b370 (recursão), FUN_100694b4, FUN_10069550, FUN_10069565.
- Início: manipulação de ponteiros int/undefined4, iteração com DAT_100fdd14.
- Provável função: iteração/inserção em coleção (lista/árvore) com sentinela.
- Sistema: utilidade/runtime (estruturas de dados), a confirmar.

## 1005e1b0 (size=1021)
- Assinatura: `void __thiscall FUN_1005e1b0(int param_1, undefined4 *param_2, int *param_3)`.
- Chamadas: FUN_1005e1b0 (recursão), FUN_1005ea50, FUN_100694b4, FUN_10069550, FUN_10069565.
- Início: manipulação de ponteiros int/undefined4, iteração com DAT_100fdd40.
- Provável função: iteração/inserção em coleção (lista/árvore) com sentinela, variante de 1005b370.
- Sistema: utilidade/runtime (estruturas de dados), a confirmar.
