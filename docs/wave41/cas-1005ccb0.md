# Relatório de tradução da função `FUN_1005ccb0`

## Nome provável (inferência)

`erase_por_chave` / `erase_key` — apaga todos os nós cuja chave corresponde a `param_2` em uma árvore binária de busca balanceada (provavelmente multiset/multimap), retornando a quantidade apagada.

## Parâmetros

- `this` (`param_1`): ponteiro para o contêiner/árvore.
- `param_2`: chave a ser apagada (ou valor usado para localizar o intervalo de nós equivalentes).

## Passo a passo

1. `piVar1 = FUN_1005e740(param_2)` localiza o limite superior do intervalo de chaves equivalentes a `param_2` (inferência).
2. `H = *(param_1 + 4)` obtém o nó-cabeçalho da árvore.
3. O primeiro laço percorre a árvore a partir da raiz para localizar o limite inferior (`piVar6`) da chave `param_2`, usando `FUN_1000320b(param_2)` como comparação (inferência).
4. O segundo laço conta a distância em ordem entre `piVar6` (limite inferior) e `piVar1` (limite superior), armazenando em `iVar2`/`local_8`.
5. Se o contêiner não estiver vazio, o limite inferior for o primeiro elemento (`H[0]`) e o limite superior for o fim (`H`), então toda a árvore é apagada:
   - percorre a espinha esquerda da raiz;
   - para cada nó, apaga a subárvore direita com `FUN_10059160`;
   - libera o nó com `FUN_1008cc5c`;
   - chama `FUN_1001f950(0)`;
   - redefine o cabeçalho para árvore vazia.
6. Caso contrário, apaga nó a nó o intervalo `[piVar6, piVar1)` usando `FUN_10059730` e atualiza contadores com `FUN_10058d30`.
7. Retorna a quantidade de nós apagados/contados.

## Globais e estruturas (offsets)

- `DAT_1012bde8`: nó sentinela/`nil` global.
- `param_1 + 4`: ponteiro para o nó-cabeçalho `H`.
- `param_1 + 0xc`: campo provavelmente tamanho/quantidade de elementos (inferência).
- Nó (array de 3 `int`):
  - `[0]`: filho esquerdo; no cabeçalho, elemento mais à esquerda.
  - `[1]`: pai; no cabeçalho, raiz da árvore.
  - `[2]`: filho direito; no cabeçalho, elemento mais à direita.
- Cabeçalho vazio:
  - `H[0] = H`
  - `H[1] = nil`
  - `H[2] = H`

## Chamadas importantes

- `FUN_1005e740(param_2)`: localiza nó limite superior (inferência).
- `FUN_1000320b(param_2)`: comparação de chave (inferência).
- `FUN_1005e380(...)`: mínimo da subárvore direita / sucessor (inferência).
- `FUN_10059160(...)`: apaga subárvore direita (inferência).
- `FUN_1001f950(0)`: operação auxiliar pós-remoção (inferência).
- `FUN_1008cc5c(...)`: liberação de nó (inferência).
- `FUN_10059730()`: remoção de nó atual (inferência; pode usar `this`/ECX não explícito no decompilado).
- `FUN_10058d30(&local_8, piVar6)`: atualização de contador/tamanho (inferência).

## Pseudocódigo limpo

```c
int erase_key(Container *this, Key param_2)
{
    Node *upper = find_upper_bound(param_2);          // FUN_1005e740
    Node *H = this->head;                            // *(param_1 + 4)
    Node *nil = NIL;                                 // DAT_1012bde8

    // Localiza limite inferior
    Node *lower = H;
    Node *prev = H;
    Node *cur = H->parent;                           // raiz
    if (cur != nil) {
        do {
            lower = cur;
            int cmp = compare_key(param_2);           // FUN_1000320b
            if (cmp < 0) {
                cur = lower->right;
                lower = prev;
            } else {
                cur = lower->left;
            }
            prev = lower;
        } while (cur != nil);
    }

    // Conta distância em ordem: lower -> upper
    int count = 0;
    Node *p = lower;
    while (p != upper) {
        count++;
        if (p->right == nil) {
            Node *parent = p->parent;
            if (p == parent->right) {
                do {
                    p = parent;
                    parent = p->parent;
                } while (p == parent->right);
            }
            if (p->right != parent) {
                p = parent;
            }
        } else {
            p = min_right_subtree(p->right);          // FUN_1005e380
            nil = NIL;
        }
    }
    local_8 = count;

    // Caso especial: apaga toda a árvore
    if (this->size != 0 && lower == H->left && upper == H) {
        Node *root = H->parent;
        if (root != nil) {
            do {
                erase_right_subtree(root->right);      // FUN_10059160
                Node *left = root->left;
                aux_notify(0);                        // FUN_1001f950
                free_node(root);                      // FUN_1008cc5c
                nil = NIL;
                root = left;
            } while (left != nil);
        }
        H->parent = nil;
        this->size = 0;
        H->left = H;
        H->right = H;
        return local_8;
    }

    // Apaga intervalo [lower, upper)
    while (lower != upper) {
        Node *current = lower;
        erase_node(current);                          // FUN_10059730
        update_counter(&local_8, current);            // FUN_10058d30
        lower = current;                              // conforme decompilado;
                                                      // avanço real ao sucessor é inferido
    }

    return count;
}
```