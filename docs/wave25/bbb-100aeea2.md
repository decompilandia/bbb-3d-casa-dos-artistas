# Relatório de tradução — `FUN_100aeea2`

## Nome provável
`vorbis_book_init_decode` (inferência): inicializa a estrutura de decodificação de um codebook Vorbis a partir de um codebook estático.

## Assinatura
```c
undefined4 FUN_100aeea2(int *param_1, int *param_2);
```

## Parâmetros
- `param_1`: ponteiro de saída para a estrutura de codebook em tempo de execução (`codebook`), tamanho `0x2C` bytes.
- `param_2`: ponteiro de entrada para o codebook estático (`static_codebook`), com:
  - `param_2[0]` (`+0x00`): dimensão (`dim`);
  - `param_2[1]` (`+0x04`): número de entradas (`entries`);
  - `param_2[2]` (`+0x08`): ponteiro para `lengthlist` (comprimentos de codeword por entrada).

## Retorno
- `0` em sucesso.
- `0xFFFFFFFF` (`-1`) em falha de alocação, após limpeza de `param_1`.

## Visão geral
A função zera a estrutura de saída, conta quantas entradas têm comprimento positivo (`used_entries`), gera/ordena codewords, constrói tabelas auxiliares de decodificação e preenche a tabela de primeiro nível (`dec_firsttable`). Ela usa uma área temporária na pilha para mapear índices originais para posições ordenadas.

## Estrutura de `param_1` (offsets observados)
| Offset | Campo provável | Observação |
|---|---|---|
| `+0x00` | `dim` | copiado de `param_2[0]` |
| `+0x04` | `entries` | copiado de `param_2[1]` |
| `+0x08` | `used_entries` | quantidade de comprimentos positivos |
| `+0x0C` | não atribuído nesta função | permanece `0` após `memset`; possivelmente ponteiro para codebook estático, mas não confirmado |
| `+0x10` | `valuelist` | retorno de `FUN_100aeaf3` (inferência) |
| `+0x14` | `codelist` | codewords ordenados |
| `+0x18` | `dec_index` | mapeamento de posição ordenada para índice original (inferência) |
| `+0x1C` | `dec_codelengths` | comprimentos ordenados, em bytes |
| `+0x20` | `dec_firsttable` | tabela de primeiro nível |
| `+0x24` | `dec_firsttablen` | bits da tabela de primeiro nível, limitado entre `5` e `8` |
| `+0x28` | `dec_maxlength` | maior comprimento encontrado |

## Passo a passo
1. `memset(param_1, 0, 0x2C)`.
2. Lê `entries = param_2[1]`.
3. Conta entradas com `lengthlist[i] > 0`; resultado em `used`.
4. Define:
   - `param_1[0] = param_2[0]`
   - `param_1[1] = entries`
   - `param_1[2] = used`
5. Aloca `puVar5 = FUN_100ae91f(param_2[2], entries, used)`, provavelmente gerando codewords para entradas usadas (inferência).
6. Se `puVar5 == NULL`, chama `FUN_100aedc4(param_1)` e retorna `-1`.
7. Para cada entrada usada:
   - transforma o codeword com `FUN_100af7d0`;
   - armazena ponteiro para esse elemento em área temporária da pilha.
8. Ordena a área temporária com `FUN_100ca581(..., used, 4, LAB_100af24d)`.
9. Constrói `param_1[5]` (`codelist`) copiando os codewords para a ordem ordenada.
10. Libera `puVar5` com `FUN_10091bd9`.
11. `param_1[4] = FUN_100aeaf3(param_2, used, área_temporária)`, provável construção de `valuelist` (inferência).
12. Aloca `param_1[6]` com `used * 4` bytes.
13. Para cada entrada original com comprimento positivo:
    - escreve o índice original em `param_1[6][rank]`, onde `rank` vem da área temporária.
14. Aloca `param_1[7]` com `used` bytes.
15. Para cada entrada original com comprimento positivo:
    - escreve o comprimento original, como byte, em `param_1[7][rank]`.
16. Calcula `param_1[9] = FUN_100ae8d1(used) - 4`, limitando a `[5, 8]`.
17. `iVar11 = 1 << param_1[9]`.
18. Aloca `param_1[8]` com `iVar11 * 4` bytes, provavelmente zerada (inferência).
19. `param_1[10] = 0`.
20. Para cada entrada usada, em ordem ordenada:
    - atualiza `param_1[10]` com o maior comprimento;
    - se o comprimento couber na tabela de primeiro nível, preenche todas as extensões correspondentes com `índice + 1`.
21. Para cada slot da tabela de primeiro nível ainda vazio:
    - calcula prefixo de codeword;
    - determina faixa de entradas aplicáveis;
    - empacota índice inicial e quantidade em um valor com bit alto setado.
22. Retorna `0`.

## Chamadas importantes
- `FUN_100ae91f`: provável geração/alocação de codewords usados (inferência).
- `FUN_100af7d0`: provável normalização/bit-reversal de codeword (inferência).
- `FUN_100aedc4`: limpeza/liberação em erro (inferência).
- `FUN_10084310`: verificação/manipulação de pilha (inferência).
- `FUN_100ca581`: ordenação (`qsort`) com comparador `LAB_100af24d`.
- `LAB_100af24d`: comparador de ordenação de codewords (inferência).
- `FUN_10091ae1`: alocação de memória com informação de arquivo/linha.
- `FUN_10091bd9`: liberação de memória (inferência).
- `FUN_10091c33`: alocação, possivelmente zerada (inferência).
- `FUN_100aeaf3`: provável construção de `valuelist` (inferência).
- `FUN_100ae8d1`: provável `ilog` usado para calcular bits da tabela (inferência).

## Pseudocódigo limpo
```c
int vorbis_book_init_decode(codebook *out, static_codebook *in) {
    int entries;
    int used;
    int *codewords;
    int *tmp_map;   // área temporária na pilha
    int i, j;

    memset(out, 0, sizeof(*out));

    entries = in->entries;
    used = count_positive(in->lengthlist, entries);

    out->dim = in->dim;
    out->entries = entries;
    out->used_entries = used;

    codewords = alloc_codewords(in->lengthlist, entries, used);
    if (!codewords) {
        cleanup_codebook(out);
        return -1;
    }

    tmp_map = stack_alloc(used * sizeof(int));

    for (i = 0; i < used; i++) {
        codewords[i] = transform_codeword(codewords[i]);
        tmp_map[i] = &codewords[i];
    }

    qsort(tmp_map, used, sizeof(int *), compare_codewords);

    // codelist ordenado
    for (i = 0; i < used; i++) {
        int rank = tmp_map[i] - codewords; // posição original
        out->codelist[rank? ...] = ...;     // ver observação abaixo
    }
    // Na prática: out->codelist[rank] = codewords[i] após mapeamento reverso.

    free(codewords);

    out->valuelist = build_valuelist(in, used, tmp_map);

    out->dec_index = alloc(used * sizeof(int));
    out->dec_codelengths = alloc(used * sizeof(char));

    j = 0;
    for (i = 0; i < entries; i++) {
        if (in->lengthlist[i] > 0) {
            int rank = tmp_map[j++];
            out->dec_index[rank] = i;
            out->dec_codelengths[rank] = (char)in->lengthlist[i];
        }
    }

    out->dec_firsttablen = clamp(ilog(used) - 4, 5, 8);
    out->dec_firsttable = alloc((1 << out->dec_firsttablen) * sizeof(int));
    out->dec_maxlength = 0;

    for (i = 0; i < used; i++) {
        int len = out->dec_codelengths[i];
        if (out->dec_maxlength < len)
            out->dec_maxlength = len;

        if (len <= out->dec_firsttablen) {
            int code = out->codelist[i];
            int limit = 1 << (out->dec_firsttablen - len);
            for (j = 0; j < limit; j++) {
                int slot = (j << len) | code;
                out->dec_firsttable[transform_codeword(slot)] = i + 1;
            }
        }
    }

    {
        int lower = 0;
        int upper = 0;
        int table_size = 1 << out->dec_firsttablen;

        for (i = 0; i < table_size; i++) {
            int prefix = i << (32 - out->dec_firsttablen);
            int idx = transform_codeword(prefix);

            if (out->dec_firsttable[idx] == 0) {
                // avança lower
                int k = lower + 1;
                while (k < used && prefix >= out->codelist[k]) {
                    lower++;
                    k++;
                }

                // avança upper
                while (upper < used &&
                       prefix < (out->codelist[upper] & mask_firsttablen)) {
                    upper++;
                }

                int count = used - upper;
                if (lower > 0x7FFF) lower = 0x7FFF;
                if (count > 0x7FFF) count = 0x7FFF;

                out->dec_firsttable[idx] =
                    ((lower | 0xFFFF0000) << 15) | count;
            }
        }
    }

    return 0;
}
```

## Observações
- A área temporária da pilha é reutilizada para dois papéis: primeiro armazena ponteiros para codewords; depois armazena ranks/índices ordenados.
- `FUN_100af7d0` é tratado como transformação de codeword (inferência), provavelmente bit-reversal/normalização.
- O campo em `+0x0C` não é preenchido nesta função; se a estrutura for realmente `codebook`, esse campo seria o ponteiro para o codebook estático, mas isso não é confirmado pelo código fornecido.