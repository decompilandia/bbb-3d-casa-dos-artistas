# Relatório de função decompilada

## Nome provável
`ValidateCollisionIndex` / validação de índice de colisão (inferência).

## Assinatura observada
```c
void FUN_1000af7c(char *param_1, uint param_2)
```

## Parâmetros
- `param_1`: ponteiro `char *`, provavelmente objeto/entidade/contexto de colisão (inferência).
- `param_2`: índice sem sinal (`uint`) a ser validado.

## Comportamento passo a passo
1. Verifica a flag global `DAT_100fa7ec`.
   - Se for zero (`'\0'`), retorna imediatamente.
2. Chama `FUN_10008c6f(param_1)`.
3. Se `param_2 > 0`:
   - Obtém um ponteiro/estrutura via `FUN_10047600()`.
   - Lê dois campos da estrutura:
     - `+4`: ponteiro base/início (`begin`), inferência.
     - `+8`: ponteiro fim (`end`), inferência.
   - Se o campo `+4` for `0`, considera quantidade `0`.
   - Caso contrário, calcula `quantidade = (*(int *)(iVar1 + 8) - *(int *)(iVar1 + 4)) >> 2`, ou seja, diferença em bytes dividida por 4.
   - Se `param_2 <= quantidade`, retorna com sucesso.
4. Se a validação falhar, chama `FUN_1001fe83` com a string `"Collision index out of range"`.
5. Reatribui `param_1` para a string de erro.
6. Lança exceção via `__CxxThrowException_8(&param_1, &DAT_100d5be0)`.

## Globais e estruturas (offsets)
- `DAT_100fa7ec`: byte global usado como flag de habilitação/depuração; se zero, a função não executa validação (inferência).
- Estrutura retornada por `FUN_10047600()`:
  - offset `+4`: ponteiro base de um array/lista de elementos de 4 bytes (inferência).
  - offset `+8`: ponteiro final/limite do mesmo array/lista (inferência).
- `DAT_100d5be0`: descritor/RTTI usado por `__CxxThrowException_8` (inferência).
- String `s_Collision_index_out_of_range_100deed8`: mensagem de erro de índice fora de faixa.

## Chamadas importantes
- `FUN_10008c6f(param_1)`: preparação/atualização relacionada ao objeto/contexto antes da validação (inferência).
- `FUN_10047600()`: obtém estrutura/array de colisões (inferência).
- `FUN_1001fe83(...)`: registra/exibe mensagem de erro (inferência).
- `__CxxThrowException_8(...)`: lança exceção C++.

## Pseudocódigo limpo
```c
void ValidateCollisionIndex(char *obj, uint index)
{
    if (!DAT_100fa7ec) {
        return;
    }

    FUN_10008c6f(obj);

    if ((int)index > 0) {
        void *collisionArray = FUN_10047600();

        uint count = 0;
        if (*(int *)((char *)collisionArray + 4) != 0) {
            count = (*(int *)((char *)collisionArray + 8)
                   - *(int *)((char *)collisionArray + 4)) >> 2;
        }

        if (index <= count) {
            return;
        }
    }

    FUN_1001fe83("Collision index out of range");
    char *errorMessage = "Collision index out of range";
    __CxxThrowException_8(&errorMessage, &DAT_100d5be0);
}
```