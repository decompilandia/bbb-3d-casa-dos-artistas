# Relatório de reversão: `FUN_1007c4fe`

## Nome provável

`parse_cmdline` — rotina de análise de linha de comando no estilo CRT/MSVC (inferência).

## Parâmetros

- `param_1`: `byte *` — linha de comando de entrada.
- `param_2`: `undefined4 *` / `char **` — vetor de ponteiros de saída (`argv`); pode ser `NULL`.
- `param_3`: `byte *` / `char *` — buffer de saída para os argumentos normalizados; pode ser `NULL`.
- `param_4`: `int *` — contador de ponteiros de argumentos, incluindo o `NULL` final (inferência).
- `param_5`: `int *` — total de bytes necessários no buffer de saída, incluindo terminadores `NUL` (inferência).

## Globais / estruturas

- `DAT_1012f6e1`: tabela global indexada por byte. O bit `0x04` é usado para identificar byte inicial de caractere DBCS (lead byte) (inferência). Não há outras estruturas com offsets explícitos no trecho.

## Passo a passo

1. Inicializa `*param_5 = 0` e `*param_4 = 1`.
2. Se `param_2 != NULL`, define `param_2[0] = param_3` e avança o cursor de `argv`.
3. Trata o primeiro argumento:
   - Se começa com `"`, copia o conteúdo até a aspa final ou fim da string, tratando lead bytes DBCS, adiciona terminador `NUL` e pula a aspa final.
   - Caso contrário, copia até espaço, tabulação ou fim da string, trata lead bytes DBCS, substitui o delimitador por `NUL` e ajusta o ponteiro de leitura.
4. Percorre os argumentos restantes:
   - Ignora espaços e tabulações.
   - Registra o ponteiro do argumento em `argv`, se fornecido, e incrementa `*param_4`.
   - Processa sequências de barras invertidas e aspas:
     - Conta barras invertidas consecutivas.
     - Se houver aspas e a quantidade de barras for par, alterna o estado de aspas e trata aspas duplicadas.
     - Copia metade das barras invertidas.
     - Copia o caractere atual, exceto quando a aspa funciona como delimitador.
     - Trata lead bytes DBCS.
   - Finaliza o argumento com `NUL`.
5. Se `param_2 != NULL`, escreve `NULL` no final do vetor `argv`.
6. Incrementa `*param_4` para reservar o slot do terminador `NULL`.

## Chamadas importantes

Nenhuma chamada de função externa. A rotina usa apenas acesso à tabela global `DAT_1012f6e1`.

## Pseudocódigo limpo

```c
void FUN_1007c4fe(byte *param_1, char **param_2, char *param_3,
                   int *param_4, int *param_5)
{
    byte *pbVar4 = param_1;
    char *dst = param_3;
    char **argv_cursor = param_2;
    int in_quotes = 0; /* inferência */

    *param_5 = 0;
    *param_4 = 1;

    if (param_2 != NULL) {
        *param_2 = param_3;
        param_2++;
        argv_cursor = param_2;
    }

    if (*param_1 == '"') {
        while (1) {
            byte bVar1 = param_1[1];
            pbVar4 = param_1 + 1;
            if (bVar1 == '"' || bVar1 == 0)
                break;

            if ((DAT_1012f6e1[bVar1] & 4) != 0) { /* lead byte DBCS (inferência) */
                (*param_5)++;
                if (dst != NULL) {
                    *dst = bVar1;
                    dst++;
                }
                pbVar4 = param_1 + 2;
            }

            (*param_5)++;
            param_1 = pbVar4;
            if (dst != NULL) {
                *dst = *pbVar4;
                dst++;
            }
        }

        (*param_5)++;
        if (dst != NULL) {
            *dst = 0;
            dst++;
        }

        if (*pbVar4 == '"')
            pbVar4 = param_1 + 2;
    } else {
        do {
            (*param_5)++;
            if (dst != NULL) {
                *dst = *param_1;
                dst++;
            }

            byte bVar1 = *param_1;
            pbVar4 = param_1 + 1;

            if ((DAT_1012f6e1[bVar1] & 4) != 0) {
                (*param_5)++;
                if (dst != NULL) {
                    *dst = *pbVar4;
                    dst++;
                }
                pbVar4 = param_1 + 2;
            }

            if (bVar1 == ' ')
                break;
            if (bVar1 == 0) {
                pbVar4--;
                break;
            }

            param_1 = pbVar4;
        } while (bVar1 != '\t');

        if (bVar1 != 0 && dst != NULL)
            dst[-1] = 0;
    }

    while (*pbVar4 != 0) {
        while (*pbVar4 == ' ' || *pbVar4 == '\t')
            pbVar4++;

        if (*pbVar4 == 0)
            break;

        if (argv_cursor != NULL) {
            *argv_cursor = dst;
            argv_cursor++;
            param_2 = argv_cursor;
        }

        (*param_4)++;

        while (1) {
            int copy_char = 1;
            unsigned backslash_count = 0;

            while (*pbVar4 == '\\') {
                backslash_count++;
                pbVar4++;
            }

            if (*pbVar4 == '"') {
                byte *quote_cursor = pbVar4;

                if ((backslash_count & 1) == 0) {
                    if (!in_quotes || (quote_cursor = pbVar4 + 1, pbVar4[1] != '"')) {
                        copy_char = 0;
                        quote_cursor = pbVar4;
                    }
                    in_quotes = !in_quotes;
                    argv_cursor = param_2;
                }

                backslash_count >>= 1;
                pbVar4 = quote_cursor;
            }

            while (backslash_count != 0) {
                if (