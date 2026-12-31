# Relatório de tradução — `FUN_100bf52c`

## Nome provável
`AtualizarEstadoDeAnimacao` (inferência), possivelmente rotina de atualização de ossos/juntas ou de estado de animação de um objeto 3D.

## Assinatura
```c
void FUN_100bf52c(int *param_1);
```

## Parâmetros
- `param_1`: ponteiro para objeto/estrutura principal (inferência: entidade/malha/modelo com dados de animação).

## Visão geral
A função valida um estado inicial do objeto; em caso de estado inválido, registra código de erro `0x7a` e chama uma rotina virtual/destrutora com `-1`. Em seguida, processa duas coleções associadas ao objeto: a primeira atualiza elementos via `FUN_100bf072` e zera campos correspondentes em uma estrutura auxiliar (`iVar1`); a segunda copia valores calculados para arrays da estrutura auxiliar e ajusta flags booleanas conforme propriedades dos elementos. Por fim, reinicializa campos de controle da estrutura auxiliar e copia um valor de configuração do objeto principal.

## Passo a passo
1. Guarda `piVar3 = param_1`.
2. Obtém `iVar1 = param_1[0x66]`, ponteiro/estrutura auxiliar de animação (inferência).
3. Verifica se os campos `param_1[0x5b]`, `param_1[0x5c]`, `param_1[0x5d]` e `param_1[0x5e]` estão nos valores esperados (`0`, `0x3f`, `0`, `0`).
4. Se algum estiver diferente, define `*(int*)(*param_1 + 0x14) = 0x7a` e chama `(**(code**)(*param_1 + 4))(param_1, -1)`.
5. Inicializa `local_c = 0`.
6. Se `param_1[0x49] > 0`, percorre `param_1[0x49]` elementos a partir de `param_1 + 0x4a`:
   - obtém `iVar4 = elemento->0x14`;
   - obtém `iVar2 = elemento->0x18`;
   - chama `FUN_100bf072(piVar3, 1, iVar4, iVar1 + 0x28 + iVar4 * 4)`;
   - chama `FUN_100bf072(piVar3, 0, iVar2, iVar1 + 0x38 + iVar2 * 4)`;
   - zera `*(iVar1 + 0x14 + local_c * 4)`;
   - avança ponteiros e contador.
7. Inicializa `iVar4 = 0`.
8. Se `piVar3[0x50] > 0`, percorre `piVar3[0x50]` elementos a partir de `piVar3 + 0x51`:
   - resolve `iVar2 = piVar3[piVar3[indice + 0x4a] + 0x4a]` (inferência: indireção por índice);
   - copia `*(iVar1 + 0x28 + iVar2->0x14 * 4)` para `iVar1 + 0x70 - 0x28 + iVar4 * 4` (equivalente a `puVar5[-10]`);
   - copia `*(iVar1 + 0x38 + iVar2->0x18 * 4)` para `iVar1 + 0x70 + iVar4 * 4`;
   - se `iVar2->0x30 == 0`, zera flags em `iVar1 + 0x98 + iVar4` e `iVar1 + 0xa2 + iVar4`;
   - caso contrário, define flag em `iVar1 + 0x98 + iVar4 = 1` e define flag em `iVar1 + 0xa2 + iVar4 = (iVar2->0x24 > 1)`;
   - avança ponteiros e contador.
9. Define `*(char*)(iVar1 + 8) = 0`.
10. Define `*(int*)(iVar1 + 0x10) = 0`.
11. Define `*(int*)(iVar1 + 0x0c) = 0`.
12. Define `*(int*)(iVar1 + 0x24) = piVar3[0x3f]`.
13. Retorna.

## Estruturas e offsets relevantes

### Objeto principal `param_1` / `piVar3` (`int *`)
| Offset em índices `int` | Offset em bytes | Uso |
|---|---:|---|
| `0x00` | `0x00` | Ponteiro usado para chamada virtual/erro (`*param_1`) |
| `0x3f` | `0xfc` | Valor copiado para `iVar1 + 0x24` |
| `0x49` | `0x124` | Quantidade de elementos da primeira coleção |
| `0x4a...` | `0x128...` | Array de ponteiros/índices para elementos da primeira coleção |
| `0x50` | `0x140` | Quantidade de elementos da segunda coleção |
| `0x51...` | `0x144...` | Array de índices usados na segunda coleção |
| `0x5b` | `0x16c` | Campo validado; esperado `0` |
| `0x5c` | `0x170` | Campo validado; esperado `0x3f` |
| `0x5d` | `0x174` | Campo validado; esperado `0` |
| `0x5e` | `0x178` | Campo validado; esperado `0` |
| `0x66` | `0x198` | Ponteiro para estrutura auxiliar `iVar1` |

### Estrutura auxiliar `iVar1`
| Offset em bytes | Tipo | Uso |
|---|---|---|
| `+0x08` | `char/bool` | Zerado ao final |
| `+0x0c` | `int` | Zerado ao final |
| `+0x10` | `int` | Zerado ao final |
| `+0x14 + i*4` | `int` | Zerado para cada elemento da primeira coleção |
| `+0x24` | `int` | Recebe `piVar3[0x3f]` |
| `+0x28 + i*4` | `int` | Array de destino/origem usado por `FUN_100bf072` e copiado na segunda coleção |
| `+0x38 + i*4` | `int` | Array de destino/origem usado por `FUN_100bf072` e copiado na segunda coleção |
| `+0x70 + i*4` | `int` | Array preenchido na segunda coleção |
| `+0x98 + i` | `char/bool` | Flag de estado por elemento |
| `+0xa2 + i` | `char/bool` | Flag de estado por elemento |

### Elemento referenciado por `iVar2`
| Offset em bytes | Tipo | Uso |
|---|---|---|
| `+0x14` | `int` | Índice usado em `iVar1 + 0x28` |
| `+0x18` | `int` | Índice usado em `iVar1 + 0x38` |
| `+0x24` | `int` | Comparado com `1` para definir flag |
| `+0x30` | `char` | Define se elemento está ativo/configurado |

## Chamadas importantes
- `FUN_100bf072(piVar3, modo, indice, destino)`: chamada duas vezes por elemento da primeira coleção; provavelmente atualiza, calcula ou copia dados de animação/transformação (inferência).
- Chamada virtual/destrutora `(**(code**)(*param_1 + 4))(param_1, 0xffffffff)`: executada apenas em estado inválido; provavelmente finalização/erro do objeto (inferência).
- Atribuição `*(int*)(*param_1 + 0x14) = 0x7a`: define código de erro/estado `122` (inferência).

## Pseudocódigo limpo
```c
void FUN_100bf52c(Object *obj)
{
    Object *p = obj;
    AuxAnim *aux = (AuxAnim *)obj->field_0x66; // inferência

    // validação de estado
    if (obj->field_0x5b != 0 ||
        obj->field_0x5c != 0x3f ||
        obj->field_0x5d != 0 ||
        obj->field_0x5e != 0) {
        *(int *)(*obj + 0x14) = 0x7a;
        ((void (*)(Object *, int))(*obj)[1])(obj, -1); // inferência: chamada virtual
    }

    // primeira coleção
    int count1 = obj->field_0x49;
    if (count1 > 0) {
        int *dstZero = &aux->field_0x14;
        Object **items = &obj->field_0x4a;

        for (int i = 0; i < count1; i++) {
            Element *el = *items;
            int idxA = el->field_0x14;
            int idxB = el->field_0x18;

            FUN_100bf072(p, 1, idxA, &aux->array_0x28[idxA]);
            FUN_100bf072(p, 0, idxB, &aux->array_0x38[idxB]);

            *dstZero = 0;

            items++;
            dstZero++;
        }
    }

    // segunda coleção
    int count2 = p->field_0x50;
    if (count2 > 0) {
        int *indices = &p->field_0x51;
        int *out = &aux->array_0x70;

        for (int i = 0; i < count2; i++) {
            int idx = *indices;
            Element *el = p->field_0x4a[idx]; // inferência de indireção

            out[-10] = aux->array_0x28[el->field_0x14];
            *out = aux->array_0x38[el->field_0x18];

            if (el->field_0x30 == 0) {
                aux->flags_0x98[i] = 0;
                aux->flags_0xa2[i] = 0;
            } else {
                aux->flags_0x98[i] = 1;
                aux->flags_0xa2[i] = (el->field_0x24 > 1);
            }

            indices++;
            out++;
        }
    }

    aux->field_0x08 = 0;
    aux->field_0x10 = 0;
    aux->field_0x0c = 0;
    aux->field_0x24 = p->field_0x3f;
}
```