# Relatório de função

## Nome provável (inferência)
`bbSetStdHandle` / wrapper de definição de handle padrão (inferência), com base nos valores `-10`, `-11`, `-12` correspondentes a `STD_INPUT_HANDLE`, `STD_OUTPUT_HANDLE` e `STD_ERROR_HANDLE`.

## Assinatura observada
```c
undefined4 FUN_100a8a7e(uint param_1, undefined4 param_2)
```

- `param_1`: índice/identificador de handle (inferência).
- `param_2`: novo handle a ser armazenado (inferência).
- Retorno: `0` em sucesso; `0xffffffff` (`-1`) em erro.

## Passo a passo
1. Verifica se `param_1 < DAT_1016a5a0`.
2. Calcula o deslocamento do item na tabela:
   - bloco: `param_1 >> 5`;
   - offset dentro do bloco: `(param_1 & 0x1f) * 0x24`.
3. Lê o primeiro campo `int` da entrada correspondente.
4. Se esse campo for `-1`, considera a entrada disponível/livre (inferência).
5. Se `DAT_10133304 == 1` e `param_1` for `0`, `1` ou `2`, chama a função apontada por `DAT_10100220` com:
   - `param_1 == 0`: `0xfffffff6` (`-10`);
   - `param_1 == 1`: `0xfffffff5` (`-11`);
   - `param_1 == 2`: `0xfffffff4` (`-12`);
   - segundo argumento: `param_2`.
6. Grava `param_2` no primeiro campo da entrada da tabela.
7. Retorna `0`.
8. Se `param_1` estiver fora do limite ou a entrada não estiver com primeiro campo igual a `-1`, executa caminho de erro:
   - chama `FUN_1009dd1d()` e grava `9` no ponteiro retornado;
   - chama `FUN_1009dd26()` e grava `0` no ponteiro retornado;
   - retorna `0xffffffff`.

## Globais / estruturas (offsets observados)
- `DAT_1016a5a0`: limite superior aceito para `param_1` (inferência: quantidade máxima de handles/entradas).
- `DAT_1016a4a0`: tabela/array de ponteiros para blocos de entradas (inferência).
- Cada entrada tem tamanho `0x24` bytes.
- Primeiro campo da entrada, offset `+0x00`, é um `int` usado como estado/handle; valor `-1` indica entrada livre/disponível (inferência).
- `DAT_10133304`: flag condicional para atualização de handle padrão do sistema (inferência).
- `DAT_10100220`: ponteiro de função chamado para handles padrão `0`, `1`, `2` (inferência: provavelmente `SetStdHandle`).
- `FUN_1009dd1d()` e `FUN_1009dd26()`: funções auxiliares de erro/errno (inferência), cujos retornos recebem `9` e `0`.

## Chamadas importantes
- `(*DAT_10100220)(uVar3, param_2)` para handles padrão, quando `DAT_10133304 == 1`.
- `FUN_1009dd1d()` no caminho de erro.
- `FUN_1009dd26()` no caminho de erro.

## Pseudocódigo limpo
```c
undefined4 FUN_100a8a7e(uint handleIndex, undefined4 newHandle)
{
    if (handleIndex < DAT_1016a5a0) {
        int blockIndex = handleIndex >> 5;
        int entryOffset = (handleIndex & 0x1f) * 0x24;
        int *entry = (int *)(DAT_1016a4a0[blockIndex] + entryOffset);

        if (*entry == -1) {
            if (DAT_10133304 == 1) {
                if (handleIndex == 0) {
                    (*DAT_10100220)(-10, newHandle); // STD_INPUT_HANDLE
                } else if (handleIndex == 1) {
                    (*DAT_10100220)(-11, newHandle); // STD_OUTPUT_HANDLE
                } else if (handleIndex == 2) {
                    (*DAT_10100220)(-12, newHandle); // STD_ERROR_HANDLE
                }
            }

            *entry = newHandle;
            return 0;
        }
    }

    // caminho de erro
    int *err1 = FUN_1009dd1d();
    *err1 = 9;

    int *err2 = FUN_1009dd26();
    *err2 = 0;

    return 0xffffffff;
}
```