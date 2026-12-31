# Relatório de tradução — `FUN_1000f1af`

## Nome provável
`InserirNóÁrvoreVermelhoPreta` / equivalente a inserção em árvore rubro-negra (inferência). A função aloca um nó, liga-o à árvore, atualiza metadados do contêiner e executa o rebalanceamento.

## Assinatura inferida
```c
void __thiscall InserirNó(
    void *this,              // param_1: contêiner/árvore
    void **outNode,          // param_2: saída com ponteiro do nó inserido
    int param_3,             // indicador/resultado usado na decisão de inserção (inferência)
    int *parentNode,         // param_4: nó pai onde o novo nó será anexado
    void *value              // param_5: valor/dados copiados para o nó
);
```

## Parâmetros
- `param_1` (`this`): objeto contêiner/árvore. Offset `+0x04` aponta para o nó cabeça/sentinela; offset `+0x0c` é o contador de tamanho.
- `param_2`: ponteiro de saída; recebe o endereço do nó recém-criado.
- `param_3`: valor comparado ao sentinela global `DAT_100fa990`; se for diferente, força o caminho de inserção à esquerda (inferência).
- `param_4`: nó pai candidato para anexação do novo nó.
- `param_5`: dados/valor inicializados no nó por `FUN_1000f697`.

## Globais e estruturas

### Global
- `DAT_100fa990`: nó sentinela `nil` compartilhado (inferência).

### Chamadas importantes
- `operator_new(0x50)`: aloca nó de 80 bytes.
- `FUN_1000f697(piVar2 + 3, param_5)`: inicializa o payload do nó a partir de `param_5` (inferência).
- `FUN_100031fb(param_4 + 3)`: comparação; retorno `< 0` indica inserção à esquerda (inferência).
- `FUN_1000f306(...)`, `FUN_1000f34a(...)`: rotações da árvore rubro-negra (inferência).

### Estrutura do nó (`0x50` bytes)
| Offset | Campo inferido |
|---:|---|
| `+0x00` | filho esquerdo |
| `+0x04` | pai |
| `+0x08` | filho direito |
| `+0x0c` | início do payload, inicializado por `FUN_1000f697(nó + 3, ...)` |
| `+0x4c` | cor: `0` = vermelho, `1` = preto (inferência) |

### Estrutura do nó cabeça/sentinela (`*(param_1 + 0x04)`)
| Offset | Campo inferido |
|---:|---|
| `+0x00` | ponteiro para o nó mais à esquerda |
| `+0x04` | ponteiro para a raiz / pai lógico |
| `+0x08` | ponteiro para o nó mais à direita |
| `+0x4c` | cor do sentinela, provavelmente preto (inferência) |

### Objeto contêiner (`param_1`)
| Offset | Campo inferido |
|---:|---|
| `+0x04` | nó cabeça/sentinela |
| `+0x0c` | quantidade de nós |

## Passo a passo
1. Aloca um novo nó de `0x50` bytes.
2. Define cor inicial como vermelha: `nó[0x13] = 0`, ou seja offset `+0x4c = 0`.
3. Define o pai: `nó[1] = param_4` (offset `+0x04`).
4. Define filhos esquerdo e direito como sentinela nil: `*nó = DAT_100fa990` e `nó[2] = DAT_100fa990`.
5. Inicializa o payload em `nó + 3` (offset `+0x0c`) com `param_5` via `FUN_1000f697`.
6. Incrementa o contador do contêiner: `*(param_1 + 0x0c)++`.
7. Decide o lado de inserção:
   - Se `param_4` for o nó cabeça ou `param_3 != DAT_100fa990`, segue para inserção à esquerda.
   - Caso contrário, chama `FUN_100031fb(param_4 + 3)`; se o resultado for `< 0`, também insere à esquerda.
   - Se não for `< 0`, insere à direita em `param_4[2]`.
8. Anexa o novo nó:
   - Inserção à esquerda: `*param_4 = novoNó`.
   - Se `param_4` for o nó mais à esquerda do cabeça, atualiza `cabeça[0] = novoNó`.
   - Se `param_4` for o próprio cabeça, define a raiz: `cabeça[1] = novoNó`.
   - Inserção à direita: `param_4[2] = novoNó`.
   - Se `param_4` for o nó mais à direita do cabeça, atualiza `cabeça[2] = novoNó`.
9. Executa o laço de correção rubro-negra:
   - Enquanto o pai do nó atual for vermelho, analisa o tio.
   - Se o tio for vermelho, recolore pai e tio para preto e o avô para vermelho, subindo na árvore.
   - Se o tio for preto, realiza rotação simples ou dupla conforme o nó seja filho esquerdo/direito, recolore e rotaciona.
10. Ao final, força a raiz para preto: `cabeça[1].cor = 1`.
11. Retorna o novo nó por `*param_2 = novoNó`.

## Pseudocódigo limpo
```c
void InserirNó(void *tree, void **outNode, int hintOrCompare,
               int *parentNode, void *value)
{
    Node *node = (Node *)operator_new(sizeof(Node));
    node->color = RED;          // +0x4c = 0
    node->parent = parentNode;  // +0x04
    node->left = NIL;           // +0x00
    node->right = NIL;          // +0x08

    InitNodePayload(node + 3, value); // +0x0c

    tree->size++; // +0x0c

    Node *head = tree->head; // +0x04

    int insertLeft;
    if (parentNode == head || hintOrCompare != NIL) {
        insertLeft = 1;
    } else {
        int cmp = Compare(parentNode + 3); // FUN_100031fb
        insertLeft = (cmp < 0);
    }

    if (insertLeft) {
        parentNode->left = node; // *parentNode

        if (parentNode != head) {
            if (parentNode == head->left) {
                head->left = node;
            }
        } else {
            head->parent = node; // raiz
        }
    } else {
        parentNode->right = node; // parentNode[2]

        if (parentNode == head->right) {
            head->right = node;
        }
    }

    // Rebalanceamento rubro-negro
    Node *current = node;
    while (current->parent != head->parent? /* raiz */ ... ) {
        // lógica de tio, recoloração e rotações
        // FUN_1000f306 / FUN_1000f34a
    }

    head->parent->color = BLACK; // raiz preta

    *outNode = node;
}
```

> Observação: o pseudocódigo acima preserva a estrutura inferida do decompilado; os nomes de campos, funções auxiliares e o significado exato de `param_3` são inferências, não fatos confirmados.