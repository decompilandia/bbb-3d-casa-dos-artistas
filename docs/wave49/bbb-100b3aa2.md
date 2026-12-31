# Relatório de tradução — `FUN_100b3aa2`

## Nome provável (inferência)
`FindLoaderByExtension` / `FindImporterIndexByFileExtension` — busca, entre itens registrados, o índice cujo filtro/extensão corresponde à extensão do arquivo informado.

## Assinatura observada
```c
int FUN_100b3aa2(char *param_1)
```

## Parâmetros e retorno
- `param_1`: ponteiro para string de caminho/nome de arquivo (inferência).
- Retorno `int`: índice do item correspondente, ou `-1` se não houver correspondência/válido.

## Visão geral
A função extrai a extensão de `param_1` (parte após o último `.`; se não houver ponto, usa a string inteira). Depois percorre uma lista de itens registrados. Para cada item, tenta primeiro uma verificação direta da extensão; se falhar, obtém uma string de filtros do item, tokeniza-a e compara cada token com a extensão. Ao encontrar correspondência, valida um campo em `+0x10` da estrutura associada ao item: se for zero, retorna `-1`; caso contrário, retorna o índice.

## Passo a passo
1. Se `param_1 == NULL`, retorna `-1`.
2. Procura o último `.` com `_strrchr(param_1, '.')`.
3. Define `pcVar5` como o caractere após o ponto; se não houver ponto, usa `param_1` inteiro como extensão.
4. Obtém a quantidade de itens com `FUN_100b3a34()`.
5. Para `iVar6 = 0` até quantidade-1:
   1. Chama `FUN_100b3a47(iVar6, pcVar5)` e testa o resultado com `FUN_100b33c3(...)`.
   2. Se o teste retornar `0`, vai para a validação final do item.
   3. Caso contrário, obtém a string de filtros do item via `FUN_100b3a71(iVar6)`.
   4. Calcula seu tamanho, aloca buffer com `_malloc`, zera com `_memset`.
   5. Obtém novamente a string e uma variante/derivado via `FUN_100b3a71(iVar6, tamanho)` (inferência: conversão/extração auxiliar).
   6. Copia para o buffer com `FUN_10076400`.
   7. Tokeniza o buffer usando `FUN_100cabf3(buffer, &DAT_100e39bc)` (comportamento semelhante a `strtok`, inferência).
   8. Para cada token:
      - compara com `pcVar5` usando `FUN_100b33c3(token, pcVar5)`;
      - se retornar `0`, libera o buffer com `FUN_10079cd3` e vai para a validação final;
      - senão, obtém próximo token com `FUN_100cabf3(NULL, &DAT_100e39bc)`.
   9. Libera o buffer e avança para o próximo item.
6. Se nenhum item corresponder, retorna `-1`.
7. Validação final (`LAB_100b3b7e`):
   - obtém estrutura do item com `FUN_100b3523(iVar6)`;
   - se `*(int *)(estrutura + 0x10) == 0`, retorna `-1`;
   - senão retorna `iVar6`.

## Globais e estruturas
- `DAT_100e39bc`: global usada como delimitador/separator na tokenização (inferência; valor exato não determinado pelo trecho).
- Estrutura retornada por `FUN_100b3523(index)`:
  - offset `+0x10`: campo inteiro usado como validade/habilitação do item (inferência; se zero, item inválido).
- `FUN_100b3a34()`: quantidade de itens registrados (inferência).
- `FUN_100b3a47(index, ext)`: verificação direta de suporte à extensão (inferência).
- `FUN_100b3a71(index)` / `FUN_100b3a71(index, tamanho)`: acesso a string/filtro do item; aridade variável observada, assinatura exata incerta (inferência/artefato de decompilação).
- `FUN_100b33c3(...)`: teste/comparação com retorno `0` indicando sucesso; chamada com 1 ou 2 argumentos observada, assinatura exata incerta (inferência).
- `FUN_10076400(dst, src)`: cópia/conversão de string para buffer (inferência).
- `FUN_100cabf3(str, delim)` / `FUN_100cabf3(NULL, delim)`: tokenização estilo `strtok` (inferência).
- `FUN_10079cd3(ptr)`: liberação de memória (inferência).

## Chamadas importantes
| Chamada | Papel inferido |
|---|---|
| `_strrchr` | localiza último `.` |
| `FUN_100b3a34` | quantidade de itens |
| `FUN_100b3a47` | teste direto de extensão |
| `FUN_100b33c3` | comparação/teste, `0` = sucesso |
| `FUN_100b3a71` | obtém filtro/string do item |
| `_strlen`, `_malloc`, `_memset` | manipulação de buffer |
| `FUN_10076400` | copia/converte string |
| `FUN_100cabf3` | tokenização |
| `FUN_10079cd3` | liberação de buffer |
| `FUN_100b3523` | obtém estrutura do item |

## Pseudocódigo limpo
```c
int FindLoaderByExtension(char *filename)
{
    if (filename == NULL) {
        return -1;
    }

    char *dot = strrchr(filename, '.');
    char *ext = (dot != NULL) ? dot + 1 : filename;

    int count = FUN_100b3a34();
    for (int i = 0; i < count; i++) {
        void *direct = FUN_100b3a47(i, ext);
        int ok = FUN_100b33c3(direct);

        if (ok == 0) {
            goto validate_item;
        }

        char *filter = (char *)FUN_100b3a71(i);
        size_t len = strlen(filter);

        void *buffer = malloc(len + 1);
        memset(buffer, 0, len + 1);

        filter = (char *)FUN_100b3a71(i);
        len = strlen(filter);

        void *converted = FUN_100b3a71(i, len); // inferência
        FUN_10076400(buffer, converted);

        char *token = (char *)FUN_100cabf3(buffer, &DAT_100e39bc);
        while (token != NULL) {
            int cmp = FUN_100b33c3(token, ext);
            if (cmp == 0) {
                FUN_10079cd3(buffer);
                goto validate_item;
            }
            token = (char *)FUN_100cabf3(NULL, &DAT_100e39bc);
        }

        FUN_10079cd3(buffer);
    }

    return -1;

validate_item:
    void *item = FUN_100b3523(i);
    if (*(int *)((char *)item + 0x10) == 0) {
        return -1;
    }
    return i;
}
```