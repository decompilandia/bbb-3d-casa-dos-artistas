# Decompilações — digest-09

Fonte: `docs/wave3/data/digest-09.txt` (12 funções). Análise baseada apenas em assinatura, tamanho, chamadas e início do C; sem strings no digest.

## 10035cc0 (size=2705)
- **Provável função:** rotina interna de processamento com variáveis float e ponteiros; chama várias funções internas (`FUN_10001e5b`, `FUN_10001fd7`, `FUN_10007bda`, `FUN_10008942`, `FUN_10008eb9`, `FUN_1000aac7`, `FUN_1000b270`, `FUN_1000b81f`, `FUN_10031070`, `FUN_10031a60`).
- **Sistema:** provável **cena** (manipulação numérica/transformação), sem confirmação.

## 1003b9f0 (size=2682)
- **Provável função:** atualização de estado com muitas variáveis float locais (`local_1d8`, `local_1d4`, ...), sugere cálculo de posição/vetores; chama `FUN_1003b9f0` recursivamente e `FUN_1003b430`/`FUN_1003b7b0`.
- **Sistema:** provável **cena** (atualização geométrica).

## 10039b60 (size=2138)
- **Provável função:** retorna `int *`; manipula vários inteiros/uint e estruturas locais; chama `FUN_10039b60` recursivamente e funções internas.
- **Sistema:** provável **utilidade/runtime** (gerenciamento de estrutura/container).

## 10032690 (size=1416)
- **Provável função:** retorna `undefined1 *`; recebe `int *`; usa `char *` e vários ponteiros; chama `FUN_10032690` recursivamente.
- **Sistema:** provável **utilidade** (produção/obtenção de buffer).

## 1003ccc0 (size=1370)
- **Provável função:** recebe `(undefined4, int)`; possui blocos locais de 12 bytes (`local_2a4`, `local_298`) e arrays, sugere vetores/matrizes 3D; chama funções de math/internas.
- **Sistema:** provável **cena** (transformações 3D).

## 10035790 (size=1325)
- **Provável função:** sem parâmetros; chama `FUN_10035790` recursivamente e funções de inicialização/internas (`FUN_10034c30`, `FUN_10034cd0`, `FUN_10035250`, `FUN_100368a0`, `FUN_10036ce0`).
- **Sistema:** provável **runtime** (inicialização/atualização de estado global).

## 10034770 (size=1216)
- **Provável função:** retorna `undefined4`; sem parâmetros; manipula pilha com arrays de inteiros e bytes; chama `FUN_10034770` recursivamente.
- **Sistema:** provável **runtime/utilidade**.

## 10037980 (size=1117)
- **Provável função:** método `__thiscall` com `ExceptionList` (tratamento de exceções C++), recebe ponteiros; chama `FUN_10038c20` e funções de alocação/SEH (`FUN_100694b4`, `FUN_10069550`, `FUN_10069565`).
- **Sistema:** provável **cena/GUI** (objeto C++ com gerenciamento de exceções); sem confirmação.

## 10033320 (size=1066)
- **Provável função:** método `__thiscall` similar ao anterior, com `DAT_100fb140` e SEH; chama `FUN_10033d30`.
- **Sistema:** provável **cena/GUI** (objeto C++), sem confirmação.

## 10038090 (size=1021)
- **Provável função:** método `__thiscall` similar, com `DAT_100fb24c` e SEH; chama `FUN_10038d60`.
- **Sistema:** provável **cena/GUI** (objeto C++), sem confirmação.

## 10034e10 (size=978)
- **Provável função:** sem parâmetros; chama funções internas (`FUN_10001fd7`, `FUN_10007cc4`, `FUN_100087b3`, `FUN_10008942`, `FUN_10008f17`, `FUN_100216e7`, `FUN_10034c30`, `FUN_10034cd0`, `FUN_10034e10`, `FUN_10035250`).
- **Sistema:** provável **runtime** (atualização/inicialização).

## 1003b430 (size=885)
- **Provável função:** retorna `uint`; recebe `(float *, undefined4, int *, float *, int, int)`; manipula floats locais e chama `FUN_100475d0`/`FUN_100475e0`/`FUN_100572d0`.
- **Sistema:** provável **cena** (teste geométrico/cálculo com floats, possivelmente colisão/raio).
EOF
