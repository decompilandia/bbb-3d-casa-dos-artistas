# Relatório de tradução da função decompilada

## Nome provável
`InitLookupTables` / `PrecomputeMathTables` (inferência: preenche tabelas globais de tamanho potência de dois).

## Assinatura inferida
```c
void thunk_FUN_100e8b8e(void);
```
Sem parâmetros e sem retorno útil aparente (`void`).

## Parâmetros
Nenhum.

## Variáveis locais observadas
- `pfVar3` (`n`): tamanho atual da tabela, inicia em `0x20` (32) e dobra a cada iteração até `< 0x1001` (4097), portanto cobre 32, 64, 128, 256, 512, 1024, 2048 e 4096.
- `pfVar1` (`table`): ponteiro para a tabela global correspondente ao tamanho atual.
- `pfVar2` (`cursor`): ponteiro de escrita sequencial na tabela.
- `iStack_8` (`i`): índice de 0 a `n-1`.
- `fVar4`: valor temporário de ponto flutuante de 80 bits (`float10`).

## Passo a passo
1. Inicia com `n = 32`.
2. Para cada `n`, seleciona uma tabela global conforme o valor de `n`.
3. Se o ponteiro da tabela for válido e `n > 0`, percorre `i = 0..n-1`.
4. Calcula:
   - `x = ((float)i + _DAT_101004b0) / (float)n * _DAT_10103b48`
   - `y = FUN_100f9144(x)`
   - `table[i] = (float) FUN_100f9144(y * y * _DAT_10103b48)`
5. Dobra `n` (`n *= 2`).
6. Repete enquanto `n < 4097`.

## Globais / tabelas e offsets
Tabelas de `float`, uma por tamanho:

| Tamanho `n` | Endereço global | Quantidade de floats | Bytes aproximados |
|---:|---:|---:|---:|
| 32 (`0x20`) | `0x10147ba4` | 32 | 128 |
| 64 (`0x40`) | `0x10143ca4` | 64 | 256 |
| 128 (`0x80`) | `0x10143da4` | 128 | 512 |
| 256 (`0x100`) | `0x10143fa4` | 256 | 1024 |
| 512 (`0x200`) | `0x101443a4` | 512 | 2048 |
| 1024 (`0x400`) | `0x10144ba4` | 1024 | 4096 |
| 2048 (`0x800`) | `0x10145ba4` | 2048 | 8192 |
| 4096 (`0x1000`) | `0x1013fca4` | 4096 | 16384 |

Constantes globais usadas:
- `_DAT_101004b0`: constante adicionada ao índice `i` antes da divisão; inferência: provavelmente `0.5f`.
- `_DAT_10103b48`: constante multiplicadora; inferência: provavelmente `π` ou outro fator angular, valor não confirmado pelo decompilado.

## Chamadas importantes
- `FUN_100f9144(double) -> float10`: função matemática chamada duas vezes por elemento. Natureza exata não confirmada pelo decompilado; inferência: provavelmente seno/cosseno ou outra função trigonométrica da CRT/runtime Blitz3D.
- A própria função é nomeada com prefixo `thunk_`, indicando possível camada de indireção/wrapper (inferência).

## Pseudocódigo limpo
```c
void InitLookupTables(void)
{
    float *table = NULL;

    for (int n = 0x20; n < 0x1001; n <<= 1)
    {
        switch (n)
        {
            case 0x20:   table = (float *)0x10147ba4; break;
            case 0x40:   table = (float *)0x10143ca4; break;
            case 0x80:   table = (float *)0x10143da4; break;
            case 0x100:  table = (float *)0x10143fa4; break;
            case 0x200:  table = (float *)0x101443a4; break;
            case 0x400:  table = (float *)0x10144ba4; break;
            case 0x800:  table = (float *)0x10145ba4; break;
            case 0x1000: table = (float *)0x1013fca4; break;
        }

        if (table != NULL && n > 0)
        {
            for (int i = 0; i < n; i++)
            {
                float x = ((float)i + GLOBAL_101004B0) / (float)n * GLOBAL_10103B48;
                float y = (float)MathFunc(x);
                table[i] = (float)MathFunc(y * y * GLOBAL_10103B48);
            }
        }
    }
}
```

## Inferências e incertezas
- O nome da função não está disponível no decompilado; o nome proposto é inferência baseada no comportamento.
- Os valores exatos de `_DAT_101004b0` e `_DAT_10103b48` não foram confirmados; foram sugeridos como possivelmente `0.5` e `π`.
- A função `FUN_100f9144` não foi identificada; sua natureza matemática é inferência.
- As tabelas provavelmente são usadas posteriormente como lookup tables, mas o uso exato não aparece neste trecho.