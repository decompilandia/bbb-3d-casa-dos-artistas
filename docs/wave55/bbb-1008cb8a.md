# Relatório de tradução — `FUN_1008cb8a`

## Nome provável
`FreeEntity` (inferência), rotina de liberação/remoção de uma entidade do motor 3D.

## Assinatura provável
```c
int FreeEntity(Entity *entity); // param_1
```
- Retorno: `1` em sucesso, `0` em falha.
- `param_1`: ponteiro para estrutura de entidade (`int *`).

## Passo a passo
1. Chama `FUN_1008f084()` e compara o resultado com `*(global + 0x1c)`.
   - Se forem iguais, zera `DAT_100feaf4` (código de status/erro global, inferência).
2. Valida `param_1`:
   - Se for `NULL` ou se o byte em `param_1 + 0x1c2` for `'\0'`, define `DAT_100feaf4 = 0xe` e retorna `0`.
3. Verifica se o subsistema 3D está inicializado:
   - Se `*(global + 0xa9c) == 0`, define `DAT_100feaf4 = 2` e retorna `0`.
4. Se válido, libera recursos associados:
   - Chama `FUN_10089cfd(param_1[0x1a])` (inferência: liberação de recurso/mesh/surface associado).
   - Chama `FUN_1008a3fe(param_1[0x1a], 0)`.
5. Salva o byte em `param_1 + 0x1c0` em `iVar1`.
6. Limpa campos da entidade:
   - `param_1[0x1a] = -1`
   - `param_1[0x1b] = -1`
   - byte em `param_1 + 0x1c0 = 0`
   - `param_1[0x25] = 0`
   - `param_1[0x23] = 0`
   - `param_1[0x24] = 0`
   - byte em `param_1 + 0x1c4 = 1`
7. Aguarda/flush enquanto `global[0x1535] != '\0'`:
   - Chama `FUN_1009490a(1)` repetidamente.
8. Remove a entidade da lista duplamente encadeada:
   - `*(int *)param_1[1] = *param_1`
   - `*(int *)(*param_1 + 4) = param_1[1]`
   - `param_1[1] = (int)param_1`
   - `*param_1 = (int)param_1`
9. Se o byte salvo em `iVar1` era diferente de zero e existe callback em `param_1[0x10]`:
   - Chama `callback(param_1, 0, 0, param_1[0x1c])`.
10. Finaliza campos:
    - `param_1[0x29] = -1`
    - `param_1[0x2a] = 0`
    - `param_1[0x2b] = 0`
11. Retorna `1`.

## Globais e estruturas

### Global principal
- `PTR_DAT_100e885c`: ponteiro para estrutura global do motor (inferência).
  - `+0x1c`: valor comparado com retorno de `FUN_1008f084()` (inferência: contexto/módulo atual).
  - `+0xa9c`: flag de inicialização do subsistema 3D (inferência).
  - `+0x1535`: byte de estado de espera/flush (inferência).

### Status global
- `DAT_100feaf4`: código de erro/status global (inferência).
  - `0`: sucesso/limpeza.
  - `2`: subsistema 3D não inicializado (inferência).
  - `0xe` (14): entidade inválida/inexistente (inferência).

### Estrutura de `param_1` (offsets em bytes)
- `+0x00` (`param_1[0]`): ponteiro anterior na lista duplamente encadeada (inferência).
- `+0x04` (`param_1[1]`): ponteiro próximo na lista duplamente encadeada (inferência).
- `+0x40` (`param_1[0x10]`): callback/função associada (inferência).
- `+0x68` (`param_1[0x1a]`): recurso associado, ex.: mesh/surface (inferência).
- `+0x6c` (`param_1[0x1b]`): recurso associado secundário, ex.: brush (inferência).
- `+0x70` (`param_1[0x1c]`): dado passado ao callback (inferência).
- `+0x8c` (`param_1[0x23]`): campo numérico resetado (inferência).
- `+0x90` (`param_1[0x24]`): campo numérico resetado (inferência).
- `+0x94` (`param_1[0x25]`): campo numérico resetado (inferência).
- `+0xa4` (`param_1[0x29]`): campo finalizado com `-1` (inferência).
- `+0xa8` (`param_1[0x2a]`): campo finalizado com `0` (inferência).
- `+0xac` (`param_1[0x2b]`): campo finalizado com `0` (inferência).
- `+0x1c0` (`param_1 + 0x70`, byte): flag salvo antes da liberação (inferência).
- `+0x1c2` (byte): flag de validade/existência da entidade (inferência).
- `+0x1c4` (`param_1 + 0x71`, byte): marcador pós-liberação (inferência).

## Chamadas importantes
- `FUN_1008f084()`: obtém valor comparado com `global + 0x1c`.
- `FUN_10089cfd(param_1[0x1a])`: libera recurso associado (inferência).
- `FUN_1008a3fe(param_1[0x1a], 0)`: operação auxiliar sobre o mesmo recurso (inferência).
- `FUN_1009490a(1)`: aguarda/flush enquanto `global[0x1535]` estiver ativo (inferência).
- Callback indireto em `param_1[0x10]`: chamado como `callback(param_1, 0, 0, param_1[0x1c])` quando aplicável.

## Pseudocódigo limpo
```c
int FreeEntity(Entity *e)
{
    int saved_flag;
    int current = FUN_1008f084();

    if (*(int *)(g_engine + 0x1c) == current) {
        g_last_error = 0;
    }

    if (e == NULL || e->exists == 0) { // +0x1c2
        g_last_error = 0xe;
        return 0;
    }

    if (*(int *)(g_engine + 0xa9c) == 0) {
        g_last_error = 2;
        return 0;
    }

    FreeAssociatedResource(e->resource); // FUN_10089cfd(e[0x1a])
    AuxResourceOp(e->resource, 0);       // FUN_1008a3fe(e[0x1a], 0)

    saved_flag = e->flag_1c0;            // byte em +0x1c0

    e->resource = -1;                   // [0x1a]
    e->resource2 = -1;                  // [0x1b]
    e->flag_1c0 = 0;                    // byte em +0x1c0
    e->field_0x94 = 0;                  // [0x25]
    e->field_0x8c = 0;                  // [0x23]
    e->field_0x90 = 0;                  // [0x24]
    e->flag_1c4 = 1;                    // byte em +0x1c4

    while (g_engine[0x1535] != 0) {
        FUN_1009490a(1);
    }

    // Remove da lista duplamente encadeada
    *(Entity **)e->next = e->prev;      // *(int *)e[1] = e[0]
    *(Entity **)(e->prev + 4) = e->next;// *(int *)(e[0] + 4) = e[1]
    e->next = (Entity *)e;              // e[1] = e
    e->prev = (Entity *)e;              // e[0] = e

    if (saved_flag != 0 && e->callback != NULL) { // [0x10]
        e->callback(e, 0, 0, e->callback_data); // [0x1c]
    }

    e->field_0xa4 = -1;                // [0x29]
    e->field_0xa8 = 0;                 // [0x2a]
    e->field_0xac = 0;                 // [0x2b]

    return 1;
}
```