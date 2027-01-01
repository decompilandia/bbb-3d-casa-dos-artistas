# Relatório de função `FUN_100f07bd`

## Nome provável
Alocador linear (bump/arena allocator) alinhado a 8 bytes, associado a um estado de decodificação OGG Vorbis do FMOD 3.72 (inferência). Provável nome original: `Vorbis_Alloc` / `ov_malloc` / `arena_alloc` (inferência).

## Assinatura
```c
void* FUN_100f07bd(void* state, int size);
```

## Parâmetros
- `param_1` (`state`): ponteiro para estrutura de estado/arena do decodificador (inferência).
- `param_2` (`size`): tamanho em bytes solicitado.

## Retorno
Ponteiro (`void*`) para bloco de memória alinhado a 8 bytes dentro do buffer atual da arena.

## Passo a passo
1. Calcula `uVar4 = (param_2 + 7) & ~7`, arredondando o tamanho para múltiplo de 8 (alinhamento).
2. Verifica se o espaço restante no buffer atual é suficiente: `currentSize < currentOffset + uVar4`.
3. Se não couber:
   a. Se já existia um buffer atual (`currentBuffer != 0`):
      - Aloca um nó de 8 bytes via `FUN_100d244c`.
      - Acumula o offset usado do buffer antigo em `totalUsed` (`totalUsed += currentOffset`).
      - Encadeia o nó na lista de blocos anteriores: `node->next = blockList`, `node->buffer = currentBuffer`, `blockList = node`.
   b. Aloca um novo buffer de tamanho exatamente `uVar4` via `FUN_100d244c`.
   c. Zera `currentOffset = 0`.
   d. Define `currentBuffer = novoBuffer` e `currentSize = uVar4`.
4. Reserva `uVar4` bytes no buffer atual: `oldOffset = currentOffset; currentOffset += uVar4`.
5. Retorna `currentBuffer + oldOffset`.

## Estrutura / offsets (em `param_1`)
| Offset | Campo (inferência) | Tipo | Descrição |
|--------|-------------------|------|-----------|
| `+0x44` | `currentBuffer` | `void*` | Buffer de memória atual da arena |
| `+0x48` | `currentOffset` | `int` | Posição/bytes já usados no buffer atual |
| `+0x4c` | `currentSize` | `int` | Tamanho total do buffer atual |
| `+0x50` | `totalUsed` | `int` | Total acumulado de bytes usados em buffers anteriores (inferência) |
| `+0x54` | `blockList` | `Node*` | Cabeça da lista encadeada de blocos anteriores (inferência) |

### Nó da lista encadeada (8 bytes)
| Offset | Campo (inferência) | Tipo |
|--------|-------------------|------|
| `+0x00` | `buffer` | `void*` | Ponteiro para bloco anterior |
| `+0x04` | `next` | `Node*` | Próximo nó |

## Chamadas importantes
- `FUN_100d244c(0, size, "F:\\dev\\fmodsrc\\3.72\\win\\ogg_vorbis\\...", linha)`: alocador de baixo nível (malloc wrapper com informação de debug/arquivo/linha). Primeiro argumento possivelmente flags/heap (inferência).

## Pseudocódigo limpo
```c
void* arena_alloc(Arena* a, int size) {
    uint aligned = (size + 7) & ~7u;

    if (a->currentSize < (int)(a->currentOffset + aligned)) {
        if (a->currentBuffer != NULL) {
            Node* node = (Node*)low_alloc(0, 8, FILE, 0x66);
            a->totalUsed += a->currentOffset;
            node->next   = a->blockList;
            node->buffer = a->currentBuffer;
            a->blockList = node;
        }
        a->currentSize   = aligned;
        a->currentBuffer = (void*)low_alloc(0, aligned, FILE, 0x6e);
        a->currentOffset = 0;
    }

    int oldOffset = a->currentOffset;
    a->currentOffset += aligned;
    return (void*)((char*)a->currentBuffer + oldOffset);
}
```