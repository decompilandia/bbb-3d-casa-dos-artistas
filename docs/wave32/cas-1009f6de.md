# Relatório de análise — `FUN_1009f6de`

## Nome provável (inferência)
`ParseCommandLine` / rotina interna de divisão de linha de comando em argumentos, com cópia para buffer e contagem de tamanho. A função não chama outras funções; apenas lê a tabela global `DAT_1016a361`.

## Assinatura observada
```c
void FUN_1009f6de(byte *param_1, undefined4 *param_2, byte *param_3, int *param_4, int *param_5)
```

## Parâmetros
- `param_1`: ponteiro para a string de entrada, provavelmente a linha de comando.
- `param_2`: ponteiro para um array de ponteiros (`char **`/`argv`-like). Pode ser `NULL`; se não for, recebe os endereços dos tokens no buffer de saída.
- `param_3`: buffer de saída onde os tokens são copiados. Pode ser `NULL`, caso em que a função apenas conta tamanhos.
- `param_4`: ponteiro para inteiro que recebe uma contagem de slots/ponteiros, incluindo o terminador `NULL` final (inferência).
- `param_5`: ponteiro para inteiro que recebe o tamanho total ocupado no buffer de saída, incluindo terminadores (inferência).

## Comportamento geral
A função inicializa `*param_5 = 0` e `*param_4 = 1`. Se `param_2` for válido, armazena `param_3` como primeiro argumento e avança o ponteiro do array. Em seguida, trata o primeiro token de forma especial, depois processa os demais tokens, separando por espaços/tabulações fora de aspas, respeitando regras de aspas e barras invertidas. Ao final, se `param_2` for válido, grava um ponteiro `NULL` no array e incrementa `*param_4` mais uma vez.

## Passo a passo
1. Zera `*param_5` e define `*param_4 = 1`.
2. Se `param_2 != NULL`, grava `param_3` na primeira posição do array e avança `param_2`.
3. Se o primeiro caractere for `"`:
   - Copia o conteúdo até a próxima `"` ou byte nulo.
   - Usa a tabela global para tratar bytes iniciais de caracteres de dois bytes (DBCS), copiando dois bytes quando necessário.
   - Adiciona terminador nulo ao token.
   - Se houver aspa de fechamento, avança além dela.
4. Caso contrário, para o primeiro token não entre aspas:
   - Copia até espaço, tabulação ou byte nulo.
   - Trata bytes DBCS por meio da tabela global.
   - Adiciona terminador nulo ao token.
   - Se o fim for nulo, ajusta o ponteiro para apontar para o nulo; se for delimitador, sobrescreve o delimitador com nulo.
5. Para os tokens restantes:
   - Ignora espaços e tabulações.
   - Se chegar ao fim da string, encerra.
   - Se `param_2` for válido, grava o ponteiro atual do buffer como próximo argumento e avança o array.
   - Incrementa `*param_4`.
   - Processa o token com regras de aspas e barras invertidas:
     - Conta barras invertidas consecutivas.
     - Se uma aspa for precedida por número par de barras invertidas, ela alterna o modo “dentro de aspas”.
     - Barras invertidas são copiadas em quantidade reduzida quando associadas a aspas.
     - Fora de aspas, espaço ou tabulação encerra o token.
     - Trata bytes DBCS quando o buffer de saída existe.
   - Adiciona terminador nulo ao token.
6. Se `param_2` for válido, grava `NULL` ao final do array.
7. Incrementa `*param_4` uma última vez.

## Globais e estruturas
- `DAT_1016a361`: tabela global de bytes indexada pelo valor do caractere. O código testa `tabela[byte] & 4`. Inferência: o bit `0x04` indica byte inicial de caractere de dois bytes (DBCS/lead byte).
- Não há estruturas nomeadas visíveis no decompilado; o acesso é feito por aritmética de ponteiros sobre `param_1`, `param_2`, `param_3` e `pbVar4`.

## Chamadas importantes
- Nenhuma chamada de função explícita aparece no decompilado.
- A única dependência observada é a leitura da tabela global `DAT_1016a361`.

## Pseudocódigo limpo
```c
void ParseCommandLine(byte *cmd, void **argv, byte *outBuf,
                     int *slotCount, int *totalSize)
{
    *totalSize = 0;
    *slotCount = 1;

    if (argv != NULL) {
        *argv = outBuf;
        argv++;
    }

    byte *p = cmd;

    /* Primeiro token */
    if (*p == '"') {
        while (true) {
            byte c = p[1];
            byte *q = p + 1;

            if (c == '"' || c == 0)
                break;

            if ((DAT_1016a361[c] & 4) != 0) { /* lead byte DBCS (inferência) */
                if (outBuf != NULL) {
                    *outBuf = *q;
                    outBuf++;
                }
                (*totalSize)++;
                q = p + 2;
            }

            (*totalSize)++;
            p = q;

            if (outBuf != NULL) {
                *outBuf = *q;
                outBuf++;
            }
        }

        (*totalSize)++;
        if (outBuf != NULL) {
            *outBuf = 0;
            outBuf++;
        }

        if (*q == '"')
            q = p + 2;

        p = q;
    } else {
        do {
            (*totalSize)++;
            if (outBuf != NULL) {
                *outBuf = *p;
                outBuf++;
            }

            byte c = *p;
            byte *q = p + 1;

            if ((DAT_1016a361[c] & 4) != 0) { /* lead byte DBCS (inferência) */
                (*totalSize)++;
                if (outBuf != NULL) {
                    *outBuf = *q;
                    outBuf++;
                }
                q = p + 2;
            }

            if (c == ' ')
                break;
            if (c == 0) {
                q--; /* aponta para o terminador nulo */
                break;
            }

            p = q;
        } while (c != '\t');

        if (c == 0) {
            p = q;
        } else if (outBuf != NULL) {
            outBuf[-1] = 0;
        }
    }

    /* Tokens restantes */
    int inQuotes = 0;
    void **currentArgv = argv;

    while (*p != 0) {
        while (*p == ' ' || *p == '\t')
            p++;

        if (*p == 0)
            break;

        if (currentArgv != NULL) {
            *currentArgv = outBuf;
            currentArgv++;
            argv = currentArgv;
        }

        (*slotCount)++;

        while (true) {
            int copyCurrent = 1;
            unsigned int backslashes = 0;

            while (*p == '\\') {
                backslashes++;
                p++;
            }

            if (*p == '"') {
                byte *q = p;

                if ((backslashes & 1) == 0) {
                    if (!inQuotes || p[1] != '"') {
                        copyCurrent = 0;
                        q = p;
                    }
                    inQuotes = !inQuotes;
                    currentArgv = argv;
                }

                backslashes >>= 1;
                p = q;
            }

            while (backslashes != 0) {
                if (outBuf != NULL) {
                    *outBuf = '\\';
                    outBuf++;
                }
                (*totalSize)++;
                backslashes--;
            }

            byte c = *p;

            if (c == 0 || (!inQuotes && (c == ' ' || c == '\t')))
                break;

            if (copyCurrent) {
                if (outBuf == NULL) {
                    if ((DAT_1016a361[c] & 4) != 0) {
                        p++;
                        (*totalSize)++;
                    }
                } else {
                    if ((DAT_1016a361[c] & 4) != 0) {
                        *outBuf = c;
                        outBuf++;
                        p++;
                        (*totalSize)++;
                    }
                    *outBuf = *p;
                    outBuf++;
                }
                (*totalSize)++;
            }

            p++;
        }

        if (outBuf != NULL) {
            *outBuf = 0;
            outBuf++;
        }
        (*totalSize)++;
    }

    if (currentArgv != NULL)
        *currentArgv = NULL;

    (*slotCount)++;
}
```