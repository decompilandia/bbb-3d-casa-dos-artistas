# Relatório de função decompilada

## Nome provável
`FUN_1000cca3` — provável rotina de liberação/destruição de um objeto/entidade e limpeza de referência global associada (inferência).

## Parâmetros
- `param_1` (`int`): ponteiro para a estrutura principal do objeto a ser liberado (inferência).

## Passo a passo
1. Copia `param_1` para `local_8`.
2. Chama `FUN_1000d49d(&local_8, **(param_1 + 4), *(param_1 + 4))`, provavelmente removendo/desvinculando o objeto interno de alguma lista/estrutura (inferência).
3. Libera o objeto apontado por `*(param_1 + 4)` via `FUN_10069565`.
4. Zera o campo `param_1 + 4`.
5. Zera o campo `param_1 + 0xc`.
6. Chama `FUN_100694b4()`, provavelmente início de seção crítica/lock (inferência).
7. Lê o ponteiro global `DAT_100fa990` em `iVar1`.
8. Decrementa o contador global `_DAT_100fa994`.
9. Se o contador chegar a zero:
   - zera `DAT_100fa990`;
   - salva o antigo valor em `iVar2` para liberação posterior.
10. Chama `FUN_10069550()`, provavelmente fim de seção crítica/unlock (inferência).
11. Se `iVar2 != 0`, libera o antigo ponteiro global via `FUN_10069565(iVar2)`.

## Globais/estruturas (offsets)
- `param_1 + 0x04`: ponteiro para estrutura/objeto interno associado; liberado e zerado (inferência).
- `param_1 + 0x0c`: campo zerado após liberação; possível estado/contador/flags (inferência).
- `DAT_100fa990`: ponteiro global preservado/liberado quando o contador chega a zero (inferência).
- `_DAT_100fa994`: contador global decrementado; quando zero dispara limpeza do ponteiro global (inferência).
- `local_8`: cópia local de `param_1`, passada por referência para a rotina de desvinculação (inferência).

## Chamadas importantes
- `FUN_1000d49d(&local_8, **(param_1 + 4), *(param_1 + 4))`: provável remoção/desvinculação de nó ou entrada (inferência).
- `FUN_10069565(ptr)`: provável liberação/destruição de objeto (inferência).
- `FUN_100694b4()`: provável início de lock/seção crítica (inferência).
- `FUN_10069550()`: provável fim de lock/seção crítica (inferência).

## Pseudocódigo limpo

```c
void FUN_1000cca3(int param_1)
{
    int *inner;
    int old_global;
    int to_free = 0;

    inner = *(int **)(param_1 + 4);

    /* provável desvinculação do objeto interno */
    FUN_1000d49d(&param_1, inner[0], inner);

    /* libera objeto interno */
    FUN_10069565(inner);
    *(int **)(param_1 + 4) = NULL;
    *(int *)(param_1 + 0xc) = 0;

    /* seção crítica (inferência) */
    FUN_100694b4();

    old_global = DAT_100fa990;
    _DAT_100fa994--;

    if (_DAT_100fa994 == 0) {
        DAT_100fa990 = 0;
        to_free = old_global;
    }

    FUN_10069550();

    if (to_free != 0) {
        FUN_10069565(to_free);
    }
}
```