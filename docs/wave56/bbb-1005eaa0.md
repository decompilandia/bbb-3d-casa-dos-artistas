# Relatório de função decompilada

## Nome provável
`FUN_1005eaa0` — provável **copiador de estrutura com vetor embutido** / construtor de cópia de objeto (inferência), dada a cópia campo a campo seguida de alocação e cópia de um bloco dinâmico.

## Assinatura
```c
void FUN_1005eaa0(undefined4 *param_1, undefined4 *param_2)
```

- `param_1`: ponteiro para a estrutura de destino.
- `param_2`: ponteiro para a estrutura de origem.

## Passo a passo
1. Verifica se `param_1` não é nulo.
2. Copia os seis primeiros campos (`param_1[0..5]`) de `param_2`.
3. Copia o byte no offset `24` (`param_1 + 6`).
4. Calcula a quantidade de elementos do vetor interno a partir de `param_2[7]` e `param_2[8]`:
   - se `param_2[7] == 0`, tamanho = `0`;
   - caso contrário, tamanho = `(param_2[8] - param_2[7]) >> 2`.
5. Se o tamanho calculado for negativo, ajusta para `0`.
6. Aloca `tamanho * 4` bytes com `operator_new`.
7. Armazena o ponteiro alocado em `param_1[7]`.
8. Copia elemento por elemento do intervalo `[param_2[7], param_2[8])` para a nova alocação.
9. Define `param_1[8]` e `param_1[9]` para o fim da região copiada.
10. Restaura a lista de exceções e retorna.

## Globais / estruturas (offsets inferidos)
Estrutura apontada por `param_1`/`param_2`, com campos de 4 bytes, exceto o campo no offset 24:

| Offset | Campo | Tipo inferido | Observação |
|---:|---|---|---|
| `+0` | `[0]` | `undefined4` | copiado diretamente |
| `+4` | `[1]` | `undefined4` | copiado diretamente |
| `+8` | `[2]` | `undefined4` | copiado diretamente |
| `+12` | `[3]` | `undefined4` | copiado diretamente |
| `+16` | `[4]` | `undefined4` | copiado diretamente |
| `+20` | `[5]` | `undefined4` | copiado diretamente |
| `+24` | `[6]` | byte (`undefined1`) | copiado como byte |
| `+28` | `[7]` | ponteiro | início do vetor interno |
| `+32` | `[8]` | ponteiro | fim usado para tamanho/cópia |
| `+36` | `[9]` | ponteiro | fim/capacidade após cópia |

Observação: a semântica exata dos campos `[0..5]` e do byte em `+24` não é determinável apenas pelo decompilado (inferência).

## Chamadas importantes
- `operator_new`: aloca memória para o vetor interno copiado.
- Manipulação de `ExceptionList`: boilerplate de tratamento de exceções do compilador; não altera a lógica principal observável.

## Pseudocódigo limpo
```c
void FUN_1005eaa0(undefined4 *dst, undefined4 *src)
{
    if (dst == NULL) {
        return;
    }

    dst[0] = src[0];
    dst[1] = src[1];
    dst[2] = src[2];
    dst[3] = src[3];
    dst[4] = src[4];
    dst[5] = src[5];

    ((unsigned char *)dst)[24] = ((unsigned char *)src)[24];

    int count;
    if (src[7] == 0) {
        count = 0;
    } else {
        count = (int)((src[8] - src[7]) >> 2);
    }

    if (count < 0) {
        count = 0;
    }

    undefined4 *newData = (undefined4 *)operator_new(count * sizeof(undefined4));
    dst[7] = newData;

    undefined4 *srcIt = (undefined4 *)src[7];
    undefined4 *srcEnd = (undefined4 *)src[8];

    for (; srcIt != srcEnd; ++srcIt) {
        if (newData != NULL) {
            *newData = *srcIt;
        }
        ++newData;
    }

    dst[8] = newData;
    dst[9] = newData;
}
```