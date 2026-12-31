# Relatório de decompilação — `FUN_100bea2f`

## Nome provável (inferência)
Rotina de **validação e cópia/compactação de dados por item** (possivelmente preparação de dados de animação, skinning ou buffers derivados). O nome exato não pode ser determinado apenas pelo decompilado.

## Assinatura observada
```c
uint FUN_100bea2f(int param_1)  // param_1 = ponteiro para objeto/estrutura principal (inferência)
```

## Parâmetros
- `param_1`: ponteiro para estrutura principal do objeto. É tratado como `this`/objeto contendo contadores, ponteiros para arrays e subestrutura.

## Comportamento passo a passo
1. Lê um byte em `param_1 + 0xC8` (`200`). Se for zero, retorna `0` (falso).
2. Lê `param_1 + 0x8C`. Se for zero, retorna `0`.
3. Obtém subestrutura em `param_1 + 0x188`.
4. Se o buffer em `sub + 0x70` for nulo, aloca `count * 0x18` bytes via chamada indireta pela vtable em `param_1 + 0x04`, com argumentos `(param_1, 1, count * 0x18)`.
5. Inicializa ponteiro de destino com `sub + 0x70`.
6. Lê contador em `param_1 + 0x24`.
7. Lê array de itens em `param_1 + 0xC4`.
8. Se houver itens, avança o ponteiro de itens em `0x4C` bytes para acessar um campo ponteiro dentro de cada item.
9. Para cada item:
   - Lê ponteiro `p` no campo `item + 0x4C`.
   - Valida `p` e vários campos `short` em `p`: offsets `0`, `2`, `16`, `32`, `0x12` e `4` devem ser diferentes de zero.
   - Calcula `src = *(param_1 + 0x8C) + index * 0x100`.
   - Exige que o primeiro `int` de `src` seja `>= 0`.
   - Copia 5 `int`s de `src + 1` até `src + 5` para `dest + 1` até `dest + 5`.
   - Se algum valor copiado for diferente de zero, marca flag de retorno como `1`.
   - Avança destino em `0x18` bytes, índice em 1, offset de origem em `0x100` bytes e ponteiro de item em `0x54` bytes.
10. Retorna a flag (`0` ou `1`) no byte baixo do resultado.

## Estruturas e offsets observados

### Objeto principal (`param_1`)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x04` | `undefined4 **` | vtable/ponteiro de métodos; primeiro método usado como alocador/chamada indireta |
| `+0x24` | `int` | quantidade de itens/registros |
| `+0x8C` | `int *` / ponteiro | base do array de origem, stride `0x100` bytes |
| `+0xC4` | `undefined4 **` | base do array de itens, stride `0x54` bytes |
| `+0xC8` | `char` | flag de habilitação/validade; se zero, função retorna falso |
| `+0x188` | ponteiro | subestrutura que contém buffer |

### Subestrutura (`*(param_1 + 0x188)`)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x70` | `undefined4 *` | buffer alocado de `count * 0x18` bytes |

### Item do array em `+0xC4`
| Offset relativo ao item | Tipo observado | Uso |
|---|---:|---|
| `+0x4C` | ponteiro | estrutura validada antes da cópia |

### Estrutura apontada por `item + 0x4C`
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x00` | `short` | deve ser != 0 |
| `+0x02` | `short` | deve ser != 0 |
| `+0x04` | `short` | deve ser != 0 |
| `+0x10` | `short` | lido via `in_EAX[4]`, deve ser != 0 |
| `+0x12` | `short` | deve ser != 0 |
| `+0x20` | `short` | lido via `in_EAX[8]`, deve ser != 0 |

### Registro de origem em `*(param_1 + 0x8C)`
| Offset relativo ao registro | Tipo observado | Uso |
|---|---:|---|
| `+0x00` | `int` | status; deve ser `>= 0` |
| `+0x04` a `+0x14` | 5 `int`s | copiados para o buffer de destino |

### Registro de destino em `sub + 0x70`
| Offset relativo ao registro | Tipo observado | Uso |
|---|---:|---|
| `+0x00` | `int` | não alterado nesta função |
| `+0x04` a `+0x14` | 5 `int`s | recebem cópia da origem |

## Chamadas importantes
- Chamada indireta via `*(param_1 + 0x04)`:
  - Assinatura observada: `func(param_1, 1, count * 0x18)`.
  - Uso: alocação/criação do buffer em `sub + 0x70` quando ainda nulo.
  - Nome real não identificável pelo decompilado (inferência: alocador ou factory).

## Pseudocódigo limpo

```c
uint FUN_100bea2f(Obj *obj)
{
    char *enabled = (char *)(obj + 0xC8);
    Sub *sub = *(Sub **)(obj + 0x188);

    if (*enabled == 0 || *(int *)(obj + 0x8C) == 0)
        return 0;

    int count = *(int *)(obj + 0x24);

    if (sub->buf == NULL) {
        sub->buf = obj->vtable->alloc_or_create(obj, 1, count * 0x18);
    }

    int *dest = sub->buf;
    Item *items = *(Item **)(obj + 0xC4);

    int flag = 0;
    int srcOffset = 0;

    if (count > 0) {
        items = (Item *)((char *)items + 0x4C);

        for (int i = 0; i < count; i++) {
            Validated *p = *(Validated **)items;

            if (p == NULL ||
                *(short *)p == 0 ||
                *(short *)((char *)p + 2) == 0 ||
                *(short *)((char *)p + 0x10) == 0 ||
                *(short *)((char *)p + 0x20) == 0 ||
                *(short *)((char *)p + 0x12) == 0 ||
                *(short *)((char *)p + 4) == 0) {
                return 0;
            }

            int *src = (int *)(*(int *)(obj + 0x8C) + srcOffset);

            if (*src < 0)
                return 0;

            int *srcCursor = src;
            int diff = (int)dest - (int)src;

            for (int k = 0; k < 5; k++) {
                srcCursor++;
                *(int *)(diff + (int)srcCursor) = *srcCursor;
                if (*srcCursor != 0)
                    flag = 1;
            }

            dest = (int *)((char *)dest + 0x18);
            srcOffset += 0x100;
            items = (Item *)((char *)items + 0x54);
        }
    }

    return (uint)flag;
}
```

## Observações
- O retorno é efetivamente booleano, embora o decompilado preserve bits altos de ponteiros por artefato de compilação/decompilação.
- A função falha cedo (`return 0`) se qualquer item for inválido.
- A flag final indica se houve ao menos um valor não zero entre os 5 `int`s copiados de cada registro válido.