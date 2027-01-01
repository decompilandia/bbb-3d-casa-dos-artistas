# Relatório de tradução — `FUN_1001ab8d`

## Nome provável (inferência)
Inserção/busca em árvore binária de busca (estilo `std::_Tree::insert` para `map`/`multimap`), retornando par `(iterador, inserido)` via `param_2`.

## Parâmetros
- `this` (`param_1`): contêiner/árvore.
- `param_2`: ponteiro para estrutura de saída com dois campos: iterador (`*param_2`) e flag de inserção (`*(param_2 + 1)`).
- `param_3`: ponteiro para a chave (`uint`).

## Passo a passo
1. Obtém o nó-cabeçalho da árvore em `param_1 + 4`.
2. Inicia a busca pela chave `*param_3` a partir da raiz (`cabeçalho[1]`), descendo à esquerda se a chave for menor e à direita caso contrário.
3. Ao final, `piVar3` é o último nó visitado e `bVar5` indica se o último passo foi para a esquerda.
4. Se `param_1 + 8 == 0` (inferência: modo de chaves únicas), verifica duplicatas:
   - Se o último passo foi à esquerda:
     - Se o nó pai for o primeiro/leftmost, insere diretamente.
     - Caso contrário, chama auxiliar provavelmente para obter o predecessor.
   - Se `*param_3 <= chave_do_nó`, considera chave já existente: retorna o nó existente com flag `0`.
5. Caso contrário, ou se não for modo único, chama `FUN_1001b5c3` para inserir/alocar/balancear o nó.
6. Preenche `param_2` com o iterador retornado e flag `1`.

## Globais/estruturas (offsets)
- `param_1 + 4`: ponteiro para nó-cabeçalho da árvore (inferência).
- `param_1 + 8`: flag de modo; `0` indica chaves únicas (inferência).
- Nó-cabeçalho:
  - offset `0`: nó mais à esquerda (inferência).
  - offset `1` (4 bytes): raiz (inferência).
  - offset `2` (8 bytes): nó mais à direita (inferência).
- Nó comum:
  - offset `0`: filho esquerdo.
  - offset `2` (8 bytes): filho direito.
  - offset `3` (12 bytes): chave (`uint`).
- `DAT_100facdc`: nó sentinela/nil global (inferência).

## Chamadas importantes
- `FUN_1001c2b8`: auxiliar provável para obter predecessor/decrementar iterador (inferência).
- `FUN_1001b5c3`: auxiliar provável de inserção/alocação/balanceamento; retorna iterador (inferência).

## Pseudocódigo limpo
```c
void inserir_ou_buscar(Container* self, Pair* out, uint* keyPtr) {
    uint key = *keyPtr;

    Node* header = self->header;          // self + 4
    Node* parent = header;
    Node* cur = header->root;            // header[1]
    bool wentLeft = true;

    while (cur != NIL) {                 // DAT_100facdc
        parent = cur;
        wentLeft = key < cur->key;
        cur = wentLeft ? cur->left : cur->right;
    }

    if (self->uniqueMode == 0) {         // self + 8
        if (wentLeft) {
            if (parent == header->leftmost) {
                goto insert;
            }
            parent = predecessor(parent); // FUN_1001c2b8 (inferência)
        }
        if (key <= parent->key) {
            out->iterator = parent;
            out->inserted = 0;
            return;
        }
    }

insert:
    Iterator* it = FUN_1001b5c3(&keyPtr, NIL, parent, keyPtr);
    out->iterator = *it;
    out->inserted = 1;
}
```