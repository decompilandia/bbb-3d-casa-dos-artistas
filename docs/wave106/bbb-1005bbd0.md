# Relatório de tradução — `FUN_1005bbd0`

## Nome provável
`RightRotate` / rotação à direita em árvore binária (inferência).

## Assinatura provável
```c
void __thiscall RightRotate(void* this, Node* node);
```
- `param_1`: ponteiro `this` para o contêiner/árvore (inferência).
- `param_2`: ponteiro para o nó a ser rotacionado (inferência).

## Visão geral
A função realiza uma **rotação à direita** em torno de `param_2`, atualizando ponteiros de filho esquerdo, filho direito e pai. Se o nó rotacionado for a raiz lógica da árvore, atualiza também o ponteiro de raiz armazenado no cabeçalho/contêiner. `DAT_100fdd14` parece ser um nó sentinela `nil` global (inferência).

## Passo a passo
1. `iVar1 = *param_2`: obtém o filho esquerdo do nó.
2. `*param_2 = *(iVar1 + 8)`: o filho esquerdo do nó passa a ser o filho direito de `iVar1`.
3. Se o novo filho esquerdo não for o sentinela `DAT_100fdd14`, atualiza seu pai para `param_2`.
4. `*(iVar1 + 4) = param_2[1]`: o pai de `iVar1` passa a ser o pai antigo de `param_2`.
5. Se `param_2` for a raiz lógica, armazenada em `*(param_1 + 4) + 4`:
   - atualiza essa raiz para `iVar1`;
   - define o filho direito de `iVar1` como `param_2`;
   - define o pai de `param_2` como `iVar1`;
   - retorna.
6. Caso contrário, obtém o pai antigo em `piVar2 = param_2[1]`.
7. Se `param_2` era o filho direito de `piVar2` (`piVar2[2]`):
   - atualiza o filho direito de `piVar2` para `iVar1`;
8. Senão:
   - atualiza o filho esquerdo de `piVar2` (`*piVar2`) para `iVar1`.
9. Define o filho direito de `iVar1` como `param_2`.
10. Define o pai de `param_2` como `iVar1`.

## Globais / estruturas / offsets
- `DAT_100fdd14`: sentinela `nil` global provável (inferência).
- Estrutura de nó (inferência):
  - `+0`: filho esquerdo (`int*`)
  - `+4`: pai (`int*`)
  - `+8`: filho direito (`int*`)
- Contêiner/árvore (inferência):
  - `param_1 + 4`: ponteiro para cabeçalho/sentinel node.
  - `*(param_1 + 4) + 4`: campo pai do cabeçalho, usado como raiz lógica da árvore.

## Chamadas importantes
- Nenhuma chamada de função explícita no corpo.
- Apenas leituras/escritas de memória e acesso ao global `DAT_100fdd14`.

## Pseudocódigo limpo
```c
typedef struct Node {
    struct Node* left;   // +0
    struct Node* parent; // +4
    struct Node* right;  // +8
} Node;

typedef struct Tree {
    /* ... */
    Node* header;        // +4 (inferência)
} Tree;

void RightRotate(Tree* this, Node* node)
{
    Node* x = node->left;

    node->left = x->right;
    if (x->right != NIL) {
        x->right->parent = node;
    }

    x->parent = node->parent;

    Node* header = this->header;

    if (node == header->parent) {          // nó é a raiz lógica
        header->parent = x;
    } else {
        Node* p = node->parent;
        if (node == p->right) {
            p->right = x;
        } else {
            p->left = x;
        }
    }

    x->right = node;
    node->parent = x;
}
```