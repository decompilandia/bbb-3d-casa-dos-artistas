# Decomp wave3 — digest-04

Baseado exclusivamente em `docs/wave3/data/digest-04.txt` (12 funções). Sem strings disponíveis; classificação por assinatura/chamadas/estruturas observadas.

## FUN_100169f9 (size=661)
- **Provável função:** travessia/iteração de estrutura indexada por sentinela `DAT_100faab0`; compara nó atual com sentinela e avança ponteiros (`piVar9`, `piVar8`, `piVar4`). Padrão idêntico à família 10017ebd/10018f2e, variando apenas a sentinela.
- **Sistema:** utilidade (runtime/estrutura de dados — árvore/heap com sentinela).

## FUN_10017ebd (size=661)
- **Provável função:** mesmo padrão de travessia que FUN_100169f9, com sentinela `DAT_100faad0`.
- **Sistema:** utilidade (runtime/estrutura de dados).

## FUN_10018f2e (size=661)
- **Provável função:** mesmo padrão de travessia, com sentinela `DAT_100faaec`.
- **Sistema:** utilidade (runtime/estrutura de dados).

## FUN_1001a088 (size=630)
- **Provável função:** aloca 24 bytes (`FUN_10003eea(0x18)`), inicializa três subcampos via `FUN_100304c2` (parametros byte/char nos offsets +8/+9/+10), com gestão de flags de construção (`-4`, `-0x10`). Construtor/factory de objeto composto.
- **Sistema:** utilidade (runtime/alocação e inicialização de objeto).

## FUN_10016e9e (size=519)
- **Provável função:** `__thiscall` operando sobre container de elementos de 16 bytes; desloca blocos (cópia de 4 words) e insere `param_3` elementos a partir de `param_2`. Inserção em vetor/array dinâmico.
- **Sistema:** utilidade (container/vetor).

## FUN_1001a9ee (size=398)
- **Provável função:** `__thiscall` sobre buffer de bytes; calcula crescimento (`param_4-param_3`) e realoca quando capacidade insuficiente (padrão vector growth). Inserção de intervalo de bytes.
- **Sistema:** utilidade (container/buffer de bytes).

## FUN_1001b0cd (size=374)
- **Provável função:** `__thiscall` similar a FUN_1001a9ee, inserindo `param_3` bytes a partir de `param_2` com realocação/growth.
- **Sistema:** utilidade (container/buffer de bytes).

## FUN_10016d4d (size=337)
- **Provável função:** `__thiscall` inserção de nó em árvore ordenada com sentinela `DAT_100faab0`: `operator_new(0x14)`, campos `[0]=sentinela, [1]=param_4, [2]=sentinela, [3]=*param_5`, incrementa contador `+0xc`; decide posição por `*param_5 < param_4[3]`. Nó de 20 bytes.
- **Sistema:** utilidade (árvore ordenada por chave uint).

## FUN_10018211 (size=337)
- **Provável função:** mesmo padrão de inserção em árvore, sentinela `DAT_100faad0`.
- **Sistema:** utilidade (árvore ordenada por chave uint).

## FUN_10019282 (size=337)
- **Provável função:** mesmo padrão de inserção em árvore, sentinela `DAT_100faaec`.
- **Sistema:** utilidade (árvore ordenada por chave uint).

## FUN_100197dc (size=298)
- **Provável função:** `__fastcall` com buffer local de 63 ints e offset base `DAT_100fab40` + `FUN_10020281()`; itera (`do` com `iVar3=0`) e chama `FUN_10019994`, `FUN_1001a999`, `FUN_100870d2/de`. Processamento/iteração sobre coleção com callbacks.
- **Sistema:** utilidade (runtime/processamento de coleção).

## FUN_10019a7b (size=265)
- **Provável função:** `__thiscall` com buffer local de 63 ints; itera de `param_2` a `param_2+param_3`, base `DAT_100fab3c` + `FUN_10020281()`, chamando `FUN_100870de`/`FUN_10087108`. Cópia/transformação de intervalo.
- **Sistema:** utilidade (runtime/processamento de intervalo).
