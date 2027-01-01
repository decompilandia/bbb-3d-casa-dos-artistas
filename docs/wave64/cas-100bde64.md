# Relatório de função decompilada

## Nome provável (inferência)
`InicializarBuffersPorItem` / `AllocateItemBuffers` — função que aloca e preenche arrays de ponteiros/buffers para uma quantidade de itens associados ao objeto principal.

## Assinatura inferida
```c
void FUN_100bde64(void *obj);
```

## Parâmetros
- `param_1` / `obj`: ponteiro para a estrutura principal do objeto. A função reutiliza essa variável como contador de loop no código decompilado; no relatório abaixo isso é tratado como artefato de decompilação.

## Passo a passo
1. Guarda `obj` em `iVar3`.
2. Obtém `sub = obj->field_184`.
3. Obtém `divisor = obj->field_118`.
4. Obtém `count = obj->field_24`.
5. Chama o alocador virtual do objeto: `obj->vtable[0](obj, 1, count * 8)`.
6. Armazena o bloco alocado em `sub->field_38`.
7. Armazena `sub->field_38 + count` (em unidades de `int`) em `sub->field_3c`, formando dois arrays de `count` ponteiros/inteiros no mesmo bloco.
8. Se `count > 0`, percorre os itens:
   - `items = obj->field_c4`;
   - ponteiro inicial para cada item: `items + 0xc` (stride inferido de `0x54` bytes, pois avança `0x15` ints).
   - para cada item:
     - `a = item->field_0c`;
     - `b = item->field_30`;
     - `n = (b * a) / divisor`;
     - `m = (divisor + 4) * n`;
     - aloca bloco com `obj->vtable[0](obj, 1, m * 8)`;
     - avança o ponteiro de item em `0x15` ints;
     - ajusta o ponteiro alocado para `bloco + n` (em unidades de `int`);
     - armazena esse ponteiro em `sub->field_38[index]`;
     - incrementa `index`;
     - armazena `ponteiro_ajustado + m` em `sub->field_3c[index_anterior]`.

## Estruturas e offsets observados
### Objeto principal (`obj`)
| Offset | Uso observado |
|---|---|
| `+0x04` | Ponteiro para tabela de funções/vtable; a função chama a primeira entrada como alocador. |
| `+0x24` | Quantidade de itens (`count`). |
| `+0xc4` | Ponteiro para array/lista de itens. |
| `+0x118` | Divisor usado no cálculo `n = (b * a) / divisor`. |
| `+0x184` | Ponteiro para subestrutura que recebe os arrays alocados. |

### Subestrutura (`sub = obj->field_184`)
| Offset | Uso observado |
|---|---|
| `+0x38` | Ponteiro para array de ponteiros/buffers do primeiro conjunto. |
| `+0x3c` | Ponteiro para array de ponteiros/buffers do segundo conjunto. |

### Itens (`items = obj->field_c4`)
- Stride inferido: `0x54` bytes (`0x15` ints).
- Leitura inicia em `item + 0x0c`.
- Campo em `item + 0x0c`: usado como `a`.
- Campo em `item + 0x30`: usado como `b` (`piVar6[6]`).

## Chamadas importantes
- Alocador virtual:
  ```c
  (*(code *)**(undefined4 **)(obj + 4))(obj, 1, size)
  ```
  Chamado duas vezes:
  1. para alocar o array de `count` ponteiros pares (`count * 8` bytes);
  2. uma vez por item, para alocar bloco de tamanho `m * 8` bytes.

## Observações de inferência
- Os nomes de campos e estruturas são inferências; apenas os offsets são observados no código.
- A reutilização de `param_1` como contador é um artefato da decompilação; semanticamente deve ser um índice local.
- A divisão exata do bloco alocado por item em dois arrays (`n` e `m`) é inferida a partir da aritmética de ponteiros; o código original pode usar tipos de ponteiro diferentes, mas o comportamento observado é a separação em dois ponteiros.

## Pseudocódigo limpo
```c
void FUN_100bde64(void *obj)
{
    void *sub = *(void **)((char *)obj + 0x184);
    int divisor = *(int *)((char *)obj + 0x118);
    int count = *(int *)((char *)obj + 0x24);

    int *base = (int *)alloc_virtual(obj, 1, count * 8);
    *(int **)((char *)sub + 0x38) = base;
    *(int **)((char *)sub + 0x3c) = base + count;

    if (count > 0) {
        char *items = *(char **)((char *)obj + 0xc4);
        int index = 0;

        do {
            int *p = (int *)(items + index * 0x54 + 0x0c);

            int a = p[0];
            int b = p[6];
            int n = (b * a) / divisor;
            int m = (divisor + 4) * n;

            int *block = (int *)alloc_virtual(obj, 1, m * 8);
            int *first = block + n;

            *(int **)((char *)sub + 0x38)[index] = first;
            index++;
            *(int **)((char *)sub + 0x3c)[index - 1] = first + m;
        } while (index < count);
    }
}
```