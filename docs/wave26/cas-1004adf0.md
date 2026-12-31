## Relatório de Análise: `FUN_1004adf0` (Remoção em Árvore Rubro-Negra)

### 1. Nome Provável
**`RBT_Remove`** ou **`Map_Erase`** (Método de remoção de nó em Árvore Rubro-Negra / Red-Black Tree).  
A estrutura de dados manipulada possui ponteiros `left` (0), `right` (8), `parent` (4), `color` (0x10/4) e uma sentinela `NIL` (`DAT_1012bba4`), padrão clássico de implementação de *std::map* ou similar em engines C++ (Blitz3D/BMX).

---

### 2. Parâmetros (`__thiscall`)
| Reg/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `this` | `RBT_Map*` | Instância do container (mapa/árvore). Contém raiz em `this+4`, tamanho em `this+0xC`. |
| `param_2` | `out_removed_node` | `RBT_Node**` | Ponteiro de saída: recebe o nó removido (para destruição posterior pelo chamador). |
| `param_3` | `z` | `RBT_Node*` | Nó alvo a ser removido da árvore. |

---

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_1012bba4`** → **`g_RBT_NIL`** (Sentinela NIL/Folha preta compartilhada).

#### Estrutura `RBT_Map` (`this` / `param_1`)
| Offset | Campo | Tipo | Nota |
| :--- | :--- | :--- | :--- |
| `+0` | `?` | `void*` | Provavelmente vtable ou campo não usado aqui. |
| `+4` | `root_header` | `RBT_Node**` | Ponteiro para nó *header* (sentinela de raiz). `header->left` (offset 0) = raiz real. `header->right` (offset 8) = máximo. `header->parent` (offset 4) = mínimo. |
| `+8` | `?` | `int` | Não acessado diretamente. |
| `+0xC` | `size` | `int` | Contador de elementos (decrementado no final). |

#### Estrutura `RBT_Node` (`param_3`, `local_c`, etc.)
| Offset | Campo | Tipo | Nota |
| :--- | :--- | :--- |
| `+0` (0) | `left` | `RBT_Node*` | Filho esquerdo. |
| `+4` (1) | `parent` | `RBT_Node*` | Pai. |
| `+8` (2) | `right` | `RBT_Node*` | Filho direito. |
| `+0xC` (3) | `value_ptr` | `void*` | Ponteiro para dado/valor (não manipulado logicamente aqui). |
| `+0x10` (4) | `color` | `int` | **0 = Preto, 1 = Vermelho**. Acessado como `node[4]` ou `*(node + 0x10)`. |

> **Convenção de Acesso:** O código usa aritmética de `int*` (4 bytes). `node[0]` = `left`, `node[1]` = `parent`, `node[2]` = `right`, `node[4]` = `color`.

---

### 4. Chamadas Importantes (Helpers)

| Endereço | Nome Sugerido | Função Presumida |
| :--- | :--- | :--- |
| `FUN_10049ee0` | `RBT_CheckIteratorValidity` / `Lock` | Verificação de debug / travamento (início da op). |
| `FUN_1008cbab` | `RBT_UnlinkNode_Prepare` / `Unlock` | Preparação para desligar nó / destravamento parcial. |
| `FUN_1008cc47` | `RBT_UpdateHeaderBounds` | Atualiza min/max no header após remoção. |
| `FUN_1008cc5c` | `RBT_Node_Destructor` / `FreeNode` | Libera memória do nó `local_c` (o nó fisicamente removido). |

---

### 5. Passo a Passo (Algoritmo)

1.  **Setup & Validação**: Chama helper de entrada (`FUN_10049ee0`). Identifica o nó substituto `y` (sucessor in-order se `z` tem 2 filhos, senão `z`).
2.  **Remoção Física (Splice)**:
    *   **Caso A (`local_c == param_3`)**: `z` tem 0 ou 1 filho. Substitui `z` pelo filho `y` diretamente. Atualiza `root`, `min`, `max` no header se necessário.
    *   **Caso B (`local_c != param_3`)**: `z` tem 2 filhos. `y` é o sucessor (mínimo da subárvore direita). Troca dados/cor entre `z` e `y` (copy-and-swap) e remove `y` (que tem no máx 1 filho). Ajusta ponteiros do pai de `y`.
3.  **Fix-up (Rebalanceamento Rubro-Negro)**: Se o nó removido fisicamente (`local_c`) era **Preto** (`color == 1` aqui significa Preto? **Correção**: No código `if (local_c[4] == 1)` entra no fixup. Padrão CLRS: `0=Red, 1=Black`. Logo `1` = Preto. **Inferência**: `color == 1` é **Preto**).
    *   Loop enquanto `x` (nó que subiu, `piVar9`) não é raiz e é Preto.
    *   Identifica irmão `w`.
    *   **Caso 1**: Irmão Vermelho → Rotação + troca cor → Cai nos casos 2/3/4.
    *   **Caso 2**: Irmão Preto + Filhos Pretos → Pinta irmão Vermelho → Sobe `x`.
    *   **Caso 3**: Irmão Preto + Filho "externo" Vermelho → Rotação dupla (zig-zag) + ajuste cores.
    *   **Caso 4**: Irmão Preto + Filho "interno" Vermelho → Rotação simples + ajuste cores → Fim do loop.
    *   Final: Pinta `x` (nova raiz do subconjunto) de Preto.
4.  **Finalização**: Atualiza header (`FUN_1008cc47`), destrói nó removido (`FUN_1008cc5c`), decrementa `size`, retorna nó removido em `param_2`.

---

### 6. Pseudocódigo Limpo (C-Style)

```c
// Definições de tipo (inferência)
typedef struct RBT_Node RBT_Node;
typedef struct RBT_Map  RBT_Map;

struct RBT_Node {
    RBT_Node* left;      // +0
    RBT_Node* parent;    // +4
    RBT_Node* right;     // +8
    void*     value;     // +0xC
    int       color;     // +0x10 (0=Red, 1=Black)
};

struct RBT_Map {
    void*       vtable_or_unused; // +0
    RBT_Node**  header;           // +4 (header->left=root, header->parent=min, header->right=max)
    int         unk_8;            // +8
    int         size;             // +0xC
};

extern RBT_Node* g_RBT_NIL; // DAT_1012bba4

// Helpers (assinaturas inferidas)
void RBT_EnterOp(RBT_Map* map);
void RBT_ExitOp_PreUnlink(RBT_Map* map);
void RBT_UpdateHeader(RBT_Map* map);
void RBT_DestroyNode(RBT_Node* node);

// Rotacoes basicas (inferidas do fixup)
void RBT_RotateLeft(RBT_Map* map, RBT_Node* x);
void RBT_RotateRight(RBT_Map* map, RBT_Node* x);

void __thiscall RBT_Remove(RBT_Map* this, RBT_Node** out_removed_node, RBT_Node* z)
{
    RBT_Node *y, *x, *x_parent, *root_header;
    RBT_Node *min_node, *max_node;

    RBT_EnterOp(this);
    root_header = this->header;

    // 1. Encontrar nó a ser fisicamente removido (y)
    // y = (z tem 2 filhos) ? sucessor(z) : z
    if (z->left == g_RBT_NIL) {
        y = z->right;
    } else if (z->right == g_RBT_NIL) {
        y = z->left;
    } else {
        // Sucessor: mínimo da subárvore direita
        y = z->right;
        while (y->left != g_RBT_NIL) y = y->left;
    }
    x = y; // x é o filho de y que vai subir (pode ser NIL)

    RBT_ExitOp_PreUnlink(this);

    // 2. Splice (Remoção Física)
    if (y == z) {
        // Caso Simples: y == z (0 ou 1 filho)
        // Linka x no lugar de z
        x->parent = z->parent;
        
        if (root_header->parent == z) root_header->parent = x; // Atualiza Min
        else {
            RBT_Node* p = z->parent;
            if (p->left == z) p->left = x;
            else p->right = x;
        }

        // Atualiza Root
        if (root_header->left == z) {
            if (z->right == g_RBT_NIL) root_header->left = z->parent; // z era raiz e só tinha esq? Lógica original complexa.
            else root_header->left = x; // Simplificação: x é o novo root
             // Nota: Original busca max da esq ou min da dir se x for NIL. 
             // Aqui assumimos x != NIL ou header lida com NIL.
        }
        
        // Atualiza Max
        if (root_header->right == z) {
            if (z->left == g_RBT_NIL) root_header->right = z->parent;
            else {
                RBT_Node* tmp = z->left;
                while (tmp->right != g_RBT_NIL) tmp = tmp->right;
                root_header->right = tmp;
            }
        }
    } else {
        // Caso Complexo: y != z (z tem 2 filhos, y é sucessor)
        // 1. Desliga y do pai
        z->left->parent = y; // Filho esq de z vira filho esq de y
        y->left = z->left;

        if (y == z->right) {
            // y é filho direto de z
            y->parent = z->parent;
            y->right = z->right; // z->right == y, então y->right vira x (filho dir de y)
            x->parent = y;
        } else {
            // y está mais embaixo
            y->parent->left = x; // x sobe no lugar de y
            x->parent = y->parent;
            y->right = z->right;
            z->right->parent = y;
            y->parent = z->parent;
        }

        // Liga y no pai de z
        if (root_header->parent == z) root_header->parent = y;
        else {
            RBT_Node* p = z->parent;
            if (p->left == z) p->left = y;
            else p->right = y;
        }
        
        // Troca cor (essencial para fixup)
        int tmp_color = y->color;
        y->color = z->color;
        z->color = tmp_color;
        
        // O nó fisicamente removido é 'z' (agora na posição de 'y')
        x = z; // Variável 'local_c' vira z
    }

    // 3. Fix-Up Rubro-Negro (se nó removido fisicamente era PRETO)
    // No código: if (local_c[4] == 1) -> Preto
    if (x->color == 1 /* BLACK */) {
        RBT_Node* current = x; // 'piVar9' no loop
        
        while (current != root_header->left && current->color == 1) { // Enquanto não raiz e Preto
            RBT_Node* parent = current->parent;
            
            if (current == parent->left) {
                // Current é filho ESQUERDO -> Irmão w = parent->right
                RBT_Node* w = parent->right;
                
                // Caso 1: Irmão Vermelho
                if (w->color == 0 /* RED */) {
                    w->color = 1;        // Preto
                    parent->color = 0;   // Vermelho
                    RBT_RotateLeft(this, parent);
                    w = parent->right;   // Novo irmão
                }
                
                // Caso 2: Irmão Preto + Dois Filhos Pretos
                if (w->left->color == 1 && w->right->color == 1) {
                    w->color = 0;        // Vermelho
                    current = parent;    // Sobe
                    continue;
                }
                
                // Caso 3: Irmão Preto + Filho Direito (externo) Preto (Esquerdo Vermelho)
                if (w->right->color == 1) {
                    w->left->color = 1;  // Preto
                    w->color = 0;        // Vermelho
                    RBT_RotateRight(this, w);
                    w = parent->right;
                }
                
                // Caso 4: Irmão Preto + Filho Direito (externo) Vermelho
                w->color = parent->color;
                parent->color = 1;       // Preto
                w->right->color = 1;     // Preto
                RBT_RotateLeft(this, parent);
                current = root_header->left; // Força fim do loop (break)
            } else {
                // ESPLHADO: Current é filho DIREITO -> Irmão w = parent->left
                RBT_Node* w = parent->left;
                
                // Caso 1: Irmão Vermelho
                if (w->color == 0) {
                    w->color = 1;
                    parent->color = 0;
                    RBT_RotateRight(this, parent);
                    w = parent->left;
                }
                
                // Caso 2: Irmão Preto + Dois Filhos Pretos
                if (w->right->color == 1 && w->left->color == 1) {
                    w->color = 0;
                    current = parent;
                    continue;
                }
                
                // Caso 3: Irmão Preto + Filho Esquerdo (externo) Preto (Direito Vermelho)
                if (w->left->color == 1) {
                    w->right->color = 1;
                    w->color = 0;
                    RBT_RotateLeft(this, w);
                    w = parent->left;
                }
                
                // Caso 4: Irmão Preto + Filho Esquerdo (externo) Vermelho
                w->color = parent->color;
                parent->color = 1;
                w->left->color = 1;
                RBT_RotateRight(this, parent);
                current = root_header->left; // Break
            }
        }
        current->color = 1; // Raiz do subconjunto fica Preta
    }

    // 4. Finalização
    RBT_UpdateHeader(this);
    RBT_DestroyNode(x); // 'local_c' no original (nó fisicamente removido)
    this->size--;
    *out_removed_node = z; // Retorna o nó lógico removido (para user data cleanup?)
    return;
}
```

---

### Notas Finais / Inferências Críticas
1.  **Semântica da Cor**: O código testa `if (node[4] == 1)` para entrar no *fixup*. Em RBT padrão (CLRS), o *fixup* roda se o nó removido era **Black**. Logo: **`1 = Black (Preto)`, `0 = Red (Vermelho)`**. (Marcado no pseudocódigo).
2.  **Header Node**: `this+4` aponta para um nó *header* (sentinela de árvore), não a raiz direta. `header->left` (offset 0) = Root. `header->parent` (offset 4) = Minimum. `header->right` (offset 8) = Maximum.
3.  **`param_2` (out_removed_node)**: Recebe `param_3` (o nó *chave* `z`), não o nó fisicamente desalocado (`local_c`/`x`). Isso sugere que o chamador gerencia o payload do nó `z` (ex: `delete z->value`), enquanto a árvore gerencia a estrutura do nó `x` (que pode ser `z` ou seu sucessor `y`).
4.  **Rotações**: Foram inlinadas no *fixup* (manipulação direta de ponteiros `left`, `right`, `parent` + atualização de `header->left` se root muda). No pseudocódigo limpo, extraí para `RBT_RotateLeft/Right`.