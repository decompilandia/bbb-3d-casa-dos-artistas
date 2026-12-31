# Relatório de tradução — `FUN_100bd5cf`

## Nome provável
`InicializaEstruturaComStrings` / inicializador de recurso com nome, parâmetros numéricos e lista de strings (inferência).  
A função parece preencher uma estrutura já alocada (`param_2`) com duas strings copiadas, valores numéricos, um contador e um vetor de strings.

## Assinatura observada
```c
void FUN_100bd5cf(
    int param_1,          // contexto/heap de alocação (inferência)
    int param_2,          // estrutura de destino (inferência)
    char *param_3,        // primeira string (nome/identificador?) (inferência)
    undefined4 param_4,   // valor numérico 1 (inferência: float/int)
    undefined4 param_5,   // valor numérico 2 (inferência: float/int)
    undefined1 param_6,   // byte de flags/opções (inferência)
    int param_7,          // quantidade de strings em param_9
    char *param_8,        // segunda string (nome/arquivo?) (inferência)
    int param_9           // ponteiro para vetor de char* (inferência)
);
```

## Comportamento passo a passo
1. Verifica se `param_1` e `param_2` são não nulos.
2. Calcula o tamanho de `param_3` com `_strlen`.
3. Aloca `tamanho + 1` bytes usando `FUN_100b1aa8(param_1, ...)`.
4. Copia `param_3` para a memória alocada usando `FUN_10099c40`.
5. Armazena o ponteiro resultante em `param_2 + 0xa0`.
6. Armazena `param_4` em `param_2 + 0xa4`.
7. Armazena `param_5` em `param_2 + 0xa8`.
8. Armazena `param_6` em `param_2 + 0xb4`.
9. Armazena `param_7` como byte em `param_2 + 0xb5`.
10. Calcula o tamanho de `param_8` com `_strlen`.
11. Aloca `tamanho + 1` bytes usando `FUN_100b1aa8`.
12. Copia `param_8` para a memória alocada.
13. Armazena o ponteiro resultante em `param_2 + 0xac`.
14. Aloca `(param_7 * 4) + 4` bytes para um vetor de ponteiros.
15. Armazena o ponteiro do vetor em `param_2 + 0xb0`.
16. Define o último elemento do vetor como `NULL` (`*(iVar3 + param_7 * 4) = 0`).
17. Se `param_7 > 0`, percorre os índices de `0` até `param_7 - 1`:
    - obtém a string em `param_9[i]`;
    - calcula seu tamanho;
    - aloca `tamanho + 1` bytes;
    - copia a string;
    - armazena o ponteiro em `vetor[i]`.
18. Define o bit `0x04` no byte em `param_2 + 0x09`.
19. Define o bit `0x80` no byte em `param_2 + 0xb8`.

## Estrutura/offsets observados em `param_2`
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x09` | byte | flags; recebe `|= 0x04` |
| `+0xa0` | ponteiro | cópia alocada de `param_3` |
| `+0xa4` | `undefined4` | recebe `param_4` |
| `+0xa8` | `undefined4` | recebe `param_5` |
| `+0xac` | ponteiro | cópia alocada de `param_8` |
| `+0xb0` | ponteiro | vetor alocado de `param_7 + 1` ponteiros para strings |
| `+0xb4` | byte | recebe `param_6` |
| `+0xb5` | byte | recebe `param_7` |
| `+0xb8` | byte | flags; recebe `|= 0x80` |

## Chamadas importantes
- `_strlen`: calcula comprimento das strings de entrada.
- `FUN_100b1aa8(param_1, tamanho)`: alocação de memória no contexto `param_1` (inferência).
- `FUN_10099c40(destino, origem, tamanho)`: cópia de memória, provável `memcpy` (inferência).

## Pseudocódigo limpo
```c
void FUN_100bd5cf(
    void *alloc_ctx,
    Objeto *obj,
    char *str1,
    uint32_t val1,
    uint32_t val2,
    uint8_t opt,
    int count,
    char *str2,
    char **str_array
) {
    if (alloc_ctx == NULL || obj == NULL) {
        return;
    }

    size_t len1 = strlen(str1);
    char *copy1 = alloc(alloc_ctx, len1 + 1);
    memcpy(copy1, str1, len1 + 1);
    obj->campo_a0 = copy1;

    obj->campo_a4 = val1;
    obj->campo_a8 = val2;
    obj->campo_b4 = opt;
    obj->campo_b5 = (uint8_t)count;

    size_t len2 = strlen(str2);
    char *copy2 = alloc(alloc_ctx, len2 + 1);
    memcpy(copy2, str2, len2 + 1);
    obj->campo_ac = copy2;

    char **vetor = alloc(alloc_ctx, count * sizeof(char *) + sizeof(char *));
    obj->campo_b0 = vetor;
    vetor[count] = NULL;

    for (int i = 0; i < count; i++) {
        size_t len = strlen(str_array[i]);
        char *copy = alloc(alloc_ctx, len + 1);
        memcpy(copy, str_array[i], len + 1);
        vetor[i] = copy;
    }

    obj->flags_09 |= 0x04;
    obj->flags_b8 |= 0x80;
}
```

## Observações
- `param_7` é usado tanto como contador quanto como byte armazenado em `+0xb5`.
- O vetor alocado possui `param_7 + 1` posições; a última é explicitamente `NULL`.
- Os nomes semânticos dos campos (`str1`, `str2`, `val1`, etc.) são inferências, pois o código decompilado não fornece nomes originais.