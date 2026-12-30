# Relatório wave4 — digest-00 (Casa dos Artistas / Blitz3D)

Base: `docs/wave4/data/digest-00.txt` (12 funções). Inferências somente a partir do digest (assinaturas, calls, strings quando presentes).

## 10005e30 (size 1338) — `undefined * FUN_10005e30(int *param_1)`
- Provável função: rotina grande que recebe ponteiro para int e manipula estruturas internas, chamando várias helpers (`FUN_10001dfb`, `FUN_10001fd0`, `FUN_1000229a`, `FUN_10003290`, `FUN_10004020`, `FUN_100045d0`, `FUN_10004660`, `FUN_100047a0`, `FUN_10005a10`, `FUN_10005a30`); retorna ponteiro genérico (`undefined *`).
- Sistema: não determinável com segurança pelo digest; padrão de helpers internos sugere utilidade/estrutura de dados (possível construção/transformação de objeto), sem evidência de rede/GUI/avatar/cena específica.
- Evidência: sem strings; muitas chamadas a funções do mesmo módulo.

## 10007500 (size 1017) — `void __thiscall FUN_10007500(int param_1, undefined4 *param_2, int *param_3)`
- Provável função: inserção/ajuste em estrutura de árvore/container indexada por `int` (sentinel `DAT_1012ad44`), com realocação/ligação de nós e chamada de `FUN_10008bb0`.
- Sistema: utilidade (container/árvore ordenada), usado como base por outras rotinas.
- Evidência: padrão `__thiscall`, comparação com sentinel, manipulação de ponteiros de nó.

## 10007c70 (size 1017) — `void __thiscall FUN_10007c70(int param_1, undefined4 *param_2, int *param_3)`
- Provável função: variante da anterior para sentinel `DAT_1012ad3c` (inserção/ajuste em container/árvore), chamando `FUN_10008b00`.
- Sistema: utilidade (container/árvore ordenada).
- Evidência: estrutura muito similar a 10007500, sentinel diferente (`ad3c` vs `ad44`).

## 10001675 (size 899) — `void FUN_10001675(void)`
- Provável função: rotina de inicialização/loop que obtém string via vtable `DAT_1012ab88` (+4), trata caso nulo (`FUN_100019f8`) e chama várias helpers (`FUN_100019f8`, `FUN_10001a11`, `FUN_10001a98`, `FUN_10001b28`, `FUN_10001cf2`, `FUN_10001e54`, `FUN_10001fa4`, `FUN_10001fd0`, `FUN_100021a9`).
- Sistema: runtime/utilidade; sem strings no digest, não dá para associar a rede/GUI/avatar/cena com segurança.
- Evidência: chamada inicial `FUN_10099a6c`; uso de ponteiro de função virtual.

## 100066a0 (size 826) — `undefined * FUN_100066a0(void)`
- Provável função: rotina que retorna ponteiro genérico e orquestra helpers internos (`FUN_10001e54`, `FUN_10001fd0`, `FUN_100021fe`, `FUN_10005a10`, `FUN_10005a30`, `FUN_10003bd70`, `FUN_10055ab0`, `FUN_10055ba0`).
- Sistema: não determinável; padrão sugere utilidade/alocação ou carregamento indireto, sem strings de domínio.
- Evidência: sem strings; chamadas a helpers de níveis diferentes.

## 100027f4 (size 671) — `void FUN_100027f4(void)`
- Provável função: iteração/processamento sobre coleção com sentinel `DAT_1012aba0`, chamando `FUN_100030d8` e helpers de iteração (`FUN_10002fd6`, `FUN_1000301a`).
- Sistema: utilidade (iterador/container).
- Evidência: comparação de ponteiro com sentinel e avanço por `+2` (padrão de lista encadeada).

## 100023bd (size 661) — `void FUN_100023bd(void)`
- Provável função: iteração/processamento sobre coleção com sentinel `DAT_1012ab98`, chamando `FUN_10002711` e helpers (`FUN_10002dc3`, `FUN_10002e07`).
- Sistema: utilidade (iterador/container).
- Evidência: padrão análogo a 100027f4, sentinel `ab98`.

## 10003b60 (size 646) — `undefined1 FUN_10003b60(void)`
- Provável função: inicialização sequencial de subsistemas, com mensagens de erro: "basic create failed", "math create failed", "string create failed"; chama `FUN_10006c80`, `FUN_100038b80` (no digest: `FUN_10038b80`), `FUN_10009350`, `FUN_10006e20`.
- Sistema: runtime (bootstrap de módulos básicos/mat/string).
- Evidência: strings explícitas de criação de subsistemas e limpeza em falha.

## 10005790 (size 625) — `void FUN_10005790(int *param_1)`
- Provável função: liberação/destruição de estrutura apontada por `param_1`, percorrendo nós (`local_10`, `local_4`, `local_c`, `local_14`, `local_18`) e chamando helpers (`FUN_10004a20`, `FUN_10005a10`, `FUN_10005a30`, `FUN_10005a50`, `FUN_10005aa0`, `FUN_10005ac0`, `FUN_10007430`, `FUN_10007500`, `FUN_10007900`).
- Sistema: utilidade/runtime (gerenciamento de memória/estruturas).
- Evidência: guards de nulo e múltiplos campos locais típicos de travessia/liberação.

## 100084b0 (size 611) — `void __thiscall FUN_100084b0(..., int *param_4, int *param_5)`
- Provável função: alocação de nó (`operator_new(0x18)`) e inserção em estrutura ordenada por chave `int` (`*param_5` comparado a `param_4[3]`), sentinel `DAT_1012ad3c`.
- Sistema: utilidade (container/árvore).
- Evidência: `operator_new(0x18)`, incremento de contador em `param_1+0xc`, ligações de ponteiros.

## 10008830 (size 611) — `void __thiscall FUN_10008830(..., int *param_4, uint *param_5)`
- Provável função: análoga a 100084b0, mas chave `uint` e sentinel `DAT_1012ad44`.
- Sistema: utilidade (container/árvore).
- Evidência: mesma estrutura, parâmetro `uint *param_5`.

## 10006fa0 (size 609) — `void FUN_10006fa0(code *param_1)`
- Provável função: registro de tipos e funções do runtime BlitzBasic (strings `_bbIntType`, `_bbFltType`, `_bbStrType`, `_bbCStrType`, `_bbStrLoad`, `_bbStrRelease`, `_bbStrStore`, `_bbStrCompare`, `_bbStrConcat`, conversões, arrays, vetores, objetos) via callback `param_1`.
- Sistema: runtime (registro de API/VM).
- Evidência: strings explícitas de tipos e operações Blitz.
