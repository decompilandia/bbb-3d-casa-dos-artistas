# Relatório de tradução — `FUN_1001bf0d`

## Nome provável
`InserirNóArvoreRubroNegra` / equivalente a inserção em árvore binária de busca balanceada (RB-tree insert) — **inferência**.

## Parâmetros
- `this` (`param_1`): objeto contêiner/árvore — **inferência**.
- `param_2`: ponteiro de saída que recebe o endereço do nó recém-inserido (`int*`/`node**`).
- `param_3`: indicador/validade de hint ou lado de inserção — **inferência**.
- `param_4`: nó pai/hint onde a inserção será tentada (`int*`).
- `param_5`: ponteiro para a chave/valor a inserir (`uint*`).

## Passo a passo
1. Aloca um novo nó de 20 bytes (`0x14`).
2. Inicializa o nó:
   - cor = `0` (vermelho, **inferência**);
   - pai = `param_4`;
   - filho esquerdo = sentinela global `DAT_100facec`;
   - filho direito = sentinela global `DAT_100facec`;
   - chave em `+0x0C` copiada de `param_5` via `FUN_1000f674`.
3. Incrementa o contador/tamanho do contêiner em `this + 0x0C`.
4. Decide se insere como filho esquerdo ou direito do nó pai:
   - esquerdo se `param_4` for o nó cabeça, ou `param_3 != sentinela`, ou `*param_5 < param_4[3]`;
   - caso contrário, direito.
5. Atualiza ponteiros da cabeça (`this + 0x04`):
   - cabeça `+0x00`: menor nó;
   - cabeça `+0x04`: raiz;
   - cabeça `+0x08`: maior nó.
6. Se o novo nó não for a raiz, executa rebalanceamento rubro-negro:
   - se o pai for vermelho, verifica tio/avô;
   - recolorações e rotações (`FUN_1001c3ba`, `FUN_1001c3fe`) — **inferência**;
   - sobe o nó de correção até a raiz.
7. Marca a raiz como preta.
8. Retorna o novo nó em `*param_2`.

## Globais / estruturas

### Contêiner (`this`)
- `+0x04`: ponteiro para nó cabeça/sentinela da árvore.
- `+0x0C`: contador/tamanho.

### Nó
- `+0x00`: filho esquerdo; na cabeça, menor nó.
- `+0x04`: pai; na cabeça, raiz.
- `+0x08`: filho direito; na cabeça, maior nó.
- `+0x0C`: chave (`uint`).
- `+0x10`: cor (`0` vermelho, `1` preto) — **inferência**.

### Globais / funções
- `DAT_100facec`: nó sentinela nil global — **inferência**.
- `FUN_1000f674`: copia/atribui chave para o nó — **inferência**.
- `FUN_1001c3ba`, `FUN_1001c3fe`: rotações da árvore — **inferência**.
- `operator_new`: alocação do nó.

## Chamadas importantes
- `operator_new(0x14)`
- `FUN_1000f674(piVar2 + 3, param_5)`
- `FUN_1001c3ba(...)`
- `FUN_1001c3fe(...)`

## Pseudocódigo limpo

```c
void InserirNo(void* tree, Node** outNode, int hintFlag, Node* parentHint, uint* keyPtr)
{
    Node* node = new Node();
    node->color = 0;                 // vermelho (inferência)
    node->parent = parentHint;
    node->left = NIL;
    node->right = NIL;
    CopiarChave(node->key, keyPtr);  // FUN_1000f674

    tree->size++;

    if (parentHint == tree->head ||
        hintFlag != NIL ||
        *keyPtr < parentHint->key)
    {
        parentHint->left = node;

        Node* head = tree->head;
        if (parentHint != head)
        {
            if (parentHint == head->left)
                head->left = node;
        }
        else
        {
            head->parent = node;     // raiz
        }
    }
    else
    {
        parentHint->right = node;

        Node* head = tree->head;
        if (parentHint == head->right)
            head->right = node;
    }

    Node* cur = node;
    if (cur != tree->head->parent)   // não é raiz
    {
        do
        {
            Node* parent = cur->parent;
            if (parent->color != 0)   // pai preto
                break;

            Node* grand = parent->parent;
            Node* uncle;

            if (parent == grand->left)
            {
                uncle = grand->right;
                if (uncle->color == 0) // tio vermelho
                {
                    parent->color = 1;
                    uncle->color = 1;
                    grand->color = 0;
                    cur = grand;
                }
                else
                {
                    if (cur == parent->right)
                    {
                        RotacaoEsquerda(parent); // inferência
                        cur = parent;
                    }
                    cur->parent->color = 1;
                    grand->color = 0;
                    RotacaoDireita(grand);       // inferência
                }
            }
            else
            {
                uncle = grand->left;
                if (uncle->color == 0) // tio vermelho
                {
                    parent->color = 1;
                    uncle->color = 1;
                    grand->color = 0;
                    cur = grand;
                }
                else
                {
                    if (cur == parent->left)
                    {
                        RotacaoDireita(parent);  // inferência
                        cur = parent;
                    }
                    cur->parent->color = 1;
                    grand->color = 0;
                    RotacaoEsquerda(grand);      // inferência
                }
            }
        } while (cur != tree->head->parent);
    }

    tree->head->parent->color = 1;   // raiz preta
    *outNode = node;
}
```