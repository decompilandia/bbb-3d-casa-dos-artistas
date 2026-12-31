# Relatório de tradução — `FUN_100d9deb`

## Nome provável (inferência)
`ParseKeyValueEntries` / `ParseConfigStrings` — função que percorre uma lista de strings no formato `CHAVE=VALOR`, divide cada entrada, aloca um nó e insere em uma coleção/mapa passada como segundo parâmetro.

## Parâmetros
- `param_1` (`int *`): ponteiro para estrutura/lista de entradas de texto. Pode ser `NULL`.
- `param_2` (`undefined4`): coleção/destino onde os nós parseados são inseridos (tipo exato não determinado pelo decompilado).

## Estrutura inferida de `param_1`
- offset `+0`: `char **entries` — array de ponteiros para strings.
- offset `+4`: `int *flags` — array paralelo de inteiros; entrada processada apenas se `flags[i] != 0`.
- offset `+8`: `int count` — quantidade de entradas.

## Estrutura inferida do nó alocado (`0x14` bytes = 5 campos de 4 bytes)
- `[0]`: inicializado com `0`
- `[1]`: inicializado com `0`
- `[2]`: ponteiro para a chave (`char *`), após corte no `=`
- `[3]`: ponteiro para o valor (`char *`), logo após o `=`
- `[4]`: resultado de `FUN_100d1c30(valor)` (inferência: conversão/parse do valor textual)

## Passo a passo
1. Se `param_1 == NULL`, retorna `0`.
2. Obtém `count` em `param_1[2]`.
3. Para cada índice `i` de `0` até `count - 1`:
   - Verifica se `param_1[1][i] != 0`; se for zero, ignora a entrada.
   - Obtém a string `param_1[0][i]`.
   - Procura o primeiro caractere `=` ou o terminador `\0`.
   - Se encontrou `=`:
     - Substitui `=` por `\0`, separando chave e valor.
     - Aloca um nó de `0x14` bytes via `FUN_100d25e1`.
     - Se a alocação for bem-sucedida:
       - Zera os dois primeiros campos.
       - Guarda ponteiro da chave em `[2]`.
       - Guarda ponteiro do valor em `[3]`.
       - Chama `FUN_100d1c30(valor)` e guarda o resultado em `[4]`.
       - Insere o nó em `param_2` via `FUN_100d92bd`.
4. Retorna `1` (byte de sucesso), com `iVar3` contendo o último índice processado + 1.

## Chamadas importantes
- `FUN_100d25e1(0, 0x14, arquivo, linha)`: alocador de memória; inferência de allocator com rastreamento de arquivo/linha.
- `FUN_100d1c30(pcVar6 + 1)`: parser do valor textual; tipo de retorno não determinado, mas armazenado como `undefined4`.
- `FUN_100d92bd(param_2, puVar4)`: inserção do nó na coleção/estrutura de destino.

## Observações
- A função modifica a string original no local, substituindo `=` por `\0`.
- O retorno final é montado com `CONCAT31`, resultando efetivamente em `1` no caso de `param_1 != NULL`.
- Nomes exatos de funções, estruturas e tipos não podem ser confirmados apenas pelo decompilado; foram marcados como inferência.

## Pseudocódigo limpo

```c
uint ParseKeyValueEntries(EntryList *list, void *destination)
{
    if (list == NULL) {
        return 0;
    }

    int count = list->count;
    int i = 0;

    if (count > 0) {
        do {
            if (list->flags[i] != 0) {
                char *text = list->entries[i];
                char *p = text;

                while (*p != '\0' && *p != '=') {
                    p++;
                }

                if (*p == '=') {
                    *p = '\0'; /* separa chave e valor */

                    Node *node = Alloc(0, 0x14, "F:\\dev\\fmodsrc372win\\src\\fsound...", 0x2E9);
                    if (node != NULL) {
                        node->field0 = 0;
                        node->field1 = 0;
                        node->key = text;
                        node->value = p + 1;
                        node->parsedValue = ParseValue(p + 1);
                        InsertNode(destination, node);
                    }
                }
            }

            i++;
        } while (i < count);
    }

    return 1;
}
```