# Relatório de função decompilada

## Nome provável (inferência)
`ParseHttpStatusLine` / `ParseHttpResponseStatus` — extrai versão HTTP e código de status de uma linha de resposta HTTP.

## Assinatura observada
```c
undefined4 FUN_100d5cb6(
    int param_1,          // buffer de entrada
    int param_2,          // tamanho/limite do buffer
    undefined4 *param_3,  // saída: código/versão HTTP
    undefined4 *param_4   // saída: código de status numérico
);
```

## Parâmetros
- `param_1`: ponteiro para buffer contendo a linha de status/resposta.
- `param_2`: quantidade máxima de bytes a examinar no buffer.
- `param_3`: ponteiro de saída para o identificador da versão HTTP encontrada.
- `param_4`: ponteiro de saída para o código de status convertido para inteiro.

## Retorno
- `1` se a versão foi reconhecida e o segundo token foi convertido com sucesso.
- `0` em caso de falha.

## Passo a passo
1. Salva o ponteiro original do buffer em `iVar1`.
2. Procura, a partir do início, o primeiro caractere `'\0'` ou espaço `' '` dentro de `param_2` bytes.
3. Se não encontrar nenhum delimitador antes de `param_2`, retorna `0`.
4. Substitui o delimitador encontrado por `'\0'`, isolando o primeiro token.
5. Compara o primeiro token com até 3 strings apontadas pela tabela em `0x1011ebf8` até `0x1011ec04` (exclusivo), usando `FUN_100d1ce6` (inferência: comparação de strings).
6. Se houver correspondência, define `*param_3` a partir da tabela em `0x10103940 + índice * 4`.
7. Se o índice encontrado for menor que `3`, avança um byte para pular o espaço e localiza o fim do segundo token.
8. O segundo token termina em espaço, `'\0'` ou limite do buffer.
9. Se o segundo token estiver dentro do buffer, termina-o com `'\0'`, converte-o com `FUN_1009a91f` (inferência: `atoi`/`strtol`) e armazena em `*param_4`.
10. Retorna `1` em sucesso; caso contrário retorna `0`.

## Globais / estruturas / offsets
- `0x1011ebf8` a `0x1011ec04`: tabela de 3 ponteiros para strings (inferência: versões HTTP, ex.: `"HTTP/1.0"` e equivalentes).
- `0x10103940`: tabela de 3 valores `undefined4`, indexada por `índice * 4`, usada para preencher `*param_3`.
- `FUN_100d1ce6`: função de comparação de strings; retorno `0` indica igualdade (inferência).
- `FUN_1009a91f`: função de conversão de string para inteiro (inferência).

## Pseudocódigo limpo
```c
int ParseHttpStatusLine(char *buffer, int length,
                       unsigned int *outVersion, unsigned int *outStatusCode)
{
    char *original = buffer;
    int i = 0;

    if (length <= 0)
        return 0;

    while (i < length) {
        if (buffer[i] == '\0' || buffer[i] == ' ')
            break;
        i++;
    }

    if (i >= length)
        return 0;

    buffer[i] = '\0';

    int versionIndex = 0;
    char **versionTable = (char **)0x1011ebf8;

    while ((int)versionTable < 0x1011ec04) {
        if (FUN_100d1ce6(original, *versionTable) == 0) {
            *outVersion = *(unsigned int *)(0x10103940 + versionIndex * 4);
            break;
        }
        versionIndex++;
        versionTable++;
    }

    if (versionIndex < 3) {
        int start = i + 1;
        int end = start;

        if (start < length) {
            while (original[end] != '\0') {
                if (original[end] == ' ' || end + 1 >= length) {
                    /* no original: incremento ocorre antes da verificação de limite */
                    break;
                }
                end++;
            }

            if (end < length) {
                original[end] = '\0';
                *outStatusCode = FUN_1009a91f(original + start);
                return 1;
            }
        }
    }

    return 0;
}
```