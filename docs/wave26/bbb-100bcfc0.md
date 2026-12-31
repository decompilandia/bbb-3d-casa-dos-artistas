# Relatório de tradução — `FUN_100bcfc0`

## Nome provável
**`FreeMeshResources` / rotina de liberação de recursos de objeto gráfico** (inferência).  
A função libera seletivamente recursos associados a um objeto, conforme uma máscara de bits e um índice opcional.

## Assinatura provável
```c
void FreeMeshResources(void *graphics, Objeto *obj, uint mask, int index);
```

- `param_1` (`graphics`): contexto/dispositivo gráfico; deve ser não nulo.
- `param_2` (`obj`): ponteiro para a estrutura do objeto; deve ser não nulo.
- `param_3` (`mask`): máscara de recursos a liberar.
- `param_4` (`index`): índice do elemento a liberar; `-1` significa “todos”.

## Passo a passo
1. Valida `graphics` e `obj`; se algum for nulo, retorna.
2. Lê a máscara alocada do objeto em `obj+0xb8`.
3. Se o bit `0x4000` estiver ativo em `obj+0xb8 & mask`:
   - Se `index == -1`: libera recursivamente cada elemento do array em `obj+0x38`, depois libera o próprio array, zera contador `obj+0x30` e ponteiro `obj+0x38`.
   - Se `index != -1`: libera apenas o ponteiro em `obj+0x38[index*0x10 + 4]`, se existir.
4. Se o bit `0x2000` estiver ativo: libera `obj+0x4c`, limpa bit `0x10` em `obj+0x08`, zera `obj+0x4c`.
5. Calcula `u = obj+0xb8 & mask`.
6. Se `u & 0x100`: limpa bit `0x40` do byte `obj+0x09`.
7. Se `u & 0x80`: libera `obj+0xa0`, `obj+0xac` e o array de ponteiros em `obj+0xb0` (quantidade em byte `obj+0xb5`), depois libera o array; limpa bit `0x04` em `obj+0x09`.
8. Se `obj+0xb8 & mask & 0x10`: libera `obj+0xc4` e `obj+0xc8` (`200` decimal), limpa bit `0x10` em `obj+0x09`, zera ambos.
9. Se `obj+0xb8 & mask & 0x20`:
   - Se `index == -1`: libera recursivamente cada elemento do array `obj+0xd4`, depois libera o array; limpa bit `0x20` em `obj+0x09`.
   - Se `index != -1`: libera os dois ponteiros do elemento `index` do array `obj+0xd4`.
10. Se `obj+0xb8 & mask & 0x200`:
    - Se `index == -1`: libera recursivamente cada elemento do array `obj+0xbc`, depois libera o array.
    - Se `index != -1`: libera o ponteiro no elemento `index` do array `obj+0xbc`.
11. Se `obj+0xb8 & mask & 0x08`: libera `obj+0x7c`, limpa bit `0x40` em `obj+0x08`, zera `obj+0x7c`.
12. Se `obj+0xb8 & mask & 0x1000`: chama `FUN_100bcef5(graphics, obj+0x10)`, limpa bit `0x08` em `obj+0x08`, zera `obj+0x10` e `obj+0x14`.
13. Se `obj+0xb8 & mask & 0x40`: libera cada ponteiro do array `obj+0xf8` (quantidade em `obj+0x04`), depois libera o array; limpa bit `0x80` em `obj+0x09`.
14. Se `index != -1`: remove da máscara os bits `0x4000`, `0x200` e `0x20` (`mask &= 0xffffbddf`), preservando os arrays principais.
15. Atualiza `obj+0xb8 &= ~mask`.

## Globais / estruturas (offsets)
Estrutura apontada por `param_2` (inferência de campos):

| Offset | Tipo | Uso |
|---|---:|---|
| `+0x04` | `int` | quantidade de ponteiros no array `+0xf8` |
| `+0x08` | `uint` | flags; bits limpos em operações específicas |
| `+0x09` | `byte` | flags; bits limpos em operações específicas |
| `+0x10` | `void*` | recurso liberado por `FUN_100bcef5` |
| `+0x14` | `ushort` | zerado junto com `+0x10` |
| `+0x30` | `int` | quantidade de elementos no array `+0x38` |
| `+0x38` | `void*` | array de elementos de 16 bytes; ponteiro útil em `+4` |
| `+0x4c` | `void*` | recurso liberado quando bit `0x2000` |
| `+0x7c` | `void*` | recurso liberado quando bit `0x08` |
| `+0xa0` | `void*` | recurso liberado quando bit `0x80` |
| `+0xac` | `void*` | recurso liberado quando bit `0x80` |
| `+0xb0` | `void**` | array de ponteiros liberado quando bit `0x80` |
| `+0xb5` | `byte` | quantidade de ponteiros em `+0xb0` |
| `+0xb8` | `uint` | máscara de recursos alocados |
| `+0xbc` | `void*` | array de elementos de 20 bytes; ponteiro útil em `+8` |
| `+0xc0` | `int` | quantidade de elementos no array `+0xbc` |
| `+0xc4` | `void*` | recurso liberado quando bit `0x10` |
| `+0xc8` (`200`) | `void*` | recurso liberado quando bit `0x10` |
| `+0xd4` | `void*` | array de elementos de 16 bytes; ponteiros em `+0` e `+8` |
| `+0xd8` | `int` | quantidade de elementos no array `+0xd4` |
| `+0xf8` | `void**` | array de ponteiros liberado quando bit `0x40` |

Máscara `param_3` / bits observados:

| Bit | Ação |
|---:|---|
| `0x4000` | libera array de superfícies/elementos em `+0x38` |
| `0x2000` | libera `+0x4c` |
| `0x100` | limpa flag em `+0x09` |
| `0x80` | libera `+0xa0`, `+0xac`, array `+0xb0` |
| `0x10` | libera `+0xc4`, `+0xc8` |
| `0x20` | libera array `+0xd4` |
| `0x200` | libera array `+0xbc` |
| `0x08` | libera `+0x7c` |
| `0x1000` | libera `+0x10` via `FUN_100bcef5` |
| `0x40` | libera array `+0xf8` |

## Chamadas importantes
- `FUN_100b8d85(graphics, ptr)`: liberador genérico de recurso ponteiro (inferência).
- `FUN_100bcef5(graphics, ptr)`: liberador específico para o campo `+0x10` (inferência).
- `FUN_100bcfc0(...)`: chamada recursiva para liberar elementos individuais de arrays.

## Pseudocódigo limpo
```c
void liberar_recursos_objeto(void *g, Objeto *o, uint mask, int index) {
    if (!g || !o) return;

    uint alocado = o->mask_recursos; // +0xb8

    if ((alocado & mask & 0x4000) != 0) {
        if (index == -1) {
            for (int i = 0; i < o->qtd_surfaces; i++) // +0x30
                liberar_recursos_objeto(g, o, 0x4000, i);
            liberar_recurso(g, o->surfaces); // +0x38
            o->surfaces = NULL;
            o->qtd_surfaces = 0;
        } else if (o->surfaces != NULL) {
            void *p = o->surfaces[index * 0x10 + 4]; // ponteiro em +4
            if (p) {
                liberar_recurso(g, p);
                o->surfaces[index * 0x10 + 4] = NULL;
            }
        }
    }

    if ((alocado & mask & 0x2000) != 0) {
        liberar_recurso(g, o->campo_4c); // +0x4c
        o->flags_08 &= ~0x10;            // +0x08
        o->campo_4c = NULL;
    }

    uint u = alocado & mask;

    if (u & 0x100)
        o->flags_09 &= ~0x40; // +0x09

    if (u & 0x80) {
        liberar_recurso(g, o->ptr_a0); // +0xa0
        liberar_recurso(g, o->ptr_ac); // +0xac
        o->ptr_a0 = NULL;
        o->ptr_ac = NULL;

        if (o->array_b0 != NULL) { // +0xb0
            if (o->qtd_b0 != 0) { // +0xb5
                for (int i = 0; i < (int)(unsigned char)o->qtd_b0; i++) {
                    liberar_recurso(g, o->array_b0[i]);
                    o->array_b0[i] = NULL;
                }
            }
            liberar_recurso(g, o->array_b0);
            o->array_b0 = NULL;
        }
        o->flags_09 &= ~0x04; // +0x09
    }

    if ((alocado & mask & 0x10) != 0) {
        liberar_recurso(g, o->ptr_c4); // +0xc4
        liberar_recurso(g, o->ptr_c8); // +0xc8 / 200
        o->flags_09 &= ~0x10;          // +0x09
        o->ptr_c4 = NULL;
        o->ptr_c8 = NULL;
    }

    if ((alocado & mask & 0x20) != 0) {
        if (index == -1) {
            if (o->array_d4 != NULL) { // +0xd4
                if (o->qtd_d4 > 0) {  // +0xd8
                    for (int i = 0; i < o->qtd_d4; i++)
                        liberar_recursos_objeto(g, o, 0x20, i);
                }
                liberar_recurso(g, o->array_d4);
                o->array_d4 = NULL;
                o->qtd_d4 = 0;
            }
            o->flags_09 &= ~0x20; // +0x09
        } else if (o->array_d4 != NULL) {
            int base = index * 0x10;
            liberar_recurso(g, *(void **)(o->array_d4 + base));      // +0
            liberar_recurso(g, *(void **)(o->array_d4 + base + 8)); // +8
            *(void **)(o->array_d4 + base) = NULL;
            *(void **)(o->array_d4 + base + 8) = NULL;
        }
    }

    if ((alocado & mask & 0x200) != 0) {
        if (index == -1) {
            if (o->array_bc != NULL) { // +0xbc
                if (o->qtd_bc > 0) {  // +0xc0
                    for (int i = 0; i < o->qtd_bc; i++)
                        liberar_recursos_objeto(g, o, 0x200, i);
                }
                liberar_recurso(g, o->array_bc);
                o->array_bc = NULL;
                o->qtd_bc = 0;
            }
        } else if (o->array_bc != NULL) {
            liberar_recurso(g, *(void **)(o->array_bc + index * 0x14 + 8)); // +8
            *(void **)(o->array_bc + index * 0x14 + 8) = NULL;
        }
    }

    if ((alocado & mask & 0x08) != 0) {
        liberar_recurso(g, o->ptr_7c); // +0x7c
        o->flags_08 &= ~0x40;          // +0x08
        o->ptr_7c = NULL;
    }

    if ((alocado & mask & 0x1000) != 0) {
        liberar_recurso_especial(g, o->ptr_10); // +0x10 via FUN_100bcef5
        o->flags_08 &= ~0x08;                  // +0x08
        o->ptr_10 = NULL;
        o->campo_14 = 0;                       // +0x14
    }

    if ((alocado & mask & 0x40) != 0) {
        if (o->array_f8 != NULL) { // +0xf8
            for (int i = 0; i < o->qtd_f8; i++) { // +0x04
                liberar_recurso(g, o->array_f8[i]);
                o->array_f8[i] = NULL;
            }
            liberar_recurso(g, o->array_f8);
            o->array_f8 = NULL;
        }
        o->flags_09 &= ~0x80; // +0x09
    }

    if (index != -1)
        mask &= 0xffffbddf; // preserva arrays principais em liberação por índice

    o->mask_recursos &= ~mask; // +0xb8
}
```