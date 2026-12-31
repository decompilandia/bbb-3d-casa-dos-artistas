# Relatório de tradução — `FUN_10029eba`

## Nome provável
`InserirNóÁrvoreRubroNegra` / equivalente a inserção em árvore RB (inferência).

## Assinatura provável
```c
void __thiscall InserirNó(
    TreeRB *this,          // param_1
    NodeRB **outNode,      // param_2
    int ladoOuHint,        // param_3
    NodeRB *parentNode,    // param_4
    const uint *keyPtr     // param_5
);
```

## Parâmetros
- `param_1` (`this`): objeto da árvore.
- `param_2`: ponteiro de saída; recebe o nó recém-alocado.
- `param_3`: valor usado para decidir o lado de inserção; se diferente da sentinela global, força inserção à esquerda (inferência).
- `param_4`: nó pai/hint onde a inserção ocorre.
- `param_5`: ponteiro para `uint` copiado para o campo de chave do nó.

## Globais / estruturas

### Objeto da árvore (`this`)
- `+0x04`: nó cabeçalho/sentinela da árvore (`header`), com layout de nó.
- `+0x0c`: contador de elementos (`size`).

### Nó RB (`0x14` bytes = 20 bytes)
- `+0x00`: filho esquerdo (`int *`)
- `+0x04`: pai (`int *`)
- `+0x08`: filho direito (`int *`)
- `+0x0c`: chave (`uint`), copiada via `FUN_1000f674`
- `+0x10`: cor (`0` = vermelho, `1` = preto) (inferência)

### Globais / funções auxiliares
- `DAT_100faf1c`: sentinela nula global (`nil`), usada como folha nula e valor inicial dos filhos.
- `FUN_1000f674`: copia/atribui a chave (`uint`) para `nó + 0x0c`.
- `FUN_1002aa36`, `FUN_1002aa7a`: rotações auxiliares da árvore (inferência: provavelmente rotações esquerda/direita).
- `operator_new(0x14)`: aloca nó de 20 bytes.

## Passo a passo
1. Aloca um novo nó de 20 bytes.
2. Define cor inicial como vermelha (`+0x10 = 0`).
3. Define pai como `param_4` (`+0x04`).
4. Define filhos esquerdo e direito como a sentinela global (`DAT_100faf1c`).
5. Copia o valor apontado por `param_5` para a chave do nó (`+0x0c`).
6. Incrementa o contador da árvore (`this + 0x0c`).
7. Decide se o novo nó será filho esquerdo ou direito de `param_4`:
   - filho esquerdo se `param_4 == header`, ou `param_3 != sentinela`, ou `*param_5 < param_4[3]`;
   - caso contrário, filho direito.
8. Atualiza ponteiros do cabeçalho quando necessário:
   - se `param_4` for o cabeçalho, o novo nó vira raiz e também atualiza extremos esquerdo/direito do cabeçalho;
   - se `param_4` for filho esquerdo do cabeçalho, atualiza o extremo esquerdo;
   - se `param_4` for filho direito do cabeçalho, atualiza o extremo direito.
9. Executa rebalanceamento subindo a partir do novo nó:
   - enquanto o pai for vermelho, identifica avô e tio;
   - recolore nós e aplica rotações via `FUN_1002aa36` / `FUN_1002aa7a`;
   - interrompe quando o pai for preto ou atingir a raiz.
10. Define a cor da raiz como preta.
11. Retorna o nó inserido em `*param_2`.

## Pseudocódigo limpo
```c
void InserirNo(TreeRB *tree, NodeRB **outNode, int sideOrHint,
               NodeRB *parent, const uint *keyPtr)
{
    NodeRB *node = (NodeRB *)operator_new(sizeof(NodeRB));

    node->left   = NIL;
    node->parent = parent;
    node->right  = NIL;
    node->color  = RED;          // 0
    CopiarChave(node->key, keyPtr); // FUN_1000f674

    tree->size++;

    NodeRB *header = tree->header;

    if (parent == header || sideOrHint != NIL || *keyPtr < parent->key) {
        parent->left = node;

        if (parent != header) {
            if (parent == header->left) {
                header->left = node;
            }
        } else {
            header->parent = node; // raiz
        }
    } else {
        parent->right = node;

        if (parent == header->right) {
            // mantém extremo direito atualizado quando aplicável
        }
    }

    if (parent == header->right) {
        header->right = node;
    }

    // Rebalanceamento RB
    NodeRB *cur = node;
    while (cur != header->parent) { // até raiz, conforme lógica original
        NodeRB *p = cur->parent;
        if (p->color != RED) break;

        NodeRB *g = p->parent;
        NodeRB *uncle;

        if (p == g->left) {
            uncle = g->right;
            if (uncle->color == RED) {
                p->color = BLACK;
                uncle->color = BLACK;
                g->color = RED;
                cur = g;
            } else {
                if (cur == p->right) {
                    RotacaoEsquerda(p); // inferência
                    cur = p;
                }
                cur->parent->color = BLACK;
                g->color = RED;
                RotacaoDireita(g); // inferência
            }
        } else {
            uncle = g->left;
            if (uncle->color == RED) {
                p->color = BLACK;
                uncle->color = BLACK;
                g->color = RED;
                cur = g;
            } else {
                if (cur == p->left) {
                    RotacaoDireita(p); // inferência
                    cur = p;
                }
                cur->parent->color = BLACK;
                g->color = RED;
                RotacaoEsquerda(g); // inferência
            }
        }
    }

    header->parent->color = BLACK; // raiz preta

    *outNode = node;
}
```