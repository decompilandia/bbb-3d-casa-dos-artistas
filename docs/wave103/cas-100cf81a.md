# Relatório de tradução — `FUN_100cf81a`

## Nome provável
`FUN_100cf81a` — **inicializador/registrador de objeto ou descritor de tipo interno** (inferência).  
A função preenche uma tabela de ponteiros de função em offsets fixos do objeto e o insere em uma lista duplamente ligada associada a um global.

## Parâmetros
- `param_1`: `undefined4 *` — ponteiro para estrutura/objeto de 4 bytes por campo (array de dwords). É modificado in-place.

## Passo a passo
1. Preenche `param_1[0x60]` até `param_1[0x70]` com endereços de funções (`LAB_...` / `FUN_...`), formando uma tabela de métodos/callbacks.
2. Lê o ponteiro armazenado em `PTR_DAT_1011b8c4 + 0x94`.
3. Guarda esse valor em `param_1[1]` (campo de ligação, provavelmente `next`/sucessor).
4. Define `*param_1` como `PTR_DAT_1011b8c4 + 0x90` (campo de ligação, provavelmente `prev`/antecessor ou sentinela).
5. Atualiza `PTR_DAT_1011b8c4 + 0x94` para apontar para `param_1`.
6. Atualiza o campo apontado por `param_1[1]` para apontar de volta para `param_1`, fechando a ligação dupla.

## Globais / estruturas (offsets)
- `PTR_DAT_1011b8c4`: ponteiro global para uma estrutura base/gerenciador (inferência).
  - `+0x90`: endereço usado como antecessor/sentinela da lista (inferência).
  - `+0x94`: ponteiro para nó/elemento da lista, lido e atualizado (inferência).
- `param_1` (estrutura de dwords):
  - offset `0x00` (`param_1[0]`): ligação anterior/sentinela (inferência).
  - offset `0x04` (`param_1[1]`): ligação posterior (inferência).
  - offsets `0x180`..`0x1c0` aproximadamente (`param_1[0x60]`..`param_1[0x70]`): tabela de ponteiros de função/métodos.

### Tabela de métodos preenchida
| Índice | Offset em bytes | Valor atribuído |
|---|---:|---|
| `0x60` | `0x180` | `&LAB_100cfe64` |
| `0x61` | `0x184` | `FUN_100cfe9c` |
| `0x62` | `0x188` | `&LAB_100cfecb` |
| `99` | `0x18C` | `FUN_100cfefb` |
| `100` | `0x190` | `&LAB_100cffda` |
| `0x65` | `0x194` | `FUN_100d0055` |
| `0x66` | `0x198` | `FUN_100d00fd` |
| `0x67` | `0x19C` | `FUN_100d01ea` |
| `0x68` | `0x1A0` | `FUN_100d025b` |
| `0x6B` | `0x1AC` | `FUN_100d02cd` |
| `0x6C` | `0x1B0` | `&LAB_100d02c2` |
| `0x6D` | `0x1B4` | `FUN_100d08ba` |
| `0x6E` | `0x1B8` | `&LAB_100d09d2` |
| `0x70` | `0x1C0` | `&LAB_100d6ff0` |

## Chamadas importantes
- Nenhuma chamada de função direta dentro de `FUN_100cf81a`.
- Apenas atribuições de endereços de funções e manipulação de ponteiros de lista.

## Pseudocódigo limpo
```c
void FUN_100cf81a(undefined4 *obj)
{
    // Preenchimento da tabela de métodos/callbacks
    obj[0x60] = &LAB_100cfe64;
    obj[0x61] = FUN_100cfe9c;
    obj[0x62] = &LAB_100cfecb;
    obj[99]   = FUN_100cfefb;
    obj[100]  = &LAB_100cffda;
    obj[0x65] = FUN_100d0055;
    obj[0x66] = FUN_100d00fd;
    obj[0x67] = FUN_100d01ea;
    obj[0x68] = FUN_100d025b;
    obj[0x6B] = FUN_100d02cd;
    obj[0x6C] = &LAB_100d02c2;
    obj[0x6D] = FUN_100d08ba;
    obj[0x6E] = &LAB_100d09d2;
    obj[0x70] = &LAB_100d6ff0;

    // Inserção em lista duplamente ligada associada ao global
    obj[1] = *(PTR_DAT_1011b8c4 + 0x94);   // sucessor anterior
    *obj   = PTR_DAT_1011b8c4 + 0x90;       // antecessor/sentinela
    *(PTR_DAT_1011b8c4 + 0x94) = obj;       // atualiza ponteiro global
    *obj[1] = obj;                          // liga o sucessor de volta
}
```