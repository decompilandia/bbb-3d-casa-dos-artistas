# Decomp wave 3 — digest-06

Relatório baseado exclusivamente em `docs/wave3/data/digest-06.txt` (12 funções).

## 10022f11 (size=1200)
- **Provável função:** construtor/inicializador de objeto: recebe ponteiro em ECX/EBP, atribui campos (offsets 0, 0xc, +0xc, flags em +0xfb/+0xfd) e encadeia várias subfunções internas (`FUN_10022ea9`, `FUN_10022ed5`, `FUN_100236d1`, `FUN_10023765`, `FUN_10023784`, `FUN_100237a2`, `FUN_100237c0`, `FUN_100237d4`, `FUN_1002381e`).
- **Sistema:** runtime/objeto (inicialização).

## 10023b9f (size=1014)
- **Provável função:** método `__thiscall` que compara 12 bytes (`_memcmp`, tamanho 0xc) entre `param_2` e `this+0x11c`; se diferirem, segue ramo de atualização (chamadas internas `FUN_1002344d`, `FUN_100235bd`, `FUN_10023667`, `FUN_10023691`, `FUN_100236b0`).
- **Sistema:** avatar/cena (transformação/posição de 3 floats).

## 100257da (size=1004)
- **Provável função:** método `__thiscall` com múltiplos floats e ints (`param_3..param_6`, `param_6` char), cálculos com `float10`, variáveis locais float; chama `FUN_10024ddb`, `FUN_1002510b`, `FUN_1007740e`, `FUN_10077514`.
- **Sistema:** avatar/cena (movimento/animação/interpolação).

## 100210c9 (size=977)
- **Provável função:** função que retorna `undefined1 *`, usa `FUN_1003097c` e constante `DAT_100e28c4`, com strings/parsing implícito via stack; chama `FUN_10001b2f`, `FUN_10001e5b`, `FUN_10001fd7`, `FUN_10002204`, `FUN_1000cd02`, `FUN_1000f651`, `FUN_1002149a`.
- **Sistema:** utilidade/runtime (processamento de dados/recursos).

## 10025323 (size=828)
- **Provável função:** método `__thiscall` com loops aninhados sobre bytes (`bVar1/bVar2`), offsets `0x104`, `0x108`, `0xfc`, `0x100`; padrão de cópia/blitting de retângulo de pixels.
- **Sistema:** GUI/render.

## 10022088 (size=671)
- **Provável função:** função que itera lista ligada ponteiro em `DAT_100fae30`, com `piVar9/piVar10`, chamadas `FUN_10021ae2`, `FUN_10022b18`, `FUN_10022b5c`, `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`.
- **Sistema:** runtime/utilidade (gerenciamento de lista).

## 10022545 (size=661)
- **Provável função:** função análoga a `10022088`, operando sobre `DAT_100fae38`, com `FUN_10022bde`, `FUN_10022c22`, `FUN_10022cfe`.
- **Sistema:** runtime/utilidade (gerenciamento de lista).

## 100245c2 (size=661)
- **Provável função:** função análoga, operando sobre `DAT_100faee0`, com `FUN_1002458c`, `FUN_10024a67`, `FUN_10024aab`.
- **Sistema:** runtime/utilidade (gerenciamento de lista).

## 10026506 (size=606)
- **Provável função:** construtor/inicializador (ECX extraout): atribui `param_1` em `*ECX`, `param_2` em `ECX[0x8f]`, zera campos (`ECX[2]`, `ECX[3]`, `ECX[0x92]`), byte `param_3` e chama `FUN_10024ba8`, `FUN_10025120`, `FUN_1002526b`, `FUN_10026f4c`, `FUN_10028b9d`, `FUN_10029042`, `FUN_100294e7`.
- **Sistema:** runtime/objeto (inicialização).

## 10025e8e (size=575)
- **Provável função:** método `__thiscall` com parâmetros `uint` (param_2..param_6) e `char param_7`, cálculos de offsets `0x10c`, `0x3c`, comparações de intervalos; provável mapeamento/clipping de coordenadas/índices.
- **Sistema:** GUI/render ou cena (cálculo de região).

## 10021cd8 (size=464)
- **Provável função:** método `__thiscall` estilo realocação de vetor dinâmico (ponteiros `param_1+4/8/0xc`, divisão por 4, crescimento por `param_3`), chama `FUN_10069565`.
- **Sistema:** utilidade/runtime (container dinâmico).

## 10026782 (size=416)
- **Provável função:** limpeza/destrutor: chama método virtual `*piVar1+8`, loop consumindo `ECX[0xa2]` com `FUN_10027ab0` e `FUN_100283cf`, além de `FUN_10024c8c`, `FUN_10026da1`, `FUN_10026efc`, `FUN_1002749b`, `FUN_10027c06`, `FUN_10027c65`, `FUN_10027cc4`, `FUN_10027d23`.
- **Sistema:** runtime/objeto (finalização).
