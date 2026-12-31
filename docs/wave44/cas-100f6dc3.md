# Relatório de tradução — `FUN_100f6dc3`

## Nome provável
`FUN_100f6dc3` — provável **desempacotador/criador de estrutura de codebook/tabela de códigos** (Vorbis/OGG, inferência). A função aloca uma estrutura, lê campos de um fluxo de bits, monta arrays auxiliares e valida limites antes de retornar o objeto; em caso de falha, libera e retorna `NULL`.

## Assinatura inferida
```c
void *FUN_100f6dc3(void *ctx, void *bitstream);
```
- `param_1` (`uint *`): contexto/estado externo usado apenas para validação; acessa `*(int *)(param_1 + 0x1c)` e depois `+0x18`.
- `param_2` (`int`): fluxo/leitor de bits; é salvo em `uVar2` e usado nas leituras.
- Retorno: ponteiro para estrutura alocada de `0x714` bytes, ou `NULL` em falha.

## Passo a passo
1. Inicializa `local_8 = 0`.
2. Aloca `0x714` bytes (`1812` bytes) via `FUN_100d25e1(0, 0x714, arquivo_fonte, 0xca)`.
3. Obtém `iVar1 = ctx->ptr_0x1c->value_0x18` para validação posterior.
4. Lê e armazena:
   - `obj[0] = read(bits, 24)`
   - `obj[1] = read(bits, 24)`
   - `obj[2] = read(bits, 24) + 1`
   - `obj[3] = read(bits, 6) + 1`
   - `obj[4] = read(bits, 8)`
5. Para `i = 0` até `obj[3] - 1`:
   - lê 3 bits em `uVar6`;
   - lê 1 bit de flag;
   - se a flag for não-zero, lê 5 bits e faz `uVar6 |= bits5 << 3`;
   - armazena em `obj + 5 + i`;
   - chama `FUN_100f6edf(uVar6)` e acumula o resultado em `local_8`.
6. Se `local_8 > 0`, lê `local_8` valores de 8 bits para o array em `obj + 0x45`.
7. Valida:
   - exige `obj[4] < iVar1`;
   - se essa condição for verdadeira, exige que todos os `local_8` valores do array `obj + 0x45` sejam `< iVar1`;
   - se `obj[4] >= iVar1`, ou se algum valor do array for `>= iVar1`, considera falha.
8. Em falha, chama `FUN_100f6cfa(obj)` e retorna `NULL`.
9. Em sucesso, retorna `obj`.

## Globais / estruturas e offsets
### Estrutura alocada (`0x714` bytes)
| Offset (bytes) | Campo | Descrição inferida |
|---|---:|---|
| `+0x00` | `u32` | primeiro valor lido com 24 bits |
| `+0x04` | `u32` | segundo valor lido com 24 bits |
| `+0x08` | `u32` | terceiro valor lido com 24 bits, mais 1 |
| `+0x0C` | `u32` | valor lido com 6 bits, mais 1; também usado como contador do primeiro array |
| `+0x10` | `u32` | valor lido com 8 bits; usado na validação |
| `+0x14` | `u32[]` | array com `obj[3]` entradas; cada entrada é valor combinado de 3 bits + 5 bits opcionais |
| `+0x114` | `u32[]` | array com `local_8` entradas; cada entrada lida com 8 bits |

### Contexto externo (`param_1`)
| Offset | Descrição |
|---|---|
| `param_1 + 0x1C` | ponteiro para outra estrutura |
| `*(param_1 + 0x1C) + 0x18` | inteiro `iVar1`, usado como limite superior na validação |

### Chamadas importantes
- `FUN_100d25e1(0, 0x714, s_F__dev_fmodsrc372win_ogg_vorbis__..., 0xca)`: alocação de memória com informação de arquivo/linha (inferência).
- `FUN_100f53d0(bitstream, n)`: leitura de `n` bits do fluxo (inferência).
- `FUN_100f6edf(valor)`: helper que converte o valor combinado em uma quantidade acumulada em `local_8` (semântica exata não determinada pelo trecho, inferência).
- `FUN_100f6cfa(obj)`: liberação/destruição da estrutura em caso de falha (inferência).

## Pseudocódigo limpo
```c
typedef struct {
    uint32 f0;
    uint32 f1;
    uint32 f2;          // read24 + 1
    uint32 f3;          // read6 + 1
    uint32 f4;          // read8
    uint32 arrA[64];    // em +0x14, quantidade = f3
    uint32 arrB[];      // em +0x114, quantidade = local_8
} Obj_714;

void *FUN_100f6dc3(void *ctx, void *bs)
{
    uint32 local_8 = 0;
    Obj_714 *obj = alloc(0x714);

    int iVar1 = ((Struct1 *)ctx->ptr_0x1c)->value_0x18;

    obj->f0 = read_bits(bs, 24);
    obj->f1 = read_bits(bs, 24);
    obj->f2 = read_bits(bs, 24) + 1;
    obj->f3 = read_bits(bs, 6) + 1;
    obj->f4 = read_bits(bs, 8);

    for (int i = 0; i < (int)obj->f3; i++) {
        uint32 u = read_bits(bs, 3);
        if (read_bits(bs, 1) != 0) {
            uint32 extra = read_bits(bs, 5);
            u |= extra << 3;
        }
        obj->arrA[i] = u;
        local_8 += helper_FUN_100f6edf(u);
    }

    if (local_8 > 0) {
        for (uint32 i = 0; i < local_8; i++) {
            obj->arrB[i] = read_bits(bs, 8);
        }
    }

    int ok = 1;
    if (obj->f4 < iVar1) {
        for (uint32 i = 0; i < local_8; i++) {
            if (obj->arrB[i] >= (uint32)iVar1) {
                ok = 0;
                break;
            }
        }
    } else {
        ok = 0;
    }

    if (!ok) {
        free_FUN_100f6cfa(obj);
        return NULL;
    }

    return obj;
}
```