# Relatório de função `FUN_1005cec0`

## Nome provável
Busca de nó por chave em árvore binária de busca (BST) associada a um objeto/contêiner (inferência).

## Assinatura observada
```c
void __thiscall FUN_1005cec0(int param_1, int *param_2, int *param_3)
```

- `param_1`: ponteiro `this` para o objeto que contém a árvore.
- `param_2`: ponteiro de saída para o nó encontrado, ou para o nó-cabeçalho se não houver correspondência exata.
- `param_3`: ponteiro para a chave de busca (`int`).

## Comportamento passo a passo
1. Obtém o nó-cabeçalho/raiz indireta em `*(param_1 + 4)`.
2. Inicializa o candidato `puVar4` com esse cabeçalho.
3. Se o filho direito do cabeçalho não for o sentinela global `DAT_1012bef4`, inicia a travessia a partir desse filho.
4. Em cada nó visitado:
   - Se `nó.chave < *param_3`, segue para o filho direito (`nó + 8`).
   - Caso contrário, registra o nó atual como candidato e segue para o filho esquerdo (`*nó`).
5. A travessia termina ao atingir o sentinela `DAT_1012bef4`.
6. Se o candidato não for o cabeçalho e sua chave for `<= *param_3`, retorna esse candidato em `*param_2`.
   - Como a travessia mantém candidatos com chave `>=` alvo, a condição `<=` equivale, na prática, a chave exatamente igual ao alvo (inferência).
7. Caso contrário, retorna o cabeçalho em `*param_2`, indicando ausência de nó com chave exatamente igual.

## Estruturas e offsets inferidos
- Objeto em `param_1`:
  - `+4`: ponteiro para nó-cabeçalho da árvore.
- Nó da árvore, campos de 4 bytes:
  - `+0`: filho esquerdo.
  - `+4`: campo não usado diretamente nesta função; pode ser pai/cor/metadado (inferência).
  - `+8`: filho direito.
  - `+12`: chave (`int`).
- `DAT_1012bef4`: nó sentinela global (`nil`), usado como terminador da árvore.

## Chamadas importantes
- Nenhuma chamada de função é feita por `FUN_1005cec0`.
- Apenas acesso a memória e comparações são realizados.

## Pseudocódigo limpo
```c
void FindNodeByKey(void *treeObj, Node **outNode, int *keyPtr)
{
    Node *header = *(Node **)((char *)treeObj + 4);
    Node *candidate = header;

    if (header->right != SENTINEL) {
        Node *cur = header->right;
        while (cur != SENTINEL) {
            if (cur->key < *keyPtr) {
                cur = cur->right;
            } else {
                candidate = cur;
                cur = cur->left;
            }
        }
    }

    if (candidate != header && candidate->key <= *keyPtr) {
        *outNode = candidate;
    } else {
        *outNode = header;
    }
}
```