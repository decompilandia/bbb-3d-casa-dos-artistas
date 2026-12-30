# Relatório de análise — `FUN_1009fff3`

## Nome provável
**`MemFree` / `bbMemFree`** — rotina de liberação de bloco em um alocador customizado de memória por arenas/regiões (inferência).

## Assinatura
```c
void MemFree(uint *arena, int ptr);
```

## Parâmetros
- **`arena` (`param_1`)**: ponteiro para descritor de arena (5 `uint32`).
- **`ptr` (`param_2`)**: ponteiro de usuário retornado pelo alocador; o header fica 4 bytes antes.

## Passo a passo
1. Lê o header do bloco em `ptr - 4`; o bit 0 indica bloco alocado.
2. Converte para tamanho livre (`size - 1`) e calcula o índice da região: `(ptr - arena->base) >> 15`.
3. Coalesce com o bloco seguinte se ele estiver livre, removendo-o da lista livre do seu tamanho.
4. Coalesce com o bloco anterior se ele estiver livre; se a classe de tamanho mudar, remove o bloco anterior da lista antiga.
5. Insere o bloco resultante na lista livre da classe correspondente ao novo tamanho, se necessário.
6. Escreve header e footer livres com o tamanho coalescido.
7. Decrementa o contador de blocos alocados da região.
8. Se a região ficou vazia, agenda/libera memória via `VirtualFree`, atualiza bitmaps e, se toda a arena ficou vazia, remove a arena da lista global.

## Globais / estruturas (offsets)

### Descritor de arena (`uint *arena`, 5 words)
| Offset | Campo |
|---|---|
| `+0` | bitmask de classes 0..31 com listas não vazias |
| `+4` | bitmask de classes 32..63 com listas não vazias |
| `+8` | flags (bit 0 usado no esvaziamento da arena) |
| `+12` | endereço base da arena |
| `+16` | ponteiro para bloco de controle (`meta`) |

### Bloco de controle (`meta = arena[4]`)
| Offset | Campo |
|---|---|
| `+4 .. +0x43` | `char classUseCount[64]` |
| `+0x44 + region*4` | bitmask baixo da região |
| `+0xc4 + region*4` | bitmask alto da região |
| `+0x144 + region*0x204` | metadados da região |

### Metadados da região (`0x204` bytes)
| Offset | Campo |
|---|---|
| `+0` | contador de blocos alocados (compartilha base do sentinela da classe 0) |
| `+4 + class*8` | `next` da lista livre da classe |
| sentinela usada como `prev` | endereço base do sentinela |

### Bloco de memória
| Offset | Campo |
|---|---|
| header `+0` | tamanho em bytes; bit 0 = 1 alocado, 0 livre |
| `+4` | `next` (somente se livre) |
| `+8` | `prev` (somente se livre) |
| footer `-4` | tamanho repetido (somente se livre) |

### Globais importantes
| Global | Uso inferido |
|---|---|
| `DAT_101001d0` | `VirtualFree` |
| `DAT_10100154` | `HeapFree`/liberador de metadados |
| `DAT_1016a46c` | índice da região atualmente em liberação diferida |
| `DAT_1016a474` | arena atualmente em liberação diferida |
| `DAT_1016a478` | quantidade de arenas |
| `DAT_1016a47c` | limite/fim da tabela de arenas |
| `DAT_1016a484` | handle de heap para metadados |

## Chamadas importantes
- `VirtualFree(..., 0x8000, MEM_DECOMMIT)` — descomite região vazia.
- `VirtualFree(..., 0, MEM_RELEASE)` — libera arena inteira quando todas as regiões estão vazias.
- `HeapFree(...)` — libera metadados da arena.
- `FUN_1009a1d0(...)` — remove arena da tabela global (inferência).

## Pseudocódigo limpo
```c
void MemFree(uint *arena, int ptr)
{
    uint *p = (uint *)(ptr - 4);
    uint header = *p;
    uint size = header - 1;              // tamanho real
    uint regionIndex = (ptr - arena[3]) >> 15;
    int *region = (int *)(arena[4] + 0x144 + regionIndex * 0x204);

    if ((size & 1) == 0) {               // bloco alocado? header era ímpar
        uint nextHeader = *(uint *)(p + size);
        uint prevFooter = *(uint *)(ptr - 8);

        // Coalesce com próximo bloco livre
        if ((nextHeader & 1) == 0) {
            uint nextClass = (nextHeader >> 4) - 1;
            if (nextClass > 63) nextClass = 63;

            // se era o único bloco da classe, limpa bit global/regional
            if (*(uint *)(p + size + 4) == *(uint *)(p + size + 8)) {
                // remove bit correspondente
                ...
            }

            size += nextHeader;

            // unlink próximo bloco da lista livre
            *(uint **)(*(uint *)(p + header + 8) + 4) = *(uint *)(p + header + 4);
            *(uint **)(*(uint *)(p + header + 4) + 8) = *(uint *)(p + header + 8);
        }

        uint newClass = (size >> 4) - 1;
        if (newClass > 63) newClass = 63;

        // Coalesce com bloco anterior livre
        if ((prevFooter & 1) == 0) {
            uint *prev = (uint *)(p - prevFooter);
            uint prevClass = (prevFooter >> 4) - 1;
            if (prevClass > 63) prevClass = 63;

            size += prevFooter;
            newClass = (size >> 4) - 1;
            if (newClass > 63) newClass = 63;

            if (prevClass != newClass) {
                if (prev[1] == prev[2]) {
                    // remove bit da classe antiga
                    ...
                }
                // unlink bloco anterior
                *(uint **)(prev[2] + 4) = prev[1];
                *(uint **)(prev[1] + 8) = prev[2];
                p = prev;
            } else {
                p = prev;
            }
        }

        // Insere na lista livre da nova classe, se necessário
        if ((prevFooter & 1) != 0 || prevClass != newClass) {
            p[1] = region[newClass * 2 + 1];
            p[2] = (uint)(region + newClass * 2);
            region[newClass * 2 + 1] = (int)p;
            ((uint *)p[1])[2] = (uint)p;

            if (p[1] == p[2]) { // lista estava vazia
                arena[(newClass < 32) ? 0 : 1] |= 1u << (newClass & 31);
                arena[4][...] |= ...; // bitmask regional
                ((char *)arena[4])[4 + newClass]++;
            }
        }

        *p = size;                           // header livre
        *(uint *)(p + size - 4) = size;      // footer livre

        (*region)--;                         // menos um bloco alocado

        if (*region == 0) {
            // liberação diferida/região vazia
            if (DAT_1016a474 != NULL) {
                VirtualFree(DAT_1016a46c * 0x8000 + DAT_1016a474[3],
                            0x8000, 0x4000);
                DAT_1016a474[2] |= 1u << DAT_1016a46c;
                DAT_1016a474[4][0xc4/4 + DAT_1016a46c] = 0;
                if (--((char *)DAT_1016a474[4])[0x43] == 0)
                    DAT_1016a474[1] &= ~1u;
                if (DAT_1016a474[2] == 0xFFFFFFFF) {
                    VirtualFree(DAT_1016a474[3], 0, 0x8000);
                    HeapFree(DAT_1016a484, 0, DAT_1016a474[4]);
                    // remove arena da tabela global
                    ...
                    if (DAT_1016a474 < arena) arena -= 5;
                }
            }
            DAT_1016a474 = arena;
            DAT_1016a46c = regionIndex;
        }
    }
}
```