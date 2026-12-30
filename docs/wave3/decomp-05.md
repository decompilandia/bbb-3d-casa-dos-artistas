# Decomp 05 — análise de funções (digest-05)

Baseado apenas em `docs/wave3/data/digest-05.txt`. Sem strings disponíveis; classificações são inferências a partir de assinatura, chamadas e cabeçalho.

## 1001f8f6 (size=1022)
- Provável: função de processamento de objeto/estrutura de maior porte, condicionada por flag global `DAT_100fae06` (se setada pula para `LAB_1001fb2e`); chama helpers do mesmo módulo (`FUN_1001f52b`, `FUN_1001f58e`, `FUN_1001f5db`, `FUN_1001f67d`) e funções auxiliares `FUN_1001fd42`, `FUN_10026f2b`, `FUN_10026f36`, `FUN_1002d359`, `FUN_1002d36f`.
- Sistema: possivelmente avatar/cena com interação de GUI (chamadas para `FUN_1002d3*`).

## 1001e323 (size=780)
- Provável: dispatcher/tratador de mensagem ou evento, com parâmetros lidos de `unaff_EBP` (`iVar10`, `uVar1`, `uVar5`); caso `iVar10 == 0x10` segue para `LAB_1001e43f`; despacha para `FUN_1001ab7c`, `FUN_1001e2c3`, `FUN_1001e62f`, `FUN_1001e69f`, `FUN_1001e6e1`, `FUN_1001e827`.
- Sistema: possivelmente rede/runtime (protocolo/mensagens).

## 1001ff3b (size=766)
- Provável: processamento de estrutura/buffer apontado por `puVar9`; se `*(puVar9+8)==0` retorna 0; inicializa com `FUN_10001fd7(0)` e `FUN_10001e5b(puVar9,0,DAT_100d1420)`.
- Sistema: runtime/utilidade (manipulação de dados/estrutura).

## 1001b26f (size=661)
- Provável: iteração/manipulação de lista/coleção cujo sentinela global é `DAT_100facdc`; compara `*piVar9` com esse sentinela; chama `FUN_1001c4da` e helpers `FUN_1001c22e`, `FUN_1001c272`.
- Sistema: utilidade/runtime (container/lista).

## 1001b714 (size=661)
- Provável: variante análoga a `1001b26f`, usando sentinela `DAT_100face4` e helper `FUN_1001c56a` (além de `FUN_1001c2f4`, `FUN_1001c338`).
- Sistema: utilidade/runtime (container/lista).

## 1001bbb9 (size=661)
- Provável: variante análoga, usando sentinela `DAT_100facec` e helper `FUN_1001c5fa` (além de `FUN_1001c3ba`, `FUN_1001c3fe`).
- Sistema: utilidade/runtime (container/lista).

## 1001ce30 (size=661)
- Provável: variante análoga, usando sentinela `DAT_100fad08` e helper `FUN_1001d3f5` (além de `FUN_1001d2d5`, `FUN_1001d319`).
- Sistema: utilidade/runtime (container/lista).

## 100208df (size=497)
- Provável: método de objeto (`__thiscall`) com múltiplos parâmetros (`param_2..param_6`), chamando `FUN_1001f538`, `FUN_10020401`, `FUN_1002041f`, `FUN_10020451`, `FUN_100207a6`.
- Sistema: possivelmente avatar/cena (processamento orientado a objeto).

## 1001c05e (size=464)
- Provável: crescimento/reserva de container estilo vetor (`*(param_1+8)`, `*(param_1+4)` e cálculo de capacidade em unidades de 4 bytes, condicionado a `param_3`).
- Sistema: utilidade (container).

## 10020451 (size=461)
- Provável: inicialização/obtenção de interface (uso de `FUN_10087156`, `DAT_100d36c0` e chamada virtual em `+0x50`), com limpeza de estrutura (`0x7c` bytes).
- Sistema: runtime (interface/COM ou similar).

## 1001ef2c (size=436)
- Provável: abertura/criação de recurso via `(*DAT_100d140c)(&DAT_100d3490,...)` e `FUN_10087150`, seguida de operação virtual e `FUN_100063b4`; usa `DAT_100d3470`/`DAT_100fad3c`.
- Sistema: runtime/utilidade (recurso/stream).

## 1001ed83 (size=425)
- Provável: processamento de string/nome armazenada em `DAT_100fad40` (`_strlen` + `FUN_10002204`), com abertura de recurso similar a `1001ef2c` (`DAT_100d140c`, `FUN_10087150`, `DAT_100d3470`).
- Sistema: utilidade (manipulação de string/recurso).
