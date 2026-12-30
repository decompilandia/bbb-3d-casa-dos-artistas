# Relatório de tradução — `FUN_100a0ac7`

## Nome provável (inferência)
`bbCreateHeap` / `bbHeapCreate` — cria/inicializa um heap de 4 MiB com listas livres por classes de tamanho e o insere na lista global de heaps.  
A função não recebe parâmetros e retorna um ponteiro para o descritor do heap criado, ou `NULL` em caso de falha.

## Parâmetros
- **Nenhum parâmetro explícito** (`void`).

## Retorno
- `undefined **` / ponteiro para descritor de heap:
  - descritor estático global, se `DAT_10114960 == -1`;
  - descritor alocado dinamicamente, caso contrário;
  - `NULL` se a reserva/commit da memória virtual falhar.

## Passo a passo
1. Decide a origem do descritor do heap:
   - se `DAT_10114960 == -1`, usa o descritor estático global `PTR_LOOP_10114950`;
   - caso contrário, aloca `0x2020` bytes (`8224`) no heap de processo via `DAT_10100150` (`HeapAlloc`, inferido);
   - se a alocação falhar, retorna `NULL`.
2. Reserva `0x400000` bytes (`4 MiB`) de memória virtual com `DAT_101001dc` (`VirtualAlloc`, inferido), endereço base escolhido pelo sistema, proteção leitura/escrita.
3. Se a reserva falhar, libera o descritor dinâmico (se aplicável) e retorna `NULL`.
4. Commita os primeiros `0x10000` bytes (`64 KiB`) da região reservada, também via `DAT_101001dc`.
5. Se o commit falhar:
   - libera a região reservada com `DAT_101001d0` (`VirtualFree`, inferido);
   - libera o descritor dinâmico, se aplicável;
   - retorna `NULL`.
6. Insere o heap na lista circular duplamente ligada global:
   - modo estático: inicializa o nó sentinela `PTR_LOOP_10114950` com auto-referência em `next` e `prev`, se ainda não inicializado;
   - modo dinâmico: insere o novo nó antes do sentinela.
7. Preenche os campos do descritor:
   - `+0x08`: ponteiro para a tabela de bins em `+0x18`;
   - `+0x0C`: ponteiro para `bins[16]`, em `+0x98`;
   - `+0x10`: endereço base da memória reservada;
   - `+0x14`: fim da região reservada (`base + 0x400000`);
   - `+0x18..+0x2017`: tabela de `0x400` (`1024`) bins, cada bin com 2 ponteiros.
8. Inicializa cada bin:
   - para `i < 16`, primeiro campo = `0xF0`;
   - para `i >= 16`, primeiro campo = `-1`;
   - segundo campo = `0xF1`.
9. Zera os primeiros `64 KiB` com `_memset`.
10. Divide os primeiros `64 KiB` em `16` blocos de `4 KiB`:
    - em cada bloco, define byte no offset `+0xF8` como `0xFF`;
    - define os 4 bytes iniciais como ponteiro para `bloco + 8`;
    - define o segundo campo como `0xF0`.
11. Retorna o descritor do heap.

## Globais e estruturas (offsets inferidos)

### Globais
| Símbodo Ghidra | Nome provável | Papel inferido |
|---|---|---|
| `DAT_10114960` | `g_heapMode` | Flag de modo: `-1` usa descritor estático; outro valor usa alocação dinâmica. |
| `PTR_LOOP_10114950` | `g_heapListSentinel` / `g_staticHeap` | Nó sentinela da lista circular de heaps; também descritor estático. |
| `PTR_LOOP_10114954` | `g_heapListPrev` | Ponteiro `prev` do sentinela. |
| `DAT_1016a484` | `g_processHeap` | Handle do heap de processo, usado por `HeapAlloc`/`HeapFree`. |
| `DAT_10100150` | `pfnHeapAlloc` | Ponteiro para `HeapAlloc` (inferido pela assinatura). |
| `DAT_10100154` | `pfnHeapFree` | Ponteiro para `HeapFree` (inferido pela assinatura). |
| `DAT_101001dc` | `pfnVirtualAlloc` | Ponteiro para `VirtualAlloc` (inferido pela assinatura). |
| `DAT_101001d0` | `pfnVirtualFree` | Ponteiro para `VirtualFree` (inferido pela assinatura). |

### Descritor de heap (`0x2020` bytes)
| Offset | Campo provável | Descrição |
|---:|---|---|
| `+0x00` | `next` | Próximo heap na lista circular. |
| `+0x04` | `prev` | Heap anterior na lista circular. |
| `+0x08` | `bins` | Ponteiro para a tabela de bins em `+0x18`. |
| `+0x0C` | `smallBins` / `bins16` | Ponteiro para `bins[16]`, em `+0x98`. |
| `+0x10` | `base` | Início da memória virtual reservada. |
| `+0x14` | `limit` / `end` | Fim da memória virtual reservada (`base + 0x400000`). |
| `+0x18` a `+0x2017` | `bins[0..1023]` | Tabela de `1024` bins; cada bin tem 2 ponteiros (`8` bytes). |

### Região de memória virtual
| Região | Tamanho | Uso inferido |
|---|---:|---|
| Reservada | `0x400000` (`4 MiB`) | Área total do heap. |
| Commitada inicialmente | `0x10000` (`64 KiB`) | Área inicial subdividida em `16` blocos de `4 KiB`. |

## Chamadas importantes
- `DAT_10100150` — alocação do descritor dinâmico (`HeapAlloc`, inferido).
- `DAT_101001dc` — reserva de `4 MiB` e commit de `64 KiB` (`VirtualAlloc`, inferido).
- `DAT_101001d0` — liberação da região reservada em caso de falha (`VirtualFree`, inferido).
- `DAT_10100154` — liberação do descritor dinâmico em caso de falha (`HeapFree`, inferido).
- `_memset` — zera os primeiros `64 KiB`.

## Pseudocódigo limpo

```c
typedef struct HeapBin {
    void *a;
    void *b;
} HeapBin;

typedef struct Heap {
    struct Heap *next;          // +0x00
    struct Heap *prev;          // +0x04
    HeapBin    *bins;           // +0x08 -> +0x18
    HeapBin    *bins16;         // +0x0C -> +0x98 (bins[16])
    void       *base;           // +0x10
    void       *limit;          // +0x14 -> base + 0x400000
    HeapBin     binTable[1024]; // +0x18 .. +0x2017
} Heap;

Heap *CreateHeap(void)
{
    Heap *heap;

    if (g_heapMode == -1) {
        heap = &g_staticHeap;
    } else {
        heap = HeapAlloc(g_processHeap, 0, sizeof(Heap)); // 0x2020
        if (heap == NULL)
            return NULL;
    }

    void *base = VirtualAlloc(NULL, 0x400000, MEM_RESERVE, PAGE_READWRITE);
    if (base != NULL) {
        if (VirtualAlloc(base, 0x10000, MEM_COMMIT, PAGE_READWRITE) != NULL) {
            /* Inserção na lista circular dupla de heaps */
            if (heap == &g_staticHeap) {
                if (g_staticHeap.next == NULL)
                    g_staticHeap.next = &g_staticHeap;
                if (g_staticHeap.prev == NULL)
                    g_staticHeap.prev = &g_staticHeap;
            } else {
                heap->next = &g_staticHeap;
                heap->prev = g_staticHeap.prev;
                g_staticHeap.prev = heap;
                heap->prev->next = heap;
            }

            heap->bins    = &heap->binTable[0];   // +0x18
            heap->bins16  = &heap->binTable[16];  // +0x98
            heap->base    = base;
            heap->limit   = (char *)base + 0x400000;

            for (int i = 0; i < 0x400; i++) {
                heap->binTable[i].a = (i < 16) ? (void *)0xF0 : (void *)-1;
                heap->binTable[i].b = (void *)0xF1;
            }

            memset(base, 0, 0x10000);

            for (int *p = (int *)base; p < (int *)((char *)base + 0x10000); p += 0x400) {
                *((unsigned char *)p + 0xF8) = 0xFF;   // offset 0x3e ints = 0xF8 bytes
                p[0] = (int)(p + 2);                  // bloco + 8 bytes
                p[1] = 0xF0;
            }

            return heap;
        }

        VirtualFree(base, 0, MEM_RELEASE);
    }

    if (heap != &g_staticHeap)
        HeapFree(g_processHeap, 0, heap);

    return NULL;
}
```