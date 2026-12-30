# Wave 3 — Decompilação 01 (digest-01)

Relatório por função, baseado apenas no digest `docs/wave3/data/digest-01.txt`. Classificação de sistema entre: rede, GUI, avatar, cena, runtime, utilidade. Incertezas marcadas.

## 10008cbc (size=509)
- Provável função: processamento de vetores 3D (locais `local_* [12]` = 3 floats) e transformações encadeadas; chama rotinas de vetor/matrix (`FUN_10007604`, `FUN_10007bda`, `FUN_100084b4`, `FUN_100087b3`, `FUN_10008942`, recursão em si, `FUN_10008eb9`, `FUN_10008edc`, `FUN_10008f17`) e `FUN_10042fe0`.
- Sistema: cena (matemática 3D).

## 10009824 (size=444)
- Provável função: carregamento de heightmap/terreno; em caso de falha lança exceção com a mensagem "Unable to load heightmap image" (via `FUN_1001fe83` e `__CxxThrowException_8`). Usa `FUN_10026e53(..., 0x4000)`.
- Sistema: cena (terreno/heightmap).

## 1000862f (size=388)
- Provável função: operação matemática 3D com parâmetros (int, float, int, float) e locais float; encadeia `FUN_100084b4`, `FUN_100087b3`, `FUN_10008942` e rotinas `FUN_100449f0`, `FUN_1004fdf0`, `FUN_1004feb0`, `FUN_1004fec0`, `FUN_1004fed0`, `FUN_1004fee0`.
- Sistema: cena (matemática 3D).

## 100070fb (size=386)
- Provável função: rotina com `strlen` sobre `DAT_100dec48` e comparação do resultado de `FUN_1000cd02` com `DAT_100d1420`; libera/valida algo via `FUN_10004083`/`FUN_10003f9a`. Possível verificação/lookup de string global.
- Sistema: runtime/utilidade (baixa confiança; não há evidência de rede/GUI/avatar).

## 100060a4 (size=337)
- Provável função: `__thiscall` que aloca nó (`operator_new(0x18)`) e o insere em estrutura (lista/árvore), ajustando ponteiros e contador `*(param_1+0xc)`; chama `FUN_10006435`.
- Sistema: utilidade (estrutura de dados).

## 10007a8b (size=335)
- Provável função: transformação 3D com 6 floats + int; locais floats/vetores; chama `FUN_100075b7`, `FUN_10007bda`, `FUN_10007c2b`, `FUN_10007c5d`, `FUN_10007cc4`, `FUN_10042bc0`, `FUN_10042fe0`.
- Sistema: cena (transformação 3D).

## 1000898d (size=308)
- Provável função: operação 3D com parâmetros (int, float, float) e locais float; chama `FUN_100084b4`, `FUN_10008ac1`, `FUN_10008ae1`, `FUN_10008b55` e `FUN_100449f0`/`FUN_1004feb0`/`fec0`/`fed0`/`fee0`.
- Sistema: cena (matemática 3D).

## 1000a6ec (size=291)
- Provável função: `__thiscall` sobre dois ponteiros float com muitas variáveis float; cálculo matemático denso (possivelmente quaternion/interpolação). Apenas recursão em si aparece nas chamadas.
- Sistema: cena (matemática 3D) — avatar não confirmado.

## 10007796 (size=249)
- Provável função: `__thiscall` que multiplica matrizes 3x3, gravando em `DAT_100fc1a8` com stride `uVar1*9` (9 floats), usando `DAT_100fa960 & 0x3f` como índice circular.
- Sistema: cena (matrizes).

## 100095ef (size=247)
- Provável função: carrega recurso via `FUN_10030ac2`, chama `FUN_10048b00`, aloca objeto com `operator_new(0x27c)` e inicializa; libera/valida com `FUN_10004083`/`FUN_10003f9a`. Possível instanciação de objeto/modelo.
- Sistema: cena/avatar (baixa confiança).

## 1000882f (size=220)
- Provável função: `__fastcall` que calcula inversa de matriz 3x3 (determinante via `FUN_1000890b`, divisão por `_DAT_100d14a8`) gravando em `DAT_100fc1a8` com stride `uVar1*9`.
- Sistema: cena (matrizes).

## 10006d17 (size=214)
- Provável função: chama `FUN_10040050(iVar1, ...)`, valida/libera `iVar1` com `FUN_10004083`/`FUN_10003f9a`, consulta `FUN_10040780(0)` e compara floats com `_DAT_100d14a8`. Possível verificação/condição geométrica.
- Sistema: cena/runtime (baixa confiança).
", path: "docs/wave3/decomp-01.md"}