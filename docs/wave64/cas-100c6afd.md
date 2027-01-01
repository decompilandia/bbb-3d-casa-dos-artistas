# Relatório de função decompilada

## Nome provável
`FUN_100c6afd` — provável rotina de preparação/desenho de geometria com flags de renderização (inferência).

## Assinatura
```c
uint FUN_100c6afd(int param_1, undefined4 param_2, uint param_3)
```

Parâmetros inferidos:
- `param_1`: ponteiro para estrutura/objeto de geometria ou entidade (inferência).
- `param_2`: parâmetro auxiliar repassado à rotina de desenho, possivelmente câmera/contexto (inferência).
- `param_3`: máscara de flags de renderização/opções.

Retorno: `uint`, resultado da chamada final de desenho (inferência).

## Comportamento passo a passo
1. Chama `FUN_100ce919()` e armazena o resultado em `uVar1`.
2. Se o valor em `*(PTR_DAT_1011b8c4 + 0x1c)` for igual a esse resultado, zera `DAT_101337d8`.
3. Se `param_1 == 0`, define `DAT_101337d8 = 0xe` e retorna `uVar1 & 0xffffff00` (limpa o byte baixo).
4. Lê `uVar1 = *(uint *)(param_1 + 0x10c)`, tratado como contagem base de geometria (inferência).
5. Ajusta `uVar1` conforme bits de `param_3`:
   - Se bit `0x800000` estiver ativo: `uVar1 = (uVar1 << 4) / 0x1c`.
   - Senão, se bit `0x400000` estiver ativo: `uVar1 = (uVar1 * 0x24) >> 6`.
   - Senão, se bit `0x2000000` estiver ativo: `uVar1 = (uVar1 << 3) / 0xe`.
   - Senão, se bits `0xc00` estiverem zerados e bit `0x10` ativo: `uVar1 <<= 1`.
6. Se bit `0x40` estiver ativo: `uVar1 <<= 1`.
   - Senão, se bit `0x4000000` estiver ativo: `uVar1 *= *(int *)(param_1 + 0x120)`.
7. Chama `FUN_100c69d2(param_1, param_2, 0, uVar1, param_3)` e retorna seu resultado.

## Globais e estruturas
- `PTR_DAT_1011b8c4`: ponteiro para estrutura global; campo em offset `+0x1c` é comparado com retorno de `FUN_100ce919()` (inferência: estado/dispositivo atual).
- `DAT_101337d8`: variável global de estado, recebe `0` ou `0xe`.
- `param_1 + 0x10c`: campo `uint`, contagem base usada nos cálculos (inferência: vértices/triângulos/índices).
- `param_1 + 0x120`: campo `int`, multiplicador usado quando bit `0x4000000` está ativo (inferência: número de superfícies/submalhas).

## Chamadas importantes
- `FUN_100ce919()`: obtém valor de estado/contexto comparado com global.
- `FUN_100c69d2(...)`: rotina final de desenho/processamento, recebe a contagem ajustada.

## Pseudocódigo limpo
```c
uint FUN_100c6afd(int obj, undefined4 aux, uint flags)
{
    uint state = FUN_100ce919();

    if (*(uint *)(PTR_DAT_1011b8c4 + 0x1c) == state) {
        DAT_101337d8 = 0;
    }

    if (obj == 0) {
        DAT_101337d8 = 0xe;
        return state & 0xffffff00;
    }

    uint count = *(uint *)(obj + 0x10c);

    if ((flags & 0x800000) == 0) {
        if ((flags & 0x400000) != 0) {
            count = (count * 0x24) >> 6;
        } else if ((flags & 0x2000000) != 0) {
            count = (count << 3) / 0xe;
        } else if (((flags & 0xc00) == 0) && ((flags & 0x10) != 0)) {
            count <<= 1;
        }
    } else {
        count = (count << 4) / 0x1c;
    }

    if ((flags & 0x40) != 0) {
        count <<= 1;
    } else if ((flags & 0x4000000) != 0) {
        count *= *(int *)(obj + 0x120);
    }

    return FUN_100c69d2(obj, aux, 0, count, flags);
}
```