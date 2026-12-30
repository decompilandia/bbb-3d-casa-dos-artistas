# Wave 3 — Decompilação digest-11

Relatório baseado exclusivamente em `docs/wave3/data/digest-11.txt` (12 funções). Sem strings disponíveis; classificação por assinatura, tamanho, chamadas e padrão do código inicial.

## 10051f50 (size=1962)
- Assinatura: `void __thiscall FUN_10051f50(int param_1, undefined4 param_2, int param_3)`.
- Características: muitas variáveis `float`/ponteiros para float, uso de `float10`, vários locais; chama `FUN_10007bda`, `FUN_1000882f`, `FUN_1002ec8c`, `FUN_1002eca4`, `FUN_10031070`, `FUN_1003c490`, `FUN_10047610`, `FUN_100500b0`, `FUN_10050330`, `FUN_10051a20`.
- Provável função: processamento numérico/geométrico sobre dados associados a `this` (transformações de vetores/posições), possivelmente atualização de estado de objeto.
- Sistema: avatar/cena (geometria/transformações).

## 1004cc20 (size=1586)
- Assinatura: `undefined4 FUN_1004cc20(undefined4 param_1, int param_2, char param_3)`.
- Características: muitos floats e shorts locais; chamadas incluem `FUN_10007796`, `FUN_10007912`, `FUN_10031070`, `FUN_1003d220`, `FUN_100419b0`, `FUN_100428a0`, recursão em `FUN_1004cc20`, `FUN_1004de70`, `FUN_1004e1a0`.
- Provável função: rotina de parsing/processamento de estrutura de dados com flag (`param_3`), possivelmente leitura/validação de dados de cena ou rede.
- Sistema: cena/rede (processamento de dados).

## 1004c680 (size=1425)
- Assinatura: `undefined4 FUN_1004c680(undefined4 param_1, int param_2)`.
- Características: shorts/floats locais; chamadas incluem `FUN_10007796`, `FUN_10031070`, `FUN_1003d220`, `FUN_100419b0`, `FUN_100428a0`, recursão em `FUN_1004c680`, `FUN_1004de70`, `FUN_1004e1a0`.
- Provável função: variante sem flag da rotina anterior (`1004cc20`), processamento/parsing de estrutura similar.
- Sistema: cena/rede (processamento de dados).

## 100560f0 (size=1029)
- Assinatura: `void __thiscall FUN_100560f0(int param_1, undefined4 *param_2, int *param_3)`.
- Características: manipulação de ponteiros `int*`/`undefined4*`, iteração com `param_3`, uso de global `DAT_100fda5c`, chamadas `FUN_10055d20`, recursão em `FUN_100560f0`, e funções de alocação/memória `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`.
- Provável função: operação sobre container/estrutura encadeada (inserção/remoção/iteração), com alocação dinâmica.
- Sistema: runtime/utilidade (containers).

## 1004f2a0 (size=1021)
- Assinatura: `void __thiscall FUN_1004f2a0(int param_1, undefined4 *param_2, int *param_3)`.
- Características: padrão muito semelhante a `100560f0`/`100567c0`; usa global `DAT_100fcad0`; chama `FUN_1004fa80`, recursão em `FUN_1004f2a0`, e `FUN_100694b4`/`FUN_10069550`/`FUN_10069565`.
- Provável função: operação sobre container/estrutura encadeada associada a outro tipo de nó (global diferente).
- Sistema: runtime/utilidade (containers).

## 100567c0 (size=1021)
- Assinatura: `void __thiscall FUN_100567c0(int param_1, undefined4 *param_2, int *param_3)`.
- Características: padrão idêntico aos containers acima; usa global `DAT_100fda64`; chama `FUN_10057170`, recursão em `FUN_100567c0`, e `FUN_100694b4`/`FUN_10069550`/`FUN_10069565`.
- Provável função: operação sobre container/estrutura encadeada (terceira variante de nó).
- Sistema: runtime/utilidade (containers).

## 10050570 (size=1009)
- Assinatura: `void __fastcall FUN_10050570(undefined4 *param_1)`.
- Características: floats e buffers locais de 12 bytes (vetores 3D); chamadas `FUN_10008812`, `FUN_1000b31f`, `FUN_1000b81f`, `FUN_10031070`, `FUN_10032400`, `FUN_1003b7b0`, `FUN_1003c470`, recursão em `FUN_10050570`.
- Provável função: atualização de transformação/posicionamento de objeto (processamento de vetores 3D).
- Sistema: avatar/cena.

## 1004e3f0 (size=972)
- Assinatura: `void __fastcall FUN_1004e3f0(int param_1)`.
- Características: floats e muitos locais (incluindo `uint`, `ushort*`); chamadas `FUN_1000aac7`, `FUN_1000b81f`, `FUN_10031070`, `FUN_10032400`, recursão em `FUN_1004e3f0`, `FUN_1004ef90`, `FUN_1004f0f0`, `FUN_1004f270`.
- Provável função: processamento/animação de objeto (atualização de estado com múltiplas sub-rotinas).
- Sistema: avatar/cena.

## 1004c290 (size=953)
- Assinatura: `undefined4 FUN_1004c290(undefined4 param_1)`.
- Características: shorts/uints locais; chamadas `FUN_100419b0`, `FUN_100428a0`, recursão em `FUN_1004c290`, `FUN_1004de70`, `FUN_1004e1a0`, `FUN_10075bff`.
- Provável função: parsing/processamento de dados de estrutura (possivelmente rede/cena) com recursão.
- Sistema: cena/rede (processamento de dados).

## 1004d260 (size=903)
- Assinatura: `undefined4 FUN_1004d260(undefined4 param_1, int param_2, char param_3)`.
- Características: floats/shorts locais; chamadas `FUN_100419b0`, `FUN_100428a0`, recursão em `FUN_1004d260`, `FUN_1004de70`, `FUN_1004e1a0`.
- Provável função: variante com flag de `1004c290`/`1004cc20`, processamento de dados de cena/rede.
- Sistema: cena/rede (processamento de dados).

## 1004e8b0 (size=887)
- Assinatura: `undefined4 __fastcall FUN_1004e8b0(int param_1)`.
- Características: aritmética de ponteiros com divisão por `0x38` (structs de 56 bytes); chamadas `FUN_10027b2b`, `FUN_10027bd7`, `FUN_1002ec8c`, `FUN_1002eca4`, recursão em `FUN_1004e8b0`.
- Provável função: gerenciamento/iteração de array de structs de 56 bytes (container de baixo nível).
- Sistema: runtime/utilidade (containers).

## 1004ec30 (size=854)
- Assinatura: `undefined4 __thiscall FUN_1004ec30(int param_1, int param_2)`.
- Características: muitos floats; chamadas `FUN_10007bda`, `FUN_10027b2b`, `FUN_10027bd7`, `FUN_1002ec8c`, `FUN_1002eca4`, `FUN_10031070`, recursão em `FUN_1004ec30`.
- Provável função: processamento geométrico/numérico sobre `this` (transformações), com suporte de container/alocação.
- Sistema: avatar/cena (geometria/transformações).
