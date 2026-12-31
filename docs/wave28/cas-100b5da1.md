# Relatório de tradução — `FUN_100b5da1`

## Nome provável (inferência)
`FreeEntityResources` / rotina interna de liberação de recursos de entidade/objeto 3D.  
A função recebe uma máscara de bits e libera seletivamente buffers, filhos, texturas/materiais e estruturas associadas a uma entidade.

## Assinatura observada
```c
void FUN_100b5da1(int param_1, int param_2, uint param_3, int param_4)
```

## Parâmetros
| Parâmetro | Tipo | Papel provável |
|---|---|---|
| `param_1` | `int` | Contexto/dispositivo/gerenciador usado pelas rotinas de liberação (inferência). |
| `param_2` | `int` | Ponteiro para a estrutura da entidade/objeto (inferência). |
| `param_3` | `uint` | Máscara de bits indicando quais recursos devem ser liberados. |
| `param_4` | `int` | Índice de elemento a liberar; `-1` significa “todos/os filhos” (inferência). |

## Comportamento passo a passo
1. Retorna imediatamente se `param_1 == 0` ou `param_2 == 0`.
2. Se a máscara da entidade (`entidade+0xb8`) tiver o bit `0x4000` e `param_3` também tiver esse bit:
   - Se `param_4 == -1`: libera recursivamente cada filho da lista em `entidade+0x38`, depois libera a própria lista e zera contador/ponteiro.
   - Se `param_4 != -1`: libera apenas o filho no índice `param_4` da lista e zera aquele slot.
3. Se houver bit `0x2000` em comum:
   - Libera o ponteiro em `entidade+0x4c`.
   - Limpa o bit `0x10` em `entidade+0x08`.
   - Zera `entidade+0x4c`.
4. Para bits comuns entre `entidade+0xb8` e `param_3`:
   - `0x100`: limpa bit `0x40` do byte em `entidade+0x09`.
   - `0x80`: libera `entidade+0xa0` e `entidade+0xac`; se `entidade+0xb0` existir, libera cada ponteiro do array e depois o array; limpa bit `0x04` do byte em `entidade+0x09`.
5. Se houver bit `0x10` em comum:
   - Libera `entidade+0xc4` e `entidade+0xc8` (offset decimal 200).
   - Limpa bit `0x10` do byte em `entidade+0x09`.
   - Zera ambos os ponteiros.
6. Se houver bit `0x20` em comum:
   - Se `param_4 == -1`: libera recursivamente cada item da lista em `entidade+0xd4`, depois libera a lista e zera contador/ponteiro; limpa bit `0x20` do byte em `entidade+0x09`.
   - Se `param_4 != -1`: libera os dois ponteiros do slot `param_4 * 0x10` da lista e zera esses slots.
7. Se houver bit `0x200` em comum:
   - Se `param_4 == -1`: libera recursivamente cada item da lista em `entidade+0xbc`, depois libera a lista e zera contador/ponteiro.
   - Se `param_4 != -1`: libera o ponteiro no slot `param_4 * 0x14 + 8` da lista e zera esse slot.
8. Se houver bit `0x8` em comum:
   - Libera `entidade+0x7c`.
   - Limpa bit `0x40` em `entidade+0x08`.
   - Zera `entidade+0x7c`.
9. Se houver bit `0x1000` em comum:
   - Chama `FUN_100b5cd6(param_1, entidade+0x10)`.
   - Limpa bit `0x8` em `entidade+0x08`.
   - Zera `entidade+0x10` e o `short` em `entidade+0x14`.
10. Se houver bit `0x40` em comum:
    - Se `entidade+0xf8` existir, libera cada ponteiro do array usando o contador em `entidade+0x04`, depois libera o array e zera o ponteiro.
    - Limpa bit `0x80` do byte em `entidade+0x09`.
11. Se `param_4 != -1`, remove da máscara local os bits `0x4000`, `0x0200` e `0x0020` (`param_3 &= 0xffffbddf`), evitando alterar flags globais de listas ao liberar item individual (inferência).
12. Atualiza `entidade+0xb8 &= ~param_3`.

## Estrutura/offsets observados (relativos a `param_2`)
| Offset | Tipo | Uso observado |
|---|---|---|
| `+0x04` | `int` | Contador usado na liberação do array em `+0xf8` (inferência). |
| `+0x08` | `uint` | Flags de estado; bits limpos em vários blocos. |
| `+0x09` | `byte` | Flags de estado; bits limpos em vários blocos. |
| `+0x10` | ponteiro | Recurso liberado por `FUN_100b5cd6`. |
| `+0x14` | `short` | Zerado após liberação de `+0x10`. |
| `+0x30` | `int` | Contador da lista de filhos em `+0x38`. |
| `+0x38` | ponteiro | Array de estruturas de tamanho `0x10`; campo `+4` é ponteiro de filho. |
| `+0x4c` | ponteiro | Recurso liberado no bloco `0x2000`. |
| `+0x7c` | ponteiro | Recurso liberado no bloco `0x8`. |
| `+0xa0` | ponteiro | Recurso liberado no bloco `0x80`. |
| `+0xac` | ponteiro | Recurso liberado no bloco `0x80`. |
| `+0xb0` | ponteiro | Array de ponteiros liberado no bloco `0x80`. |
| `+0xb5` | `byte` | Contador do array em `+0xb0`. |
| `+0xb8` | `uint` | Máscara de recursos presentes/disponíveis da entidade. |
| `+0xbc` | ponteiro | Array de estruturas de tamanho `0x14`; campo `+8` é ponteiro liberado no bloco `0x200`. |
| `+0xc0` | `int` | Contador da lista em `+0xbc`. |
| `+0xc4` | ponteiro | Recurso liberado no bloco `0x10`. |
| `+0xc8` / `200` | ponteiro | Recurso liberado no bloco `0x10`. |
| `+0xd4` | ponteiro | Array de estruturas de tamanho `0x10`; campos `+0` e `+8` são ponteiros liberados no bloco `0x20`. |
| `+0xd8` | `int` | Contador da lista em `+0xd4`. |
| `+0xf8` | ponteiro | Array de ponteiros liberado no bloco `0x40`. |

## Chamadas importantes
- `FUN_100b1ade(param_1, ptr)`: provável liberador de memória/objeto (inferência).
- `FUN_100b5cd6(param_1, ptr)`: provável liberação de buffer associado a `+0x10` (inferência).
- `FUN_100b5da1(...)`: chamada recursiva para liberar filhos/itens de listas.

## Pseudocódigo limpo
```c
void FreeEntityResources(void *ctx, Entity *e, uint mask, int index)
{
    if (!ctx || !e) return;

    /* 0x4000: filhos */
    if ((e->flags0xb8 & mask & 0x4000) != 0) {
        if (index == -1) {
            if (e->childCount0x30 > 0) {
                for (int i = 0; i < e->childCount0x30; i++)
                    FreeEntityResources(ctx, e, 0x4000, i);
            }
            FreeMem(ctx, e->children0x38);
            e->children0x38 = NULL;
            e->childCount0x30 = 0;
        } else if (e->children0x38 != NULL) {
            void *child = *(void **)(e->children0x38 + index * 0x10 + 4);
            if (child) {
                FreeMem(ctx, child);
                *(void **)(e->children0x38 + index * 0x10 + 4) = NULL;
            }
        }
    }

    /* 0x2000 */
    if ((e->flags0xb8 & mask & 0x2000) != 0) {
        FreeMem(ctx, e->ptr0x4c);
        e->state0x08 &= ~0x10;
        e->ptr0x4c = NULL;
    }

    uint common = e->flags0xb8 & mask;

    /* 0x100 */
    if (common & 0x100)
        e->state0x09 &= ~0x40;

    /* 0x80 */
    if (common & 0x80) {
        FreeMem(ctx, e->ptr0xa0);
        FreeMem(ctx, e->ptr0xac);
        e->ptr0xa0 = NULL;
        e->ptr0xac = NULL;

        if (e->ptr0xb0 != NULL) {
            for (int i = 0; i < (int)(unsigned char)e->count0xb5; i++) {
                FreeMem(ctx, ((void **)e->ptr0xb0)[i]);
                ((void **)e->ptr0xb0)[i] = NULL;
            }
            FreeMem(ctx, e->ptr0xb0);
            e->ptr0xb0 = NULL;
        }
        e->state0x09 &= ~0x04;
    }

    /* 0x10 */
    if ((e->flags0xb8 & mask & 0x10) != 0) {
        FreeMem(ctx, e->ptr0xc4);
        FreeMem(ctx, e->ptr0xc8);
        e->state0x09 &= ~0x10;
        e->ptr0xc4 = NULL;
        e->ptr0xc8 = NULL;
    }

    /* 0x20 */
    if ((e->flags0xb8 & mask & 0x20) != 0) {
        if (index == -1) {
            if (e->listCount0xd8 != 0) {
                for (int i = 0; i < e->listCount0xd8; i++)
                    FreeEntityResources(ctx, e, 0x20, i);
                FreeMem(ctx, e->list0xd4);
                e->list0xd4 = NULL;
                e->listCount0xd8 = 0;
            }
            e->state0x09 &= ~0x20;
        } else if (e->list0xd4 != NULL) {
            int off = index * 0x10;
            FreeMem(ctx, *(void **)(e->list0xd4 + off));
            FreeMem(ctx, *(void **)(e->list0xd4 + off + 8));
            *(void **)(e->list0xd4 + off) = NULL;
            *(void **)(e->list0xd4 + off + 8) = NULL;
        }
    }

    /* 0x200 */
    if ((e->flags0xb8 & mask & 0x200) != 0) {
        if (index == -1) {
            if (e->listCount0xc0 != 0) {
                for (int i = 0; i < e->listCount0xc0; i++)
                    FreeEntityResources(ctx, e, 0x200, i);
                FreeMem(ctx, e->list0xbc);
                e->list0xbc = NULL;
                e->listCount0xc0 = 0;
            }
        } else if (e->list0xbc != NULL) {
            FreeMem(ctx, *(void **)(e->list0xbc + index * 0x14 + 8));
            *(void **)(e->list0xbc + index * 0x14 + 8) = NULL;
        }
    }

    /* 0x8 */
    if ((e->flags0xb8 & mask & 0x8) != 0) {
        FreeMem(ctx, e->ptr0x7c);
        e->state0x08 &= ~0x40;
        e->ptr0x7c = NULL;
    }

    /* 0x1000 */
    if ((e->flags0xb8 & mask & 0x1000) != 0) {
        ReleaseBuffer(ctx, e->ptr0x10); /* FUN_100b5cd6 */
        e->state0x08 &= ~0x8;
        e->ptr0x10 = NULL;
        e->value0x14 = 0;
    }

    /* 0x40 */
    if ((e->flags0xb8 & mask & 0x40) != 0) {
        if (e->ptr0xf8 != NULL) {
            for (int i = 0; i < e->count0x04; i++) {
                FreeMem(ctx, ((void **)e->ptr0xf8)[i]);
                ((void **)e->ptr0xf8)[i] = NULL;
            }
            FreeMem(ctx, e->ptr0xf8);
            e->ptr0xf8 = NULL;
        }
        e->state0x09 &= ~0x80;
    }

    if (index != -1)
        mask &= 0xffffbddf;

    e->flags0xb8 &= ~mask;
}
```