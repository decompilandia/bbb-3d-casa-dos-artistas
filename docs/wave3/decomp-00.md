# Relatório de análise — digest-00 (12 funções)

Baseado exclusivamente em `docs/wave3/data/digest-00.txt`.  
Observação: nenhuma das funções apresenta evidência direta de rede (sockets/HTTP/etc.) no digest; as classificações abaixo refletem apenas o que aparece nos endereços, tamanhos, chamadas e trechos iniciais.

## 1. `FUN_10001680` (0x10001680, size=907)
- **Provável função:** rotina de inicialização/fluxo principal da aplicação. Chama `FUN_1007622c`, obtém uma string via `DAT_100fa6c8 + 4`; se for nula, invoca `(*DAT_100d1070)(0,0x457,10)` e `FUN_10001a0b`; chama diversas rotinas internas (`FUN_10001a24`, `FUN_10001aa9`, `FUN_10001b2f`, `FUN_10001cf9`, `FUN_10001e5b`, `FUN_10001fab`, `FUN_10001fd7`, `FUN_100021af`).
- **Sistema:** runtime/GUI.

## 2. `FUN_100027fa` (0x100027fa, size=671)
- **Provável função:** operação sobre coleção/estrutura global `DAT_100fa6e0`: recebe ponteiro em `EBP+0xc`, chama `FUN_100030e2`, manipula ponteiros e usa helpers `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`.
- **Sistema:** cena/runtime (coleções).

## 3. `FUN_100023c3` (0x100023c3, size=661)
- **Provável função:** operação análoga à anterior, mas sobre a coleção/estrutura global `DAT_100fa6d8`; recebe ponteiro em `EBP+0xc`, chama `FUN_10002717` e manipula ponteiros com helpers `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`.
- **Sistema:** cena/runtime (coleções).

## 4. `FUN_10005549` (0x10005549, size=661)
- **Provável função:** operação de coleção/estrutura global `DAT_100fa88c`, com padrão semelhante às funções acima: recebe ponteiro em `EBP+0xc`, chama `FUN_100062fd` e usa helpers `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`.
- **Sistema:** cena/runtime (coleções).

## 5. `FUN_10005961` (0x10005961, size=661)
- **Provável função:** operação de coleção/estrutura global `DAT_100fa884`, com padrão semelhante: recebe ponteiro em `EBP+0xc`, chama `FUN_1000628b` e usa helpers `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`.
- **Sistema:** cena/runtime (coleções).

## 6. `FUN_1000501e` (0x1000501e, size=628)
- **Provável função:** registro de tipos e funções do runtime BlitzBasic via callback `param_1`: registra `_bbIntType`, `_bbFltType`, `_bbStrType`, `_bbCStrType`, `_bbStrLoad`, `_bbStrRelease`, `_bbStrStore`, `_bbStrCompare`, `_bbStrConcat`, `_bbStrToInt`, `_bbStrFromInt`, `_bbStrToFloat`, `_bbStrFromFloat`, `_bbStrConst`, `_bbDimArray`, `_bbUndimArray`, `_bbArrayBoundsEx`, `_bbVecAlloc`, `_bbVecFree`, `_bbVecBoundsEx`, `_bbObjNew`, entre outros.
- **Sistema:** runtime/utilidade.

## 7. `FUN_100047d7` (0x100047d7, size=557)
- **Provável função:** criação/alocação e manipulação de string: verifica ponteiro de entrada, aloca com `FUN_10003eea(0x18)` e usa helpers de string/conversão (`FUN_100041b0`, `FUN_10004245`, `FUN_10004083`, etc.).
- **Sistema:** utilidade/runtime (strings).

## 8. `FUN_1000147e` (`bbWinMain`, 0x1000147e, size=514)
- **Provável função:** ponto de entrada Windows (`__stdcall bbWinMain`): chama `(*DAT_100d107c)(0)`, `FUN_10076324`, obtém runtime via `runtimeGetRuntime()` em `DAT_100fa6c8`, chama `(**DAT_100fa6c8 + 0xc)` e depois `FUN_10001680`.
- **Sistema:** runtime/GUI.

## 9. `FUN_100010f8` (0x100010f8, size=467)
- **Provável função:** inicialização/registro de estrutura global: controla flag `DAT_100fa6a0`, define `_DAT_100fa6c4 = &PTR_LAB_100d1428` e chama `FUN_10075bff(&DAT_10001348)`; depende de parâmetro em `EBP+0x10`.
- **Sistema:** runtime.

## 10. `FUN_10003923` (0x10003923, size=351)
- **Provável função:** inicialização de subsistemas básicos com verificação de falha: `basic`, `math`, `string` e `stream` (mensagens `s_basic_create_failed_...`, `s_math_create_failed_...`, `s_string_create_failed_...`, `s_stream_create_failed_...`).
- **Sistema:** runtime.

## 11. `FUN_10002e55` (0x10002e55, size=343)
- **Provável função:** inserção/ligação de nó em coleção ordenada: aloca `operator_new(0x24)`, inicializa campos com `DAT_100fa6e0`, chama `FUN_1000319d(piVar2 + 3, param_5)` e ajusta ponteiros da coleção.
- **Sistema:** cena/runtime (coleções).

## 12. `FUN_10002c4d` (0x10002c4d, size=337)
- **Provável função:** inserção/ligação de nó em coleção ordenada: aloca `operator_new(0x18)`, inicializa campos com `DAT_100fa6d8`, chama `FUN_10006435(piVar2 + 3, param_5)` e ajusta ponteiros da coleção usando chave `uint *param_5`.
- **Sistema:** cena/runtime (coleções).
