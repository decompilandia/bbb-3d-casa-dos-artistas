# Relatório de tradução — `FUN_100dfe2d`

## Nome provável (inferência)
`AtualizaValorAnimado` / `AtualizaOscilador` — função que recalcula um valor animado (offset `+0x34`) a partir de uma fase (`+0x56`), de um modo (`+0x74`) e de um fator de escala (`+0x58`), depois avança a fase e marca o objeto como “sujo”.

## Parâmetros
- `param_1`: ponteiro para uma estrutura/objeto (inferência). Todos os acessos são relativos a esse ponteiro.

## Campos/offsets usados (inferência)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x10` | `int*` | ponteiro para bloco associado; em `+0x20` desse bloco há byte de flags |
| `+0x20` (do bloco em `+0x10`) | `byte` | flags; bit `0x02` é ligado ao final |
| `+0x2c` | `short`/`int` ambíguo no decompilado | valor base/limite usado no clamp |
| `+0x34` | `int`/`uint` | resultado calculado pela função |
| `+0x56` | `signed byte` | fase atual; bit de sinal indica direção |
| `+0x57` | `signed byte` | incremento da fase |
| `+0x58` | `byte` | fator de escala do valor calculado |
| `+0x74` | `char` | modo de geração do valor base: `0`, `1`, `2` ou `3` |

## Global importante
- `DAT_10123910`: tabela de bytes com 32 entradas (inferência), indexada por `fase & 0x1f`. Usada nos modos `0` e `3`.

## Chamadas importantes
- Nenhuma chamada de função externa.
- Apenas acesso a memória, aritmética, clamp e atualização de flag.

## Passo a passo
1. Lê o modo em `+0x74` e a fase em `+0x56`.
2. Extrai o índice da fase: `indice = fase & 0x1f`.
3. Calcula um valor base conforme o modo:
   - modo `0` ou `3`: `valor = DAT_10123910[indice]`;
   - modo `1`: `valor = indice * 8`; se a fase for negativa, `valor = indice * -8 - 1`;
   - modo `2`: `valor = 0xff`.
4. Escala o valor: `escalado = (byte em +0x58 * valor) >> 6`.
5. Armazena temporariamente `escalado` em `+0x34`.
6. Aplica clamp conforme a direção:
   - se a fase for negativa: se `base - escalado < 0`, limita `escalado = base`; resultado final é `-escalado`;
   - se a fase for não negativa: se `escalado + base >= 0x41`, limita `escalado = 0x40 - base`; resultado final é `escalado`.
7. Grava o resultado final em `+0x34`.
8. Avança a fase: `novaFase = fase + incremento(+0x57)`.
9. Se `novaFase > 0x1f`, subtrai `0x40`, fazendo o wrap da fase.
10. Grava a nova fase em `+0x56`.
11. Marca o bloco associado (`*(obj+0x10)+0x20`) com bit `0x02`.

## Pseudocódigo limpo

```c
void AtualizaValorAnimado(void *obj)
{
    signed char fase = *(signed char *)((char *)obj + 0x56);
    unsigned char indice = fase & 0x1f;
    signed char modo = *(signed char *)((char *)obj + 0x74);

    int valorBase;

    switch (modo) {
        case 0:
        case 3:
            valorBase = DAT_10123910[indice];
            break;
        case 1:
            valorBase = indice * 8;
            if (fase < 0) {
                valorBase = indice * -8 - 1;
            }
            break;
        case 2:
            valorBase = 0xff;
            break;
        default:
            /* Comportamento não definido no decompilado; inferência: modo inválido não ocorre. */
            valorBase = 0;
            break;
    }

    int escalado = ((unsigned char)*(char *)((char *)obj + 0x58) * valorBase) >> 6;

    int base = *(int *)((char *)obj + 0x2c); /* tipo ambíguo: short no clamp, int nos demais acessos */

    if (fase < 0) {
        if (base - escalado < 0) {
            escalado = base;
        }
        escalado = -escalado;
    } else {
        if (escalado + base >= 0x41) {
            escalado = 0x40 - base;
        }
    }

    *(int *)((char *)obj + 0x34) = escalado;

    signed char novaFase = *(signed char *)((char *)obj + 0x57) + fase;
    *(signed char *)((char *)obj + 0x56) = novaFase;
    if (novaFase > 0x1f) {
        *(signed char *)((char *)obj + 0x56) = novaFase - 0x40;
    }

    unsigned char *flags = (unsigned char *)(*(int *)((char *)obj + 0x10) + 0x20);
    *flags |= 0x02;
}
```