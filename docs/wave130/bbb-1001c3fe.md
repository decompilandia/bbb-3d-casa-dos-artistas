## Relatório de Análise: Função de Rotação de Árvore (Blitz3D/BBB3D)

### 1. Nome Provável
**`RightRotate`** / **`RotacaoDireita`** / **`Tree_RotateRight`**  
*(Inferência: Baseado na manipulação padrão de ponteiros de rotação à direita em Árvores Rubro-Negras ou AVL: promoção do filho esquerdo `Y` no lugar do pai `X`).*

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `Tree*` | `this` / `arvore` | Instância da estrutura da árvore (contém ponteiro para sentinela/NIL no offset 4). |
| Stack `[esp+4]` (`param_2`) | `Node*` | `noX` | Nó `X` sobre o qual a rotação à direita será realizada (o pai que descerá). |

---

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_100facec`** (`Node*`): **Sentinela NIL** (nó nulo compartilhado). Usado para verificar filhos inexistentes e ancorar a raiz.

#### Estrutura `Tree` (`param_1`)
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | ? | (desconhecido) | Possivelmente contador de nós ou flags. |
| `+0x4` | `Node*` | `sentinela` | Ponteiro para o nó sentinela global (`DAT_100facec`). |
| `+0x8`... | ? | ... | Demais campos da árvore. |

#### Estrutura `Node` (Nó da Árvore)
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node*` | `esquerda` | Filho esquerdo. |
| `+0x4` | `Node*` | `pai` | Nó pai. |
| `+0x8` | `Node*` | `direita` | Filho direito. |
| `+0xC`... | ? | `cor` / `dados` | Cor (Rubro-Negra) e payload do jogo (inferência). |

> **Nota Crítica:** A árvore utiliza o truque clássico de **Sentinela**: `sentinela->pai` (offset 4 da sentinela) armazena a **Raiz** da árvore. Isso permite tratar a raiz como filho da sentinela, simplificando a lógica de atualização de pai.

---

### 4. Passo a Passo (Lógica da Rotação à Direita)

A função implementa a rotação padrão **Right-Rotate(X)** onde `Y = X->esquerda`.

1.  **Identificar `Y` (Filho Esquerdo)**
    *   `iVar1 (Y) = noX->esquerda` (Offset 0).
2.  **Mover Subárvore Direita de `Y` para Esquerda de `X`**
    *   `noX->esquerda = Y->direita` (Offset 8).
    *   Se `Y->direita != NIL`: Atualiza `Y->direita->pai = noX`.
3.  **Atualizar Pai de `Y`**
    *   `Y->pai = noX->pai`.
4.  **Conectar `Y` no Lugar de `X` na Árvore**
    *   **Se `noX` era a Raiz** (`noX == arvore->sentinela->pai`):
        *   `arvore->sentinela->pai = Y` (Nova raiz).
    *   **Senão se `noX` era Filho Direito** (`noX == noX->pai->direita`):
        *   `noX->pai->direita = Y`.
    *   **Senão (Era Filho Esquerdo)**:
        *   `noX->pai->esquerda = Y`.
5.  **Finalizar Rotação**
    *   `Y->direita = noX`.
    *   `noX->pai = Y`.

---

### 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo. É uma rotina "leaf" de manipulação de ponteiros de alta performance.
*   Acesso direto à global **`DAT_100facec`** (Sentinela NIL).
*   Acesso ao campo `sentinela` da `Tree` (offset `+4`).

---

### 6. Pseudocódigo Limpo (C++ Style)

```cpp
// Estruturas inferidas (inferência)
struct Node {
    Node* esquerda;   // +0x0
    Node* pai;        // +0x4
    Node* direita;    // +0x8
    // char cor;       // +0xC (inferência: Rubro-Negra)
    // void* dados;    // +0x10...
};

struct Tree {
    // int count;      // +0x0
    Node* sentinela;  // +0x4 (Aponta para DAT_100facec)
    // ...
};

// Global
extern Node* const NIL; // DAT_100facec

// Função: Rotação à Direita (Right Rotate)
// __thiscall: ECX = this (Tree*), Stack = Node* noX
void __thiscall Tree::RightRotate(Tree* this, Node* noX) {
    // 1. Y = Filho esquerdo de X
    Node* noY = noX->esquerda;

    // 2. Transplanta subárvore direita de Y para esquerda de X
    noX->esquerda = noY->direita;
    if (noY->direita != NIL) {
        noY->direita->pai = noX;
    }

    // 3. Atualiza pai de Y para ser o antigo pai de X
    noY->pai = noX->pai;

    // 4. Conecta Y no pai (ou na raiz via sentinela)
    // this->sentinela->pai armazena a RAIZ da árvore
    if (noX == this->sentinela->pai) {          // X era a raiz?
        this->sentinela->pai = noY;             // Y vira nova raiz
    }
    else if (noX == noX->pai->direita) {        // X era filho direito?
        noX->pai->direita = noY;
    }
    else {                                      // X era filho esquerdo
        noX->pai->esquerda = noY;
    }

    // 5. Finaliza ligação Y <-> X
    noY->direita = noX;
    noX->pai = noY;
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D/BBB3D:** O uso de `DAT_100facec` como sentinela global e o armazenamento da raiz em `sentinela->pai` (offset 4) é característico de implementações de containers (Map/Set/Tree) otimizadas em C++ compiladas para esse engine.
*   **Ausência de Balanceamento:** Esta função **apenas rotaciona**. A manutenção da propriedade Rubro-Negra (troca de cores, fix-up) ocorre na função chamadora (`InsertFixup`, `DeleteFixup`, etc.).
*   **Segurança:** Não há checks de `nullptr` além da sentinela; assume-se que `noX` e `noX->esquerda` (`noY`) são válidos (não NIL) ao chamar.