# Relatório de tradução da função `FUN_100ae91f`

## Nome provável (inferência)

`build_canonical_codewords` / `make_codewords` — rotina de construção de palavras-código canônicas de Huffman a partir de um vetor de comprimentos de código. O caminho de fonte embutido (`ogg_vorbis/...`) sugere uso em codebook Vorbis.

## Assinatura provável (inferência)

```c
uint32_t *build_canonical_codewords(int *lengths, int count, int compact);
```

Observação: o decompilador declara `param_2` como `int *`, mas o código o usa como inteiro/contador. A interpretação como `int count` é inferência.

## Parâmetros

- `param_1` (`int *lengths`): vetor de comprimentos de código, um por símbolo.
- `param_2` (`int count`): quantidade de símbolos/entradas em `lengths`.
- `param_3` (`int compact`): modo de saída.
  - `0`: reserva uma posição de saída por símbolo de entrada; símbolos com comprimento `<= 0` pulam a atribuição, mas avançam o ponteiro de saída.
  - `!= 0`: saída compactada, contendo apenas símbolos com comprimento `> 0`; `param_3` também define o tamanho alocado da saída.

## Retorno

- Ponteiro para vetor `uint32_t` com as palavras-código.
- `NULL` em caso de erro de capacidade/overflow (mais códigos do que o permitido para um dado comprimento).

## Passo a passo

1. Calcula o tamanho de saída:
   - se `param_3 == 0`, usa `(int)param_2`;
   - caso contrário, usa `param_3`.
2. Aloca o vetor de saída com `FUN_10091ae1`, usando tamanho `n * 4`.
3. Zera o array local `local_98[33]`, usado como estado de contagem/propagação dos códigos canônicos.
4. Primeira passagem: para cada comprimento `L = lengths[i]`:
   - se `L <= 0`:
     - se `compact == 0`, avança o ponteiro de saída, reservando posição;
   - se `L > 0`:
     - obtém `code = local_98[L]`;
     - verifica overflow: se `L < 32` e `(code >> L) != 0`, chama `FUN_10091bd9` e retorna `NULL`;
     - armazena `code` na posição atual de saída;
     - propaga/atualiza o estado canônico:
       - percorre de `L` para baixo;
       - se o contador atual for ímpar, aplica carry:
         - se índice `== 1`, incrementa `local_98[1]`;
         - caso contrário, dobra o valor do índice anterior (inferência: `local_98[k] = local_98[k-1] << 1`);
       - se for par, incrementa o contador atual e continua para o índice anterior;
     - incrementa `L`;
     - avança o ponteiro de saída;
     - se `L < 33`, propaga para comprimentos maiores enquanto `local_98[L] >> 1 == code_anterior`.
5. Segunda passagem: para cada símbolo:
   - lê o comprimento `L`;
   - lê o valor armazenado;
   - reverte os `L` bits menos significativos;
   - se `compact == 0` ou `L != 0`, armazena o valor revertido e avança a saída.
6. Retorna o vetor alocado.

## Globais / estruturas / offsets

- Não há acesso aparente a globais nomeadas além da string literal de caminho/fonte:
  - `s_C__dev_fmod360src_ogg_vorbis_vor_100f5b00`
- Array local:
  - `local_98[33]` (`uint32_t`), tamanho `0x84` bytes, zerado com `_memset(local_98, 0, 0x84)`.
- A expressão `&stack0xffffff64 + iVar8 * 4` é um alias de decompilação para acesso ao array local/elemento anterior; a interpretação exata do offset não é confirmada (inferência).
- Offsets relevantes no código:
  - `0x4c`: linha/fonte passada ao alocador.
  - `0x5c`: linha/fonte passada à rotina de erro/liberação.
  - `0x84`: tamanho em bytes de `local_98`.
  - `0x20` / `0x21`: limites de comprimento de código (32 e 33).

## Chamadas importantes

- `FUN_10091ae1(0, tamanho, caminho_fonte, 0x4c)`:
  - provável alocador de memória com rastreamento de arquivo/linha (inferência).
- `FUN_10091bd9(0, puVar4, caminho_fonte, 0x5c)`:
  - chamada em caso de overflow; provável liberação de memória ou registro de erro (inferência).
- `_memset(local_98, 0, 0x84)`:
  - zera o estado local.

## Pseudocódigo limpo

```c
uint32_t *build_canonical_codewords(int *lengths, int count, int compact)
{
    int out_count = compact ? compact : count;
    uint32_t *out = alloc(0, out_count * sizeof(uint32_t),
                           "C:/dev/fmod360src/ogg_vorbis/...", 0x4c);

    uint32_t cnt[33] = { 0 };
    uint32_t *p = out;

    for (int i = 0; i < count; i++) {
        int L = lengths[i];

        if (L <= 0) {
            if (!compact) {
                p++;
            }
            continue;
        }

        uint32_t code = cnt[L];

        /* overflow: mais códigos do que 2^L para este comprimento */
        if (L < 0x20 && (code >> L) != 0) {
            FUN_10091bd9(0, out, "C:/dev/fmod360src/ogg_vorbis/...", 0x5c);
            return NULL;
        }

        *p = code;

        /* propagação do carry canônico */
        int k = L;
        uint32_t *q = &cnt[L];
        while (k > 0) {
            if (*q & 1) {
                if (k == 1) {
                    cnt[1]++;
                } else {
                    cnt[k] = cnt[k - 1] << 1; /* inferência */
                }
                break;
            }
            k--;
            (*q)++;
            q--;
        }

        L++;
        p++;

        if (L < 0x21) {
            q = &cnt[L];
            uint32_t previous = code;
            while (L < 0x21) {
                uint32_t current = *q;
                if ((current >> 1) != previous) {
                    break;
                }
                *q = q[-1] << 1;
                L++;
                q++;
                previous = current;
            }
        }
    }

    /* segunda passagem: reversão de bits */
    int *lenp = lengths;
    uint32_t *op = out;
    int remaining = count;

    while (remaining-- > 0) {
        int L = *lenp++;
        uint32_t value = *op;
        uint32_t reversed = 0;

        for (int b = 0; b < L; b++) {
            reversed = (reversed << 1) | ((value >> b) & 1);
        }

        if (!compact || L != 0) {
            *op++ = reversed;
        }
    }

    return out;
}
```