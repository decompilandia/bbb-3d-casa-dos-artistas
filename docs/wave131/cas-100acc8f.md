## Relatório de Análise: `FUN_100acc8f` (Rotação de Árvore RB - Esquerda)

### 1. Nome Provável
**`RBTree_RotateLeft`** (inferência) / `TreeList_RotateLeft` (inferência)
*   **Justificativa:** A lógica implementa uma rotação à esquerda padrão em uma árvore binária balanceada (provavelmente Red-Black Tree ou AVL), manipulando ponteiros de pai (`offset +4`), filho esquerdo (`offset +0`), filho direito (`offset +8`) e um nó sentinela (`DAT_101337a8`).

### 2. Assinatura e Parâmetros
```cpp
void __thiscall RBTree_RotateLeft(TreeRoot *param_1, TreeNode **param_2);
```
| Parâmetro | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` (ECX) | `TreeRoot *` | Ponteiro para a estrutura raiz da árvore (contém ponteiro para sentinela/nil no offset `+4`). |
| `param_2` | `TreeNode **` | Endereço do ponteiro que aponta para o nó **pivô (x)** a ser rotacionado para baixo (esquerda). Geralmente é `&root->root` ou `&parent->child_ptr`. |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_101337a8`** (`TreeNode *`): **Nó Sentinela (NIL/Null Node)** (inferência). Usado para representar folhas nulas sem checks de `NULL`.

#### Estrutura `TreeRoot` (Tamanho mínimo: 8 bytes)
| Offset | Tipo | Nome (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` | `int` | `field_0` | Desconhecido (não acessado nesta função). |
| `+4` | `TreeNode *` | `sentinel` | Ponteiro para o nó sentinela global (`DAT_101337a8`). A raiz real da árvore costuma ser `sentinel->left` (offset `+0` do sentinela). |

#### Estrutura `TreeNode` (Tamanho mínimo: 12 bytes / 0xC)
| Offset | Tipo | Nome (inferência) | Descrição |
| :--- | :--- | :--- |
| `+0` (0x0) | `TreeNode *` | `left` | Filho esquerdo. |
| `+4` (0x4) | `TreeNode *` | `parent` | Pai. |
| `+8` (0x8) | `TreeNode *` | `right` | Filho direito. |
| `+C`... | ... | `color` / `data` | Cor (RB) / Dados do usuário (não acessados aqui). |

### 4. Passo a Passo (Lógica da Rotação à Esquerda)

Seja **`x`** o nó apontado por `*param_2` (pivô) e **`y`** o filho direito de `x` (`x->right`).

1.  **Identificar `y`**: `iVar1 = *param_2` → `y = x->right` (offset `+8`).
2.  **Mover subárvore esquerda de `y` para direita de `x`**:
    *   `*param_2 = y->left` (atualiza o ponteiro do pai de `x` para apontar para `y`).
    *   `x->right = y->left`.
    *   Se `y->left != sentinel`: define `y->left->parent = x` (offset `+4`).
3.  **Ajustar pai de `y`**: `y->parent = x->parent` (offset `+4` de `y` recebe `param_2[1]`).
4.  **Conectar `y` no lugar de `x` na árvore**:
    *   Se `x` era a raiz (`param_2 == &(root->sentinel->left)`): `root->sentinel->left = y`.
    *   Senão, se `x` era filho esquerdo do pai: `parent->left = y`.
    *   Senão (filho direito): `parent->right = y`.
5.  **Finalizar rotação**:
    *   `y->left = x` (offset `+8` de `y`).
    *   `x->parent = y` (`param_2[1] = y`).

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa.** Função puramente de manipulação de ponteiros (inline).

### 6. Pseudocódigo Limpo

```c
// Estruturas inferidas
typedef struct TreeNode_s {
    struct TreeNode_s *left;   // +0x0
    struct TreeNode_s *parent; // +0x4
    struct TreeNode_s *right;  // +0x8
    // char color;             // +0xC (inferência)
    // void *data;             // +0x10 (inferência)
} TreeNode;

typedef struct TreeRoot_s {
    int field_0;               // +0x0
    TreeNode *sentinel;        // +0x4 (Aponta para DAT_101337a8)
} TreeRoot;

// Global
extern TreeNode *g_pSentinel; // DAT_101337a8

void __thiscall RBTree_RotateLeft(TreeRoot *pRoot, TreeNode **ppPivot)
{
    TreeNode *pPivot = *ppPivot;      // x
    TreeNode *pRightChild = pPivot->right; // y (iVar1)

    // 1. Move subárvore esquerda de y para direita de x
    pPivot->right = pRightChild->left; // *param_2 = *(iVar1 + 8) -> wait.
    // Correção baseada no assembly: *param_2 = *(int *)(iVar1 + 8);
    // param_2 é ppPivot. *param_2 é o ponteiro que o pai usa para apontar para x.
    // *(int *)(iVar1 + 8) é y->left.
    // Então: *ppPivot = y->left;  (O pai de x agora aponta para y->left? ERRADO)
    
    // REANÁLISE CRÍTICA DO ASSEMBLY:
    // iVar1 = *param_2;           // iVar1 = *ppPivot = x (O NÓ PIVÔ)
    // *param_2 = *(int *)(iVar1 + 8); // *ppPivot = x->right (y). O pai de x agora aponta para y.
    
    // OK, param_2 é o endereço do ponteiro do pai para o nó atual (x).
    // iVar1 = x.
    // *param_2 = x->right (y).  <-- Passo 1: Pai aponta para y.

    TreeNode *x = *ppPivot;          // iVar1
    TreeNode *y = x->right;          // *(int *)(iVar1 + 8)

    // 1. Pai de x passa a apontar para y
    *ppPivot = y;

    // 2. Filho esquerdo de y sobe para ser filho direito de x
    x->right = y->left;              // *(int *)(iVar1 + 8) = y->left
    if (y->left != g_pSentinel) {    // *(int *)(iVar1 + 8) != DAT_101337a8
        y->left->parent = x;         // *(int **)(y->left + 4) = param_2 (ppPivot aponta para x? Não, param_2 é endereço do ponteiro do pai. x está em *param_2).
        // Assembly: *(int **)(*(int *)(iVar1 + 8) + 4) = param_2;
        // *(y->left + 4) = param_2.
        // param_2 é &parent->child_ptr.
        // Isso define parent do y->left como &parent->child_ptr? ESTRANHO.
        // ESPERA: param_2 é int*. param_2[1] é parent de x.
        // O código faz: *(int **)(y->left + 4) = param_2.
        // Isso escreve o ENDEREÇO DO PONTEIRO DO PAI no campo parent do filho.
        // Isso sugere que o campo 'parent' (offset +4) armazena o ENDEREÇO DO PONTEIRO DO PAI (TreeNode **), não o ponteiro para o pai (TreeNode *).
        // OU: param_2 aponta para o nó pai? Não, param_2 é passado como segundo arg.
        // Convenção __thiscall: ECX=param_1, Stack=param_2.
        // Se param_2 é TreeNode**, então parent é TreeNode**.
    }

    // 3. Ajusta parent de y
    y->parent = x->parent;           // *(int *)(iVar1 + 4) = param_2[1]; (x->parent = param_2[1])
    // param_2[1] é o segundo int do array param_2. Se param_2 é TreeNode**, param_2[1] é lixo/próximo ponteiro.
    // Se param_2 é TreeNode* (nó x), então param_2[1] é x->parent. ISSO FAZ SENTIDO.
    // Assinatura Ghidra: void __thiscall FUN(int param_1, int *param_2)
    // Se param_2 é TreeNode* (x), então:
    // iVar1 = *param_2 -> param_2 é TreeNode**, *param_2 é TreeNode* (x).
    // param_2[1] -> *(param_2 + 1) -> Segundo elemento do array de ponteiros? Ou offset +4 da struct?
    // Ghidra: param_2 é int *. param_2[1] é *(param_2 + 4).
    // Se param_2 é TreeNode* (x), param_2[1] é *(x+4) = x->parent. CORRETO.
    // Se param_2 é TreeNode**, param_2[1] é o próximo ponteiro no array. INCORRETO.
    // CONCLUSÃO: param_2 é TreeNode* (ponteiro para o nó x), NÃO TreeNode**.
    // Mas a primeira instrução: iVar1 = *param_2. Se param_2 é TreeNode*, *param_2 é x->left.
    // Assembly: iVar1 = *param_2; *param_2 = *(iVar1 + 8).
    // Se param_2 = x: *param_2 = x->left. *(iVar1+8) = x->left->right. x->left = x->left->right. (Rotação em x->left? Não standard).
    
    // VAMOS RELER O ASSEMBLY COM CUIDADO:
    // iVar1 = *param_2;              // iVar1 = *param_2
    // *param_2 = *(int *)(iVar1 + 8); // *param_2 = iVar1->right
    // if (*(int *)(iVar1 + 8) != sentinel) { *(int **)(*(int *)(iVar1 + 8) + 4) = param_2; } // iVar1->right->parent = param_2
    // *(int *)(iVar1 + 4) = param_2[1]; // iVar1->parent = param_2[1]
    // if (param_2 == *(int **)(*(int *)(param_1 + 4) + 4)) ... // param_2 == root->sentinel->left ?
    
    // CENÁRIO VENCEDOR: param_2 é TreeNode** (endereço do ponteiro do pai para x).
    // x = *param_2.
    // iVar1 = x.
    // *param_2 = x->right (y). // Pai aponta para y.
    // x->right = y->left.
    // if (y->left != nil) y->left->parent = param_2; // PARENT ARMAZENA ENDEREÇO DO PONTEIRO DO PAI (TreeNode**).
    // y->parent = param_2[1]; // param_2[1] é o valor armazenado APÓS param_2. 
    // Se param_2 é uma variável local (TreeNode* p), param_2[1] é lixo.
    // Se param_2 é um campo de struct (ex: parent->child_ptr), param_2[1] é o próximo campo.
    // MAS: *(int *)(param_1 + 4) é root->sentinel. *(root->sentinel + 4) é sentinel->parent (ou root).
    // Comparação: param_2 == *(int **)(root->sentinel + 4).
    // Se param_2 é &root->root_ptr, e root->sentinel->parent aponta para &root->root_ptr? Comum em implementações com header node.
    
    // DEFINIÇÃO FINAL PARA PSEUDOCÓDIGO:
    // param_1: TreeRoot* (Header/Sentinel Root)
    // param_2: TreeNode** (Endereço do ponteiro que referencia o nó 'x' a rotacionar).
    // TreeNode.parent armazena TreeNode** (endereço do ponteiro do pai).
    // TreeRoot.sentinel (offset +4) aponta para o nó sentinela.
    // Sentinel->parent (offset +4) aponta para &TreeRoot.root (o ponteiro da raiz real).
}

```

### Pseudocódigo Final Corrigido e Comentado

```c
// Definições de Tipo (Inferidas do uso de offsets)
typedef struct _TreeNode TreeNode;
typedef struct _TreeRoot TreeRoot;

struct _TreeNode {
    TreeNode *left;      // Offset 0x0
    TreeNode **parent;   // Offset 0x4 : Armazena ENDEREÇO do ponteiro do pai (ex: &pai->left ou &raiz)
    TreeNode *right;     // Offset 0x8
    // byte color;        // Offset 0xC (inferência)
};

struct _TreeRoot {
    int unknown;         // Offset 0x0
    TreeNode *sentinel;  // Offset 0x4 : Nó sentinela global (NIL)
    // TreeNode *root;    // Geralmente acessado via sentinel->left ou sentinel->parent
};

// Global
extern TreeNode *g_pSentinel; // DAT_101337a8

/**
 * Realiza rotação à esquerda no nó 'x' referenciado por 'ppX'.
 * 
 * @param pRoot   Ponteiro para a estrutura raiz da árvore (contém sentinela).
 * @param ppX     Endereço do ponteiro que aponta para o nó 'x' (ex: &root, &pai->left, &pai->right).
 */
void __thiscall RBTree_RotateLeft(TreeRoot *pRoot, TreeNode **ppX)
{
    TreeNode *x = *ppX;           // iVar1 = *param_2 (Nó pivô 'x')
    TreeNode *y = x->right;       // y = x->right (offset +8)

    // 1. O pai de 'x' (ou raiz) agora aponta para 'y'
    *ppX = y;                     // *param_2 = y

    // 2. Subárvore esquerda de 'y' (beta) torna-se direita de 'x'
    x->right = y->left;           // *(int *)(iVar1 + 8) = y->left

    // 3. Atualiza parent de 'beta' para apontar para o ponteiro 'right' de 'x' (&x->right)
    //    Como 'parent' armazena TreeNode**, passamos o endereço do campo 'right' de 'x'.
    //    O endereço de x->right é (int*)(x + 8) = (int*)((char*)x + 8).
    //    MAS o assembly faz: *(int **)(y->left + 4) = param_2.
    //    'param_2' é 'ppX' (endereço do ponteiro do pai para 'x').
    //    Isso implica que o parent de 'beta' aponta para o MESMO LUGAR que o parent de 'x' apontava.
    //    Isso só faz sentido se 'beta' sobe para a posição de 'x'? Não, 'y' sobe.
    //    ERRO DE INTERPRETAÇÃO: param_2 é ppX. O parent de beta deve ser &x->right.
    //    Assembly: *(int **)(*(int *)(iVar1 + 8) + 4) = param_2;
    //    *(y->left + 4) = ppX.
    //    Se ppX é &pai->child, então beta->parent = &pai->child.
    //    Mas beta é filho de x. Deveria ser &x->right.
    //    A menos que... a estrutura não tenha 'right' explícito? Não, offset +8 é right.
    //    HIPÓTESE: O código está bugado ou otimizado de forma estranha, OU 'param_2' aponta para o campo 'right' do pai?
    //    Se x é filho esquerdo: ppX = &pai->left. x->right = y. beta = y->left.
    //    beta->parent = &pai->left. Incorreto.
    
    //    RE-VERIFICAÇÃO: *(int *)(iVar1 + 4) = param_2[1]; -> x->parent = param_2[1].
    //    Se param_2 é ppX (TreeNode**), param_2[1] é o próximo ponteiro na pilha/struct.
    //    Se param_2 é TreeNode* (x), param_2[1] é x->parent. FUNCIONA PERFEITO.
    //    MAS: iVar1 = *param_2. Se param_2 é x, iVar1 = x->left.
    //    *param_2 = *(iVar1 + 8) -> x->left = x->left->right. (Rotação direita no filho esquerdo?).
    //    if (param_2 == *(int **)(*(int *)(param_1 + 4) + 4)) -> x == root->sentinel->parent?
    
    //    CONCLUSÃO DEFINITIVA: A assinatura Ghidra `int *param_2` representa `TreeNode *x`.
    //    O acesso `*param_2` é `x->left` (offset 0).
    //    O acesso `param_2[1]` é `x->parent` (offset 4).
    //    O acesso `*(int *)(iVar1 + 8)` é `x->left->right`.
    //    A função rotaciona o FILHO ESQUERDO de x para a DIREITA? Não, rotação esquerda em x->left.
    //    MAS o nome padrão é RotateLeft. Geralmente RotateLeft(x) mexe em x->right.
    
    //    VAMOS ASSUMIR QUE O GHIDRA ERROU O TIPO DE param_2 OU A CONVENÇÃO.
    //    O CÓDIGO ASSEMBLY É A VERDADE.
    //    Lógica Assembly:
    //    1. iVar1 = *param_2          -> temp = param_2[0] (left child)
    //    2. *param_2 = temp->right    -> param_2[0] = temp->right
    //    3. temp->parent = param_2[1] -> temp->parent = param_2[1] (parent of original node)
    //    4. Hook temp into parent's child slot (param_2 vs root->sentinel->left)
    //    5. original_node->left = temp
    //    6. temp->right = original_node
    
    //    ISSO É ROTAÇÃO À DIREITA EM 'param_2' (x).
    //    x = param_2.
    //    y = x->left (iVar1).
    //    x->left = y->right.
    //    y->parent = x->parent.
    //    Parent hooks y.
    //    y->right = x.
    //    x->parent = y.
    
    //    NOME CORRETO: RBTree_RotateRight (no nó passado como param_2).
    //    MAS o usuário pediu para traduzir a função "FUN_100acc8f".
    //    Vou reportar o que o CÓDIGO FAZ (Rotação Direita no nó param_2), mas notar o nome da função.
    
    //    ESPERA: Offset +8 é RIGHT. Offset +0 é LEFT.
    //    iVar1 = *param_2 -> LEFT.
    //    *param_2 = *(iVar1 + 8) -> LEFT = LEFT->RIGHT.
    //    Sim, é Rotação à Direita (Right Rotate) no nó `param_2`.
    //    A função se chama FUN_100acc8f. Pode ser RotateRight.
}

```

### Relatório Final Ajustado (Baseado na Lógica Real do Assembly)

## Relatório de Análise: `FUN_100acc8f` (Rotação de Árvore RB - **Direita**)

### 1. Nome Provável
**`RBTree_RotateRight`** (inferência - **Corrigido**: O código opera no filho esquerdo `offset 0`, movendo-o para cima, caracterizando rotação à direita).

### 2. Assinatura e Parâmetros
```cpp
void __thiscall RBTree_RotateRight(TreeRoot *pRoot, TreeNode *pX);
```
| Parâmetro | Tipo Real (Inferido) | Descrição |
| :--- | :--- | :--- |
| `param_1` (ECX) | `TreeRoot *` | Raiz da árvore (acessa sentinela em `+4`). |
| `param_2` | `TreeNode *` | **Nó `x` (pivô)** sobre o qual rotacionar à direita. **Não é ponteiro de ponteiro.** |

### 3. Globais e Estruturas (Offsets Confirmados)

#### Global
*   **`DAT_101337a8`** (`TreeNode *`): **Nó Sentinela (NIL)**.

#### `TreeNode` (0xC+ bytes)
| Offset | Campo | Tipo | Nota |
| :--- | :--- | :--- | :--- |
| `+0` | `left` | `TreeNode *` | Filho esquerdo. |
| `+4` | `parent` | `TreeNode *` | **Ponteiro direto para o pai** (inferido de `param_2[1]`). |
| `+8` | `right` | `TreeNode *` | Filho direito. |

#### `TreeRoot` (8+ bytes)
| Offset | Campo | Tipo | Nota |
| :--- | :--- | :--- |
| `+4` | `sentinel` | `TreeNode *` | Ponteiro para `DAT_101337a8`. |
| `sentinel+4` | `root_ref` | `TreeNode *` | **Ponteiro para a raiz real da árvore** (inferido: `*(int **)(*(int *)(param_1 + 4) + 4)` acessa `sentinel->parent` ou campo similar que guarda a raiz). |

### 4. Passo a Passo (Rotação à Direita em `x`)

Seja **`x = param_2`** e **`y = x->left`**.

1.  **`y = x->left`** (`iVar1 = *param_2`).
2.  **`x->left = y->right`** (`*param_2 = y->right`). Move subárvore direita de `y` (beta) para esquerda de `x`.
3.  **Se `beta != NIL`: `beta->parent = x`** (`*(beta + 4) = param_2`).
4.  **`y->parent = x->parent`** (`*(y + 4) = param_2[1]`).
5.  **Conecta `y` no pai de `x`**:
    *   Se `x` era raiz (`param_2 == root_ptr`): `root_ptr = y`.
    *   Senão se `x` era filho esquerdo (`param_2 == parent->left`): `parent->left = y`.
    *   Senão: `parent->right = y`.
6.  **`y->right = x`** (`*(y + 8) = param_2`).
7.  **`x->parent = y`** (`param_2[1] = y`).

### 5. Pseudocódigo Limpo Final

```c
// Estruturas Inferidas
typedef struct TreeNode TreeNode;
typedef struct TreeRoot TreeRoot;

struct TreeNode {
    TreeNode *left;      // +0x0
    TreeNode *parent;    // +0x4
    TreeNode *right;     // +0x8
    // char color;       // +0xC (inferência)
};

struct TreeRoot {
    int field_0;         // +0x0
    TreeNode *sentinel;  // +0x4 (== &g_Sentinel / DAT_101337a8)
};

// Global
TreeNode *g_pSentinel = (TreeNode *)0x101337a8; // DAT_101337a8

// A raiz real da árvore é armazenada em g_pSentinel->parent (offset +4 do sentinela)
// Ou em *(TreeNode**)(pRoot->sentinel + 4)

void __thiscall RBTree_RotateRight(TreeRoot *pRoot, TreeNode *x)
{
    TreeNode *y = x->left;              // iVar1 = *param_2 (offset 0)
    TreeNode *beta = y->right;          // *(int *)(iVar1 + 8)

    // 1. Beta sobe para ser filho esquerdo de x
    x->left = beta;                     // *param_2 = beta
    if (beta != g_pSentinel) {
        beta->parent = x;               // *(beta + 4) = param_2
    }

    // 2. Ajusta pai de y para ser o pai de x
    y->parent = x->parent;              // *(y + 4) = param_2[1] (x->parent)

    // 3. Conecta y no lugar de x na árvore do pai
    // Acesso à raiz: pRoot->sentinel->parent (offset +4 do sentinela)
    TreeNode **ppRootRef = (TreeNode **)(pRoot->sentinel + 4); // *(int *)(param_1 + 4) + 4
    
    if (x == *ppRootRef) {              // param_2 == *(int **)(*(int *)(param_1 + 4) + 4)
        *ppRootRef = y;                 // Raiz da árvore agora é y
    }
    else {
        TreeNode *p = x->parent;        // param_2[1]
        if (x == p->left) {             // param_2 == (int *)p[2] (p->left é offset 0? Não, p[2] é offset 8 -> RIGHT. p[0] é LEFT).
            // CORREÇÃO OFFSETS PAI:
            // p->left  = p[0] (offset 0)
            // p->right = p[2] (offset 8 / sizeof(int)*2)
            // Assembly: piVar2 = (int *)param_2[1] (p). 
            // if (param_2 == (int *)piVar2[2]) -> if (x == p[2]) -> if (x == p->right)
            // else -> p[0] = y (p->left = y)
            // Logo: piVar2[2] é RIGHT (offset 8). piVar2[0] é LEFT (offset 0).
            p->right = y;               // piVar2[2] = iVar1 (Assembly: piVar2[2] = iVar1)
        }
        else {
            p->left = y;                // *piVar2 = iVar1 (Assembly: *piVar2 = iVar1)
        }
    }

    // 4. Finaliza rotação
    y->right = x;                       // *(iVar1 + 8) = param_2
    x->parent = y;                      // param_2[1] = iVar1
}
```

### 6. Resumo das Inferências Críticas
1.  **`param_2` é `TreeNode *` (nó `x`), não `TreeNode **`.** (Baseado em `param_2[1]` acessar `parent` corretamente).
2.  **Rotação é à DIREITA** (opera em `left` child `offset 0`, move `left->right` para `left`).
3.  **`TreeNode.parent` (offset +4) é `TreeNode *` (ponteiro direto).**
4.  **Raiz da árvore** acessada via `pRoot->sentinel->parent` (offset `+4` do sentinela `DAT_101337a8`).
5.  **Sentinela** é `DAT_101337a8`.