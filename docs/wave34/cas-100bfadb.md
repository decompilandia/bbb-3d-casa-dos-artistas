# Relatório de decompilação — `FUN_100bfadb`

## Nome provável (inferência)

Rotina de **validação e atualização de estado de renderização/superfície** (possivelmente configuração de estágio de textura/blend). O nome original é desconhecido; a função parece preparar e aplicar parâmetros de render em uma estrutura associada.

## Assinatura

```c
void FUN_100bfadb(int *param_1);
```

- `param_1`: ponteiro para a estrutura principal do objeto/contexto.

## Parâmetros e campos usados

`param_1` é tratado como `int *`; os índices abaixo são em unidades de `int` (offset em bytes = índice × 4).

| Campo | Offset (bytes) | Uso |
|---|---:|---|
| `param_1[0]` | `+0x00` | Ponteiro para objeto com vtable; usado para reportar erros |
| `param_1[0x23]` | `+0x5C`? wait compute: 0x23*4=0x8C (140) | Ponteiro para tabela base de inteiros |
| `param_1[0x3f]` | `+0xFC` (252) | Valor copiado para `iVar2 + 0x28` |
| `param_1[0x49]` | `+0x124` (292) | Quantidade de itens na lista |
| `param_1[0x4a + i]` | `+0x128 + i*4` | Lista de ponteiros para itens |
| `param_1[0x5b]` | `+0x16C` (364) | Flag/limite inicial; `bVar8 = (param_1[0x5b] != 0)` |
| `param_1[0x5c]` | `+0x170` (368) | Limite final/índice associado |
| `param_1[0x5d]` | `+0x174` (372) | Valor de comparação/estado anterior |
| `param_1[0x5e]` | `+0x178` (376) | Novo valor a escrever |
| `param_1[0x66]` | `+0x198` (408) | Ponteiro para subestrutura `iVar2` |

Campos da subestrutura `iVar2 = param_1[0x66]`:

| Campo | Offset (bytes) | Uso |
|---|---:|---|
| `iVar2 + 0x04` | `+0x04` | Ponteiro de função/callback selecionado |
| `iVar2 + 0x08` | `+0x08` | Byte zerado ao final |
| `iVar2 + 0x0C` | `+0x0C` | Zerado ao final |
| `iVar2 + 0x10` | `+0x10` | Zerado ao final |
| `iVar2 + 0x14` | `+0x14` | Zerado ao final |
| `iVar2 + 0x18 + i*4` | `+0x18 + i*4` | Zerado para cada item no segundo loop |
| `iVar2 + 0x28` | `+0x28` | Recebe `param_1[0x3f]` |
| `iVar2 + 0x2C + idx*4` | `+0x2C + idx*4` | Endereço passado para `FUN_100bf072` |
| `iVar2 + 0x3C` | `+0x3C` | Recebe valor calculado no caso `bVar8` |

Campos dos itens apontados por `param_1[0x4a + i]`:

| Campo | Offset (bytes) | Uso |
|---|---:|---|
| `item + 0x04` | `+0x04` | Índice `iVar3` usado na tabela |
| `item + 0x14` | `+0x14` | Usado quando `!bVar8 && param_1[0x5d] == 0` |
| `item + 0x18` | `+0x18` | Usado quando `bVar8` |

## Passo a passo

1. Lê `iVar2 = param_1[0x66]`.
2. Define `bVar8 = (param_1[0x5b] != 0)`.
3. Valida parâmetros:
   - Se `bVar8`:
     - exige `param_1[0x5b] <= param_1[0x5c] <= 0x3F`;
     - exige `param_1[0x49] == 1`.
   - Caso contrário:
     - exige `param_1[0x5c] == 0`.
   - Se `param_1[0x5d] != 0`, exige `param_1[0x5e] == param_1[0x5d] - 1`.
   - Exige `param_1[0x5e] <= 0x0D`.
4. Se alguma validação falhar:
   - preenche o objeto apontado por `param_1[0]` nos offsets `+0x14`, `+0x18`, `+0x1C`, `+0x20`, `+0x24`;
   - chama o método virtual 0 desse objeto: `(**(code **)*param_1)(param_1)`.
5. Para cada item da lista (`param_1[0x49]` itens):
   - obtém `iVar3 = item[+0x04]`;
   - calcula base na tabela: `base = (int *)param_1[0x23] + iVar3 * 0x100`;
   - se `bVar8` e `base[0] < 0`, reporta erro `0x73` e chama método virtual 1 com `-1`;
   - para `k = param_1[0x5b]` até `param_1[0x5c]`:
     - lê `valor = base[k]`; se negativo, trata como `0`;
     - exige `valor == param_1[0x5d]`, senão reporta erro `0x73`;
     - escreve `base[k] = param_1[0x5e]`.
6. Seleciona callback em `iVar2 + 0x04`:
   - se `param_1[0x5d] == 0`:
     - `bVar8`: `FUN_100bff82`
     - senão: `FUN_100bfd1f`
   - senão:
     - `bVar8`: `FUN_100c0272`
     - senão: `FUN_100c01a0`
7. Segundo loop sobre os itens:
   - se `bVar8`:
     - `idx = item[+0x18]`;
     - chama `FUN_100bf072(param_1, 0, idx, &iVar2[0x2C + idx*4])`;
     - copia `iVar2[0x3C] = *(&iVar2[0x2C + idx*4])`.
   - senão, se `param_1[0x5d] == 0`:
     - `idx = item[+0x14]`;
     - chama `FUN_100bf072(param_1, 1, idx, &iVar2[0x2C + idx*4])`.
   - zera `iVar2[0x18 + i]`.
8. Finaliza `iVar2`:
   - `iVar2[+0x08] = 0` (byte);
   - `iVar2[+0x0C] = 0`;
   - `iVar2[+0x10] = 0`;
   - `iVar2[+0x14] = 0`;
   - `iVar2[+0x28] = param_1[0x3f]`.

## Chamadas importantes

- Método virtual 0 do objeto `*param_1`: reporta erro de validação com código `0x10`.
- Método virtual 1 do objeto `*param_1`: reporta erro de tabela com código `0x73`.
- `FUN_100bf072(param_1, modo, idx, destino)`: função auxiliar de cálculo/preenchimento; modo `0` ou `1`.
- Callbacks selecionáveis:
  - `FUN_100bff82`
  - `FUN_100bfd1f`
  - `FUN_100c0272`
  - `FUN_100c01a0`

## Pseudocódigo limpo

```c
void FUN_100bfadb(int *param_1)
{
    int *state = (int *)param_1[0x66];
    int hasFlag = (param_1[0x5b] != 0);
    int invalid = 0;

    /* Validação */
    if (hasFlag) {
        if (param_1[0x5c] < param_1[0x5b] || param_1[0x5c] > 0x3F)
            invalid = 1;
        if (param_1[0x49] != 1)
            invalid = 1;
    } else {
        if (param_1[0x5c] != 0)
            invalid = 1;
    }

    if (param_1[0x5d] != 0 && param_1[0x5e] != param_1[0x5d] - 1)
        invalid = 1;

    if (param_1[0x5e] > 0x0D)
        invalid = 1;

    if (invalid) {
        void *errObj = (void *)param_1[0];
        *(int *)((char *)errObj + 0x14) = 0x10;
        *(int *)((char *)errObj + 0x18) = param_1[0x5b];
        *(int *)((char *)errObj + 0x1C) = param_1[0x5c];
        *(int *)((char *)errObj + 0x20) = param_1[0x5d];
        *(int *)((char *)errObj + 0x24) = param_1[0x5e];
        ((void (*)(void *))*(void **)errObj)(param_1);
    }

    /* Atualização da tabela */
    for (int i = 0; i < param_1[0x49]; i++) {
        int *item = (int *)param_1[0x4A + i];
        int idx = item[1]; /* item + 0x04 */
        int *base = (int *)param_1[0x23] + idx * 0x100;

        if (hasFlag && base[0] < 0) {
            void *errObj = (void *)param_1[0];
            *(int *)((char *)errObj + 0x14) = 0x73;
            *(int *)((char *)errObj + 0x18) = idx;
            *(int *)((char *)errObj + 0x1C) = 0;
            ((void (*)(void *, int))*(void **)((char *)errObj + 4))(param_1, -1);
        }

        for (int k = param_1[0x5b]; k <= param_1[0x5c]; k++) {
            int current = base[k];
            if (current < 0)
                current = 0;

            if (current != param_1[0x5d]) {
                void *errObj = (void *)param_1[0];
                *(int *)((char *)errObj + 0x14) = 0x73;
                *(int *)((char *)errObj + 0x18) = idx;
                *(int *)((char *)errObj + 0x1C) = k;
                ((void (*)(void *, int))*(void **)((char *)errObj + 4))(param_1, -1);
            }

            base[k] = param_1[0x5e];
        }
    }

    /* Seleção do callback */
    if (param_1[0x5d] == 0) {
        if (hasFlag)
            *(void (**)(void))((char *)state + 0x04) = FUN_100bff82;
        else
            *(void (**)(void))((char *)state + 0x04) = FUN_100bfd1f;
    } else {
        if (hasFlag)
            *(void (**)(void))((char *)state + 0x04) = FUN_100c0272;
        else
            *(void (**)(void))((char *)state + 0x04) = FUN_100c01a0;
    }

    /* Segundo processamento */
    int *cursor = &param_1[0x4A];
    int *zeroCursor = (int *)((char *)state + 0x18);

    for (int i = 0; i < param_1[0x49]; i++) {
        int *item = (int *)*cursor;

        if (hasFlag) {
            int idx = item[6]; /* item + 0x18 */
            int *dest = (int *)((char *)state + 0x2C + idx * 4);
            FUN_100bf072(param_1, 0, idx, dest);
            *(int *)((char *)state + 0x3C) = *dest;
        } else if (param_1[0x5d] == 0) {
            int idx = item[5]; /* item + 0x14 */
            int *dest = (int *)((char *)state + 0x2C + idx * 4);
            FUN_100bf072(param_1, 1, idx, dest);
        }

        cursor++;
        *zeroCursor = 0;
        zeroCursor++;
    }

    /* Finalização */
    *(unsigned char *)((char *)state + 0x08) = 0;
    *(int *)((char *)state + 0x0C) = 0;
    *(int *)((char *)state + 0x10) = 0;
    *(int *)((char *)state + 0x14) = 0;
    *(int *)((char *)state + 0x28) = param_1[0x3f];
}
```