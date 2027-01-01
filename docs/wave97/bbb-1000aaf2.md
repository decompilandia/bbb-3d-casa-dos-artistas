# Relatório de função decompilada

## Nome provável
`CalculaCofatores3x3_Temporario` (inferência), possivelmente auxiliar de inversão/adjunta de matriz 3x3 em Blitz3D/BBB3D.

## Assinatura observada
```c
void __fastcall FUN_1000aaf2(float *param_1)
```

- `param_1`: ponteiro para 9 `float`, interpretado como matriz 3x3 em armazenamento linear (inferência: row-major).
- Retorno: `void` conforme decompilação; não há chamada explícita nem retorno visível no C decompilado.

## Comportamento passo a passo
1. Lê o contador global `DAT_100fa960`.
2. Mascara o contador com `0x3F`, obtendo índice de slot no intervalo `0..63`.
3. Incrementa `DAT_100fa960`.
4. Seleciona um slot de 9 `float` no pool global `DAT_100fc1a8`, usando `índice * 9`.
5. Calcula os 9 cofatores da matriz 3x3 de entrada.
6. Armazena os resultados no slot selecionado do pool temporário.

## Globais e estruturas (offsets)
- `DAT_100fa960` (`0x100fa960`): contador/índice global de slots; usado com máscara `0x3F`.
- `DAT_100fc1a8` (`0x100fc1a8`): base do pool de matrizes temporárias 3x3.
  - Cada slot tem 9 `float`, ou seja, 36 bytes (inferência).
  - Índice de slot: `uVar1 = DAT_100fa960 & 0x3F`.
  - Endereço lógico do slot: `&DAT_100fc1a8 + uVar1 * 9` floats.
  - Campos do slot, em floats:
    - `[0]`: `m[4]*m[8] - m[7]*m[5]`
    - `[1]`: `-(m[3]*m[8] - m[6]*m[5])`
    - `[2]`: `m[7]*m[3] - m[6]*m[4]`
    - `[3]`: `-(m[8]*m[1] - m[7]*m[2])`
    - `[4]`: `m[0]*m[8] - m[6]*m[2]`
    - `[5]`: `-(m[7]*m[0] - m[6]*m[1])`
    - `[6]`: `m[5]*m[1] - m[4]*m[2]`
    - `[7]`: `-(m[0]*m[5] - m[3]*m[2])`
    - `[8]`: `m[4]*m[0] - m[3]*m[1]`

## Chamadas importantes
- Nenhuma chamada de função aparece no código decompilado.

## Pseudocódigo limpo
```c
void calcula_cofatores_3x3(float *m)
{
    uint idx = g_matrixTempIndex & 0x3F;
    g_matrixTempIndex++;

    float *out = &g_matrixTempPool[idx * 9];

    out[0] = m[4] * m[8] - m[7] * m[5];
    out[1] = -(m[3] * m[8] - m[6] * m[5]);
    out[2] = m[7] * m[3] - m[6] * m[4];

    out[3] = -(m[8] * m[1] - m[7] * m[2]);
    out[4] = m[0] * m[8] - m[6] * m[2];
    out[5] = -(m[7] * m[0] - m[6] * m[1]);

    out[6] = m[5] * m[1] - m[4] * m[2];
    out[7] = -(m[0] * m[5] - m[3] * m[2]);
    out[8] = m[4] * m[0] - m[3] * m[1];
}
```

## Observações
- A operação corresponde ao cálculo da matriz de cofatores de uma matriz 3x3 (inferência).
- O resultado é armazenado em um pool circular de 64 matrizes temporárias (inferência a partir da máscara `0x3F`).
- Não há divisão pelo determinante; portanto, por si só, não é uma inversão completa (inferência).