# Relatório de função `FUN_1000dcfc`

## Nome provável
`InicializarEstruturaComListaCircular` (inferência) — rotina de inicialização de um objeto/estrutura que cria/associa um nó de lista circular e um estado global compartilhado.

## Parâmetros
- `param_1` (`int`/ponteiro): ponteiro para a estrutura/objeto a ser inicializado (inferência de `this`/instância).

## Passo a passo
1. Aloca 36 bytes (`0x24`) em `local_8`.
2. Define `local_8[1] = 0` e `local_8[8] = 1`.
3. Chama `FUN_100694b4()` (provável entrada em seção crítica/lock — inferência).
4. Se `DAT_100fa970 == NULL`, inicializa o global compartilhado:
   - `DAT_100fa970 = local_8`;
   - `*DAT_100fa970 = 0`;
   - `local_8 = NULL`;
   - `DAT_100fa970[2] = 0`.
5. Incrementa `_DAT_100fa974`.
6. Chama `FUN_10069550()` (provável saída da seção crítica/unlock — inferência).
7. Se `local_8 != NULL`, chama `FUN_10069565(local_8)` (provável liberação/destruição do temporário — inferência).
8. Aloca 36 bytes em `pvVar2`.
9. Define `pvVar2[1] = DAT_100fa970` (offset `+0x04`).
10. Define `pvVar2[8] = 0` (offset `+0x20`).
11. Define `param_1 + 0x04 = pvVar2`.
12. Define `param_1 + 0x0c = 0`.
13. Define `pvVar2[0] = pvVar2` (offset `+0x00`).
14. Define `pvVar2[2] = pvVar2` (offset `+0x08`, via `param_1 + 0x04`).
15. Retorna.

## Globais / estruturas (offsets observados)
- `DAT_100fa970`: ponteiro global compartilhado, inicializado uma única vez (inferência).
- `_DAT_100fa974`: contador global incrementado a cada chamada (inferência).
- `FUN_100694b4`: provável lock (inferência).
- `FUN_10069550`: provável unlock (inferência).
- `FUN_10069565`: provável liberação/destrutor (inferência).
- `operator_new(0x24)`: alocação de 36 bytes / 9 DWORDs.

Estrutura temporária/global inicial (`local_8` / `DAT_100fa970`), 36 bytes:
- `+0x00`: `*local_8` / `DAT_100fa970[0]`
- `+0x04`: `local_8[1]`
- `+0x08`: `DAT_100fa970[2]`
- `+0x20`: `local_8[8]`

Nó associado a `param_1` (`pvVar2`), 36 bytes:
- `+0x00`: `pvVar2[0]` (auto-referência)
- `+0x04`: `pvVar2[1]` (ponteiro para `DAT_100fa970`)
- `+0x08`: `pvVar2[2]` (auto-referência)
- `+0x20`: `pvVar2[8]`

Estrutura apontada por `param_1`:
- `+0x04`: ponteiro para `pvVar2`
- `+0x0c`: campo inicializado com `0`

## Chamadas importantes
- `operator_new(0x24)`
- `FUN_100694b4()`
- `FUN_10069550()`
- `FUN_10069565(local_8)`

## Pseudocódigo limpo
```c
void FUN_1000dcfc(void *obj) // param_1
{
    unsigned int *tmp = (unsigned int *)operator_new(0x24);

    tmp[1] = 0;
    tmp[8] = 1;

    FUN_100694b4(); // provável lock (inferência)

    if (DAT_100fa970 == NULL) {
        DAT_100fa970 = tmp;
        DAT_100fa970[0] = 0;
        tmp = NULL;
        DAT_100fa970[2] = 0;
    }

    _DAT_100fa974++;

    FUN_10069550(); // provável unlock (inferência)

    if (tmp != NULL) {
        FUN_10069565(tmp); // provável free/destrutor (inferência)
    }

    void *node = operator_new(0x24);

    ((unsigned int **)node)[1] = (unsigned int *)DAT_100fa970; // offset +0x04
    ((unsigned int *)node)[8] = 0;                              // offset +0x20

    *(void **)((char *)obj + 0x04) = node; // param_1 + 0x04
    *(unsigned int *)((char *)obj + 0x0c) = 0; // param_1 + 0x0c

    *(void **)node = node; // offset +0x00
    *(void **)((char *)node + 0x08) = node; // offset +0x08
}
```