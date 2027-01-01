# Relatório de função decompilada

## Nome provável
`ogg_vorbis_arena_alloc` (inferência) — alocador de arena alinhado a 8 bytes usado no caminho Ogg Vorbis/FMOD, conforme string de origem `C:\dev\fmod360src\ogg_vorbis\...`.

## Assinatura observada
```c
int FUN_100a8d3c(int param_1, int param_2)
```

- `param_1`: ponteiro para estrutura de estado de alocação/arena (inferência).
- `param_2`: tamanho solicitado em bytes.

## Comportamento passo a passo
1. Arredonda `param_2` para múltiplo de 8 bytes (`uVar4 = (param_2 + 7) & ~7`).
2. Verifica se o buffer atual tem espaço suficiente:
   - condição: `capacidade_atual < usado_atual + tamanho_arredondado`.
3. Se não houver espaço e existir buffer atual (`+0x44 != 0`):
   - aloca um nó de 8 bytes via `FUN_10091ae1`;
   - acumula em `+0x50` a quantidade usada do buffer antigo;
   - preenche o nó:
     - `nó[0] = ponteiro do buffer antigo`;
     - `nó[1] = cabeça anterior da lista`;
   - atualiza a cabeça da lista em `+0x54`.
4. Aloca um novo buffer com tamanho exatamente `uVar4` via `FUN_10091ae1`.
5. Reinicia o contador de uso do buffer atual para `0`.
6. Define o novo buffer como buffer atual e sua capacidade como `uVar4`.
7. Reserva `uVar4` bytes no buffer atual, incrementando o offset de uso.
8. Retorna o ponteiro para o bloco recém-reservado: `buffer_atual + offset_anterior`.

## Estrutura/offsets inferidos
Estrutura apontada por `param_1`:

| Offset | Tipo provável | Significado inferido |
|---|---:|---|
| `+0x44` | `void*` / `int` | ponteiro base do buffer atual |
| `+0x48` | `uint` / `int` | bytes já usados no buffer atual |
| `+0x4c` | `uint` / `int` | capacidade do buffer atual |
| `+0x50` | `int` | acumulado de bytes usados em buffers anteriores (inferência) |
| `+0x54` | `node*` | cabeça da lista ligada de buffers anteriores |

Nó de 8 bytes alocado para histórico:

| Offset do nó | Tipo provável | Significado inferido |
|---:|---:|---|
| `+0` | `void*` | ponteiro para buffer antigo |
| `+4` | `node*` | próximo nó / cabeça anterior |

## Chamadas importantes
- `FUN_10091ae1(0, tamanho, arquivo, linha)`:
  - alocador de memória com rastreamento de origem (inferência), usado para alocar nós de histórico e buffers de dados.
  - Chamadas observadas com arquivo `C:\dev\fmod360src\ogg_vorbis\...`.

## Pseudocódigo limpo
```c
void *ogg_vorbis_arena_alloc(Arena *a, int requested_size)
{
    uint size = (requested_size + 7) & ~7U;

    if (a->capacity < (int)(a->used + size)) {
        if (a->current_buffer != NULL) {
            HistoryNode *node = alloc(8, source_file, 0x6C);
            a->total_used_previous += a->used;
            node->buffer = a->current_buffer;
            node->next = a->history_head;
            a->history_head = node;
        }

        a->capacity = size;
        a->current_buffer = alloc(size, source_file, 0x74);
        a->used = 0;
    }

    uint old_used = a->used;
    a->used += size;
    return (void *)((char *)a->current_buffer + old_used);
}
```