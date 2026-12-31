# Relatório de função (inferência)

## Nome provável
`AllocPool` / alocador por pool de memória (inferência: comportamento de bump allocator com chunks e listas livres).

## Assinatura provável
```c
void *AllocPool(void *heapCtx, int poolIndex, size_t size);
```
Observação: o decompilador tipou `param_3` como `undefined4 *`, mas ele é usado como tamanho inteiro; tratar como `size_t` é inferência.

## Parâmetros
- `param_1` (`int *`): contexto/heap; `param_1[0]` parece vtable/callback de erro; `param_1[1]` aponta para estado do heap.
- `param_2` (`int`): índice do pool; apenas `0` ou `1` são válidos.
- `param_3` (`size_t`, decompilado como ponteiro): tamanho solicitado em bytes.

## Passo a passo
1. Obtém o estado do heap em `iVar4 = param_1[1]`.
2. Se o tamanho for maior que `0x3B9AC9F0`, chama `FUN_100c2b5c(param_1, 1)` (inferência: erro por tamanho excessivo).
3. Alinha o tamanho para múltiplo de 8.
4. Valida `param_2`; se for `< 0` ou `> 1`, preenche erro `0xE` em `*param_1 + 0x14`, guarda `param_2` em `*param_1 + 0x18` e chama o callback de erro.
5. Localiza a lista livre do pool em `iVar4 + 0x34 + param_2 * 4`.
6. Percorre a lista procurando um chunk cujo campo de espaço livre (`bloco[2]`) seja `>=` tamanho alinhado.
7. Se encontrar, usa esse chunk.
8. Se não encontrar, calcula um tamanho extra:
   - se não houve nó anterior, usa `DAT_100d44a0 + param_2*4`;
   - caso contrário, usa `DAT_100d44a8 + param_2*4`.
9. Limita o extra para não ultrapassar `1.000.000.000 - (tamanho + 16)`.
10. Tenta alocar memória bruta com `FUN_100c4f72(param_1, extra + tamanho + 16)`; se falhar, divide `extra` por 2 até `< 0x32`, então chama `FUN_100c2b5c(param_1, 2)` (inferência: falha de alocação).
11. Atualiza o total alocado em `iVar4 + 0x4C`.
12. Inicializa o novo chunk: `next = 0`, `used = 0`, `free = extra + tamanho`.
13. Insere o chunk na lista livre, no início ou após o nó anterior.
14. Reserva `tamanho` bytes no chunk: salva offset atual, reduz `free`, aumenta `used`.
15. Retorna ponteiro para os dados do usuário: `chunk + 16 + offset_anterior`.

## Globais / estruturas (offsets)
- `param_1[0]`: ponteiro para vtable/callbacks (inferência).
- `param_1[1]`: ponteiro para estado do heap.
- Estado do heap:
  - `+0x34 + pool*4`: cabeça da lista livre do pool.
  - `+0x4C`: contador/total de bytes alocados (inferência).
- Chunk (bloco), 16 bytes de cabeçalho:
  - `+0x00`: próximo chunk (`next`).
  - `+0x04`: offset atual de uso (`used`).
  - `+0x08`: espaço livre restante (`free`).
  - `+0x10`: início dos dados do usuário.
- Globais:
  - `DAT_100d44a0 + pool*4`: tamanho extra inicial (inferência).
  - `DAT_100d44a8 + pool*4`: tamanho extra de crescimento (inferência).

## Chamadas importantes
- `FUN_100c2b5c(param_1, 1)`: erro por tamanho muito grande (inferência).
- `FUN_100c2b5c(param_1, 2)`: erro/falha de alocação (inferência).
- `FUN_100c4f72(param_1, tamanho)`: alocador bruto de memória (inferência).
- Callback em `*param_1`: tratador de erro, chamado com código `0xE` para pool inválido.

## Pseudocódigo limpo
```c
typedef struct Chunk {
    struct Chunk *next;
    uint32_t used;
    uint32_t free;
    /* dados do usuário em +0x10 */
} Chunk;

typedef struct HeapState {
    /* ... */
    Chunk *freeLists[2];   /* em +0x34 */
    /* ... */
    uint32_t totalAllocated; /* em +0x4C */
} HeapState;

void *AllocPool(void *heapCtx, int pool, size_t size)
{
    HeapState *st = ((HeapState **)heapCtx)[1];

    if (size > 0x3B9AC9F0) {
        Error(heapCtx, 1);
    }

    size = (size + 7) & ~7U;

    if (pool < 0 || pool > 1) {
        ((void (**)(void *))heapCtx)[0][0x14 / sizeof(void*)] = ...; /* erro 0xE */
        /* *(heapCtx->vtable + 0x14) = 0xE; */
        /* *(heapCtx->vtable + 0x18) = pool; */
        /* heapCtx->vtable->call(heapCtx); */
    }

    Chunk **head = (Chunk **)((char *)st + 0x34 + pool * 4);
    Chunk *prev = NULL;
    Chunk *cur = *head;

    while (cur != NULL && cur->free < size) {
        prev = cur;
        cur = cur->next;
    }

    if (cur == NULL) {
        uint32_t extra = (prev == NULL)
            ? *(uint32_t *)((char *)&DAT_100d44a0 + pool * 4)
            : *(uint32_t *)((char *)&DAT_100d44a8 + pool * 4);

        if (1000000000U - (size + 16) < extra) {
            extra = 1000000000U - (size + 16);
        }

        do {
            cur = RawAlloc(heapCtx, extra + size + 16);
            if (cur == NULL) {
                extra >>= 1;
                if (extra < 0x32) {
                    Error(heapCtx, 2);
                }
            }
        } while (cur == NULL);

        st->totalAllocated += extra + size + 16;

        cur->next = NULL;
        cur->used = 0;
        cur->free = extra + size;

        if (prev == NULL) {
            prev = (Chunk *)head;
        }
        *(Chunk **)prev = cur;
    }

    uint32_t offset = cur->used;
    cur->free -= size;
    cur->used += size;

    return (char *)cur + 16 + offset;
}
```