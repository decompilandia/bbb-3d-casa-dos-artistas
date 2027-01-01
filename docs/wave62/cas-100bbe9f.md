# Relatório de `FUN_100bbe9f`

## Nome provável
`ProcessarFaixasDeLinhas` / `CopiarBlocoDeScanlines` — **inferência**, pois não há símbodo original disponível.

## Assinatura
```c
void FUN_100bbe9f(void *param_1, int *param_2, char param_3)
```

## Parâmetros
- `param_1`: contexto/destino opaco passado ao callback — **inferência**.
- `param_2`: ponteiro para estrutura/array de `int` contendo metadados, limites e callbacks.
- `param_3`: seletor de callback: `0` usa `param_2[10]`; valor diferente de `0` usa `param_2[11]`.

## Estrutura aparente de `param_2` (índices em `int`)
| Índice | Uso observado | Interpretação provável |
|---|---|---|
| `0` | `*(param_2[0] + iVar5 * 4)` | Base de array de ponteiros de linhas fonte |
| `1` | Limite vertical alternativo | Limite/altura relacionado ao destino ou recorte — **inferência** |
| `2` | `iVar1` | Passo/largura em unidades por linha |
| `3` | Não referenciado | Campo existente, mas não usado nesta função |
| `4` | `iVar3` inicial | Total de linhas a processar |
| `5` | Tamanho do bloco | Quantidade de linhas por iteração/chamada |
| `6` | Offset vertical inicial | Linha inicial de processamento |
| `7` | Limite vertical | Outro limite de recorte/destino — **inferência** |
| `8`, `9` | Não referenciados | Campos existentes, mas não usados nesta função |
| `10` | `(*(code *)param_2[10])` | Callback usado quando `param_3 == 0` |
| `11` | `(*(code *)param_2[0xb])` | Callback usado quando `param_3 != 0` |

## Passo a passo
1. Lê `stride = param_2[2]`.
2. Calcula `destOffset = param_2[6] * stride`.
3. Define `totalRows = param_2[4]`.
4. Inicializa `currentRow = 0`.
5. Enquanto `currentRow < totalRows`:
   1. Calcula `remaining = totalRows - currentRow`.
   2. Define `chunk = min(remaining, param_2[5])`.
   3. Calcula `limitA = param_2[7] - (param_2[6] + currentRow)`; se `limitA <= chunk`, usa `limitA`.
   4. Calcula `limitB = param_2[1] - (param_2[6] + currentRow)`; se `limitB <= chunk`, usa `limitB`.
   5. Se `chunk < 1`, retorna imediatamente.
   6. Calcula `chunkSize = chunk * stride`.
   7. Obtém `srcRow = param_2[0][currentRow]`.
   8. Chama o callback selecionado por `param_3` com:
      - `param_1`
      - `param_2 + 10`
      - `srcRow`
      - `destOffset`
      - `chunkSize`
   9. Avança `currentRow += param_2[5]`.
   10. Avança `destOffset += chunkSize`.
6. Retorna.

## Chamadas importantes
- Callback indireto em `param_2[10]` ou `param_2[11]`.
- Assinatura inferida do callback:
  ```c
  void callback(void *ctx, void *tail, void *srcRow, int destOffset, int size)
  ```
- Não há outras chamadas de função no corpo.

## Pseudocódigo limpo
```c
void FUN_100bbe9f(void *param_1, int *param_2, char param_3)
{
    int stride = param_2[2];
    int destOffset = param_2[6] * stride;
    int totalRows = param_2[4];
    int currentRow = 0;

    while (currentRow < totalRows) {
        int remaining = totalRows - currentRow;
        int chunk = remaining;

        if (param_2[5] < chunk) {
            chunk = param_2[5];
        }

        int limitA = param_2[7] - (param_2[6] + currentRow);
        if (limitA <= chunk) {
            chunk = limitA;
        }

        int limitB = param_2[1] - (param_2[6] + currentRow);
        if (limitB <= chunk) {
            chunk = limitB;
        }

        if (chunk < 1) {
            return;
        }

        int chunkSize = chunk * stride;
        void *srcRow = (void *)param_2[0][currentRow];

        if (param_3 == 0) {
            ((void (*)(void *, void *, void *, int, int))param_2[10])(
                param_1, param_2 + 10, srcRow, destOffset, chunkSize);
        } else {
            ((void (*)(void *, void *, void *, int, int))param_2[11])(
                param_1, param_2 + 10, srcRow, destOffset, chunkSize);
        }

        currentRow += param_2[5];
        destOffset += chunkSize;
    }
}
```