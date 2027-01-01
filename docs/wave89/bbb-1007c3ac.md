# Relatório de função decompilada

## Nome provável
`_setenvp` — inicialização do vetor de ambiente (`_environ`) da CRT (inferência).

## Assinatura provável
```c
void __cdecl _setenvp(void);
```

## Parâmetros
Nenhum.

## Retorno
`void`.

## Globais / estruturas envolvidas
- `DAT_1012f928`: indicador/estado usado antes da obtenção do bloco de ambiente; se for `0`, chama `FUN_100848b0` (inferência).
- `DAT_100fe738`: ponteiro para o bloco original de strings de ambiente, no formato de strings terminadas em `'\0'` e bloco terminado por string vazia (inferência: `_aenvptr`).
- `DAT_100fe828`: ponteiro para o array alocado de `char *`, representando o ambiente final (inferência: `_environ`).
- `DAT_1012f924`: flag marcada como `1` ao final, indicando inicialização concluída (inferência).
- Não há estrutura complexa identificada; apenas array de ponteiros para strings.

## Passo a passo
1. Se `DAT_1012f928 == 0`, chama `FUN_100848b0`, provavelmente para obter/preparar o bloco de ambiente (inferência).
2. Percorre `DAT_100fe738` contando as strings que não começam com `'='`.
3. Aloca um array de ponteiros com `(quantidade + 1) * 4` bytes e armazena em `DAT_100fe828`.
4. Se a alocação falhar, chama `__amsg_exit(9)`.
5. Percorre novamente o bloco original.
6. Para cada string que não começa com `'='`, aloca uma cópia com `strlen + 1` bytes.
7. Se a alocação da cópia falhar, chama `__amsg_exit(9)`.
8. Copia a string original para a cópia usando `FUN_10076d50`, provavelmente `strcpy` (inferência).
9. Avança o ponteiro do array de destino.
10. Libera o bloco original com `FUN_10079cd3`, provavelmente `free` (inferência).
11. Zera `DAT_100fe738`.
12. Escreve `NULL` no slot final do array, terminando a lista.
13. Define `DAT_1012f924 = 1`.

## Chamadas importantes
- `FUN_100848b0`: provável obtenção/preparação do bloco de ambiente (inferência).
- `_strlen`: cálculo do tamanho de cada string.
- `_malloc`: alocação do array de ponteiros e das cópias das strings.
- `__amsg_exit(9)`: erro fatal de alocação da CRT.
- `FUN_10076d50`: provável `strcpy` (inferência).
- `FUN_10079cd3`: provável `free` do bloco original (inferência).

## Pseudocódigo limpo
```c
void setenvp(void)
{
    char *bloco;
    char **ambiente;
    int quantidade = 0;
    size_t tamanho;

    if (DAT_1012f928 == 0) {
        FUN_100848b0();
    }

    for (bloco = DAT_100fe738; *bloco != '\0'; bloco += strlen(bloco) + 1) {
        if (*bloco != '=') {
            quantidade++;
        }
    }

    ambiente = malloc((quantidade + 1) * sizeof(char *));
    DAT_100fe828 = ambiente;
    if (ambiente == NULL) {
        __amsg_exit(9);
    }

    bloco = DAT_100fe738;
    while (*bloco != '\0') {
        tamanho = strlen(bloco);
        if (*bloco != '=') {
            *ambiente = malloc(tamanho + 1);
            if (*ambiente == NULL) {
                __amsg_exit(9);
            }
            FUN_10076d50(*ambiente, bloco); /* provável strcpy */
            ambiente++;
        }
        bloco += tamanho + 1;
    }

    FUN_10079cd3(DAT_100fe738); /* provável free */
    DAT_100fe738 = NULL;
    *ambiente = NULL;
    DAT_1012f924 = 1;
}
```