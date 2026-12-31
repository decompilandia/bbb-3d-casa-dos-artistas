# Relatório de tradução — `FUN_10010fca`

## Nome provável
`RBTree::Erase` / remoção de nó em árvore rubro-negra (inferência).

## Assinatura provável
```c
// this = ECX (objeto árvore), inferência
void Erase(Node** outRemoved, Node* nodeToRemove);
```
- `outRemoved` (`EBP+8`): ponteiro para ponteiro; ao final recebe `nodeToRemove`.
- `nodeToRemove` (`EBP+12`): nó a remover.
- `this` (`ECX`, salvo em `EBP-0x10`): objeto árvore (inferência).

## Passo a passo
1. Inicializa estruturas e obtém o nó sentinela `NIL = DAT_100faa0c`.
2. Escolhe o nó substituto:
   - Se o nó não tem filho esquerdo, usa o filho direito.
   - Se tem ambos os filhos, busca o sucessor (mínimo da subárvore direita) e usa o filho direito desse sucessor.
3. Se houver sucessor, reorganiza ponteiros para que o sucessor ocupe a posição do nó removido e troca cores.
4. Se não houver sucessor, liga diretamente o substituto ao pai do nó removido.
5. Atualiza raiz, mínimo e máximo do cabeçalho da árvore quando necessário.
6. Decrementa o contador de nós em `tree + 0x0C`.
7. Se o nó removido for preto (`cor == 1`), executa rebalanceamento rubro-negro:
   - Caso o substituto seja filho esquerdo, trata irmão direito.
   - Caso seja filho direito, trata irmão esquerdo.
   - Usa recoloração e rotações até restaurar as propriedades da árvore.
8. Escreve o nó removido em `*outRemoved`.
9. Restaura estado de exceção/limpeza e retorna.

## Globais e estruturas (offsets)
- `DAT_100faa0c`: nó sentinela `NIL` (inferência).
- `FUN_1001149c`: provável rotação à esquerda (inferência).
- `FUN_100114e0`: provável rotação à direita (inferência).
- `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`, `FUN_1007622c`, `FUN_10011562`: não identificadas; possivelmente validação, prólogo/SEH ou limpeza (inferência).

### Objeto árvore (`this`)
- `+0x04`: ponteiro para nó cabeçalho/header.
- `+0x0C`: contador de nós.

### Nó / cabeçalho
- `[0]` (`+0x00`): filho esquerdo; no header, mínimo (inferência).
- `[1]` (`+0x04`): pai.
- `[2]` (`+0x08`): filho direito; no header, máximo (inferência).
- `[4]` (`+0x10`): no header, raiz da árvore (inferência).
- `[5]` (`+0x14`): cor — `0 = vermelho`, `1 = preto` (inferência).

## Chamadas importantes
- `FUN_1007622c`: prólogo/registro de exceção (inferência).
- `FUN_10011562`: chamada auxiliar não identificada.
- `FUN_100694b4`: chamada auxiliar não identificada.
- `FUN_1001149c`: rotação à esquerda (inferência).
- `FUN_100114e0`: rotação à direita (inferência).
- `FUN_10069550`, `FUN_10069565`: limpeza/finalização (inferência).

## Pseudocódigo limpo
```c
void RBTree::Erase(Node** outRemoved, Node* z)
{
    Node* NIL = sentinel;
    Node* x;          // substituto
    Node* y;          // nó fisicamente removido
    Node** slot;      // endereço do campo filho a atualizar
    Node* header = this->header;

    // escolhe substituto
    if (z->left == NIL) {
        x = z->right;
    } else if (z->right != NIL) {
        y = z->right;
        while (y->left != NIL)
            y = y->left;
        x = y->right;
        slot = &y->right;
    } else {
        x = z->left;
    }

    if (sucessor_encontrado) {
        y = sucessor;
        z->left->parent = y;
        y->left = z->left;

        if (y == z->right) {
            x->parent = y;
        } else {
            x->parent = y->parent;
            y->parent->child = x;
            y->right = z->right;
            z->right->parent = y;
        }

        if (header->root == z)
            header->root = y;
        else {
            Node* p = z->parent;
            if (p->left == z) p->left = y;
            else p->right = y;
        }

        y->parent = z->parent;
        swap(y->color, z->color);
        y = z;
    } else {
        y = z;
        x->parent = z->parent;

        if (header->root == z)
            header->root = x;
        else {
            Node* p = z->parent;
            if (p->left == z) p->left = x;
            else p->right = x;
        }

        // atualização de mínimo/máximo do header (inferência)
        if (header->left == z) {
            if (z->right == NIL)
                header->left = z->parent;
            else {
                Node* t = x;
                while (t != NIL) {
                    header->left = t;
                    t = t->left;
                }
            }
        }

        if (header->right == z) {
            if (z->left == NIL)
                header->right = z->parent;
            else {
                Node* t = x;
                while (t != NIL) {
                    header->right = t;
                    t = t->right;
                }
            }
        }
    }

    if (y->color != 1) { // não é preto
        goto cleanup;
    }

    // rebalanceamento
    while (x != header->root && x->color == 1) { // x preto
        Node* p = x->parent;

        if (x == p->left) {
            Node* s = p->right;

            if (s->color == 0) { // irmão vermelho
                s->color = 1;
                p->color = 0;
                RotateLeft(p);
                s = p->right;
            }

            if (s->left->color == 1 && s->right->color == 1) {
                s->color = 0;
                x = p;
            } else {
                if (s->right->color == 1) {
                    s->left->color = 1;
                    s->color = 0;
                    RotateRight(s);
                    s = p->right;
                }
                s->color = p->color;
                p->color = 1;
                s->right->color = 1;
                RotateLeft(p);
                x = header->root;
            }
        } else {
            Node* s = p->left;

            if (s->color == 0) {
                s->color = 1;
                p->color = 0;
                RotateRight(p);
                s = p->left;
            }

            if (s->right->color == 1 && s->left->color == 1) {
                s->color = 0;
                x = p;
            } else {
                if (s->left->color == 1) {
                    s->right->color = 1;
                    s->color = 0;
                    RotateLeft(s);
                    s = p->left;
                }
                s->color = p->color;
                p->color = 1;
                s->left->color = 1;
                RotateRight(p);
                x = header->root;
            }
        }
    }

    x->color = 1;

cleanup:
    this->nodeCount--;
    *outRemoved = z;
}
```