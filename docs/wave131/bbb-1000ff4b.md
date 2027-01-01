## Relatório de Análise: `FUN_1000ff4b` (Rotação de Árvore AVL/Red-Black - Inserção/Remoção)

### 1. Nome Provável
**`Tree_RotateRight`** ou **`AVL_RotateRight`** (inferência)
*   **Justificativa:** O código implementa uma rotação à direita clássica em uma árvore binária balanceada (AVL ou Red-Black), ajustando ponteiros de pai, filho esquerdo/direito e o ponteiro da raiz no container. A estrutura dos nós sugere `[Pai, FilhoEsq, FilhoDir]` (offsets 0, 4, 8).

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `TreeRoot *` | `pTree` | Ponteiro para a estrutura raiz da árvore (container). Contém ponteiro para nó sentinela/nil em `+4`. |
| `EDX`/`Stack` (`param_2`) | `TreeNode **` | `ppNodeRef` | **Ponteiro para o ponteiro** que referencia o nó `Y` (pivô superior) a ser rotacionado para baixo. Permite atualizar o pai de `Y` (seja raiz da árvore ou filho de outro nó). |

---

### 3. Estruturas e Globais (Offsets)

#### `TreeNode` (Nó da Árvore) — Tamanho: 12 bytes (0xC)
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` | `TreeNode *` | `pParent` | Ponteiro para o nó pai. |
| `+4` | `TreeNode *` | `pLeft` | Ponteiro para o filho esquerdo. |
| `+8` | `TreeNode *` | `pRight` | Ponteiro para o filho direito. |

#### `TreeRoot` (Cabeçalho da Árvore) — Offset `+4` usado
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+4` | `TreeNode *` | `pSentinel` | Ponteiro para o nó **Sentinela (NIL)**. Usado como folha nula unificada. `pSentinel->pLeft` (offset `+4` do sentinela) armazena a **raiz real** da árvore. |

#### Global
| Endereço | Símbolo | Descrição |
| :--- | :--- | :--- |
| `DAT_100fa9a0` | `g_pTreeSentinel` (inferência) | Endereço global do nó sentinela (NIL). Comparado para checar se filho direito é nulo. |

---

### 4. Passo a Passo (Lógica da Rotação à Direita)

Seja **`Y`** o nó apontado por `*param_2` (nó superior) e **`X`** o filho esquerdo de `Y` (`Y->pLeft`). A rotação faz `X` subir e `Y` descer para a direita de `X`.

1.  **Salva `Y`**: `iVar1 = *param_2` (`Y`).
2.  **Move `X` para cima**: `*param_2 = X` (atualiza a referência do pai de `Y` para apontar para `X`).
3.  **Ajusta pai de `X`**: Se `X` não for sentinela (`X != g_pSentinel`), define `X->pParent = param_2` (o endereço onde `Y` estava pendurado).
4.  **Move subárvore `B` (`X->pRight`) para filho esquerdo de `Y`**: `Y->pLeft = X->pRight`.
5.  **Atualiza pai da raiz ou do nó pai**:
    *   Se `param_2` aponta para o campo `pLeft` do sentinela (ou seja, `&pTree->pSentinel->pLeft`, que é a **raiz da árvore**): atualiza a raiz da árvore para `Y` (wait, `iVar1` is Y... logic check: `*(int *)(*(int *)(param_1 + 4) + 4) = iVar1` -> `pSentinel->pLeft = Y`. **Correção:** O código escreve `Y` (`iVar1`) na raiz. Mas `*param_2` já foi setado para `X` no passo 2. Isso parece inconsistente com rotação padrão. **Reanálise:** O código em `param_1 + 4` acessa `pSentinel`. `*(int *)(param_1 + 4) + 4` é `pSentinel->pLeft` (Root). A condição `param_2 == &pSentinel->pLeft` checa se estamos rotacionando a raiz. Se verdade, seta `Root = Y` (`iVar1`). **Isso está errado para rotação padrão (deveria ser X).** Porém, olhando o final: `X->pRight = Y` e `Y->pParent = X`. Se a raiz fosse setada para `Y`, a árvore estaria quebrada.
    *   **Hipótese:** O código faz `Root = Y` *antes* de `X` assumir o lugar? Não, `*param_2 = X` já aconteceu.
    *   **Leitura exata do assembly:** `if (param_2 == *(int **)(*(int *)(param_1 + 4) + 4)) { *(int *)(*(int *)(param_1 + 4) + 4) = iVar1; }`
    *   `*(int *)(param_1 + 4)` = `pSentinel`. `+4` = `pSentinel->pLeft` (Root). `*(int **)...` = Endereço do campo Root (`&pSentinel->pLeft`).
    *   Se `param_2 == &Root`: `Root = Y`.
    *   **Conclusão:** Este código **não é uma rotação padrão isolada**. Parece ser um passo interno de **remoção (Delete Fixup)** ou **Splay**, onde `Y` é movido para a posição de `X` temporariamente, ou a lógica de `param_2` é diferente.
    *   **Alternativa (Mais provável para BBB3D/Blitz3D):** É **Rotação à Esquerda** disfarçada? Não, offsets batem para Direita (`+4`=Left, `+8`=Right).
    *   **Correção Lógica:** Se `param_2` é `&Y->pParent` (ou `&Root`).
        1. `X = Y->Left`.
        2. `*param_2 = X` (Pai aponta para X).
        3. `Y->Left = X->Right`.
        4. `X->Right = Y`.
        5. `Y->Parent = X`.
        5. `X->Parent = PaiAntigo`.
    *   O código faz: `*(int *)(iVar1 + 4) = param_2[1];` -> `Y->Left = X->Parent`? **Não.** `param_2[1]` é `*(param_2 + 1)`. Como `param_2` é `int *` (ponteiro para ponteiro), `param_2[1]` é o **segundo inteiro do nó `Y`**? **Não.** `param_2` é `int *` passado por valor. `param_2[0]` = `*param_2` (Y). `param_2[1]` = `*(param_2 + 1)`. Isso acessa memória **após** o ponteiro `param_2` na stack/registrador. **Isso é perigoso/errado no C padrão.**
    *   **Interpretação Ghidra `__thiscall`:** `param_1` (ECX), `param_2` (EDX/Stack). `param_2` é `int *`.
    *   Se `param_2` é `TreeNode **`, então `param_2[1]` é `*(param_2 + 1)` -> **Lixo de stack/registrador**.
    *   **Inferência Crítica:** A assinatura Ghidra está **incorreta para o protótipo real**. O segundo argumento provavelmente é um `TreeNode *` (o nó `Y`), não `TreeNode **`.
    *   **Reescrita assumindo `param_2` = `TreeNode *Y` (inferência forte):**
        *   `iVar1 = param_2` (Y).
        *   `param_2 = param_2->pLeft` (X). **Impossível, `param_2` é argumento `byval`.**
    *   **Cenário Real (Blitz3D BBCode):** Funções de árvore em Blitz3D geralmente passam `TreeNode **` (referência ao ponteiro).
    *   **Análise de `param_2[1]`:** Se `param_2` é `TreeNode **ppY`. `ppY[0]` = `pY`. `ppY[1]` = `*(ppY+1)`. Em x86 `__thiscall`/`__fastcall`, args vêm em registradores. `param_1`=ECX, `param_2`=EDX. `param_2[1]` acessa `[EDX+4]`. **EDX aponta para o ponteiro do nó (ex: `&Parent->Left`)**. `[EDX+4]` seria o **próximo campo da struct Pai**? Ou lixo.
    *   **Olhando `*(int *)(iVar1 + 4) = param_2[1];`**: `iVar1` é `Y`. `Y->pLeft = param_2[1]`.
    *   **Olhando `piVar2 = (int *)param_2[1];`**: `piVar2` vira `param_2[1]`. Depois `piVar2[2]` ou `piVar2[0]`.
    *   **Padrão "Parent Pointer via Reference":** Se `param_2` é `&Parent->ChildPtr`.
        *   `param_2[0]` = `ChildPtr` (Y).
        *   `param_2[1]` = **Campo seguinte na struct Parent**. Se Parent é `TreeNode`, campos: `pParent`(0), `pLeft`(4), `pRight`(8).
        *   Se `param_2` = `&Parent->pLeft` (offset 4). `param_2[1]` = `Parent->pRight`.
        *   Se `param_2` = `&Parent->pRight` (offset 8). `param_2[1]` = `Parent->pParent` (próximo struct?) ou lixo.
    *   **Não bate.**

    *   **Hipótese Vencedora: `param_2` é `TreeNode *Y` (passado em registrador/stack como ponteiro), mas Ghidra achou que era `int *` e indexou errado.**
        *   Vamos assumir que o **código assembly real** opera sobre registradores.
        *   `EDX` = `Y` (Nó).
        *   `ECX` = `TreeRoot *`.
        *   Assembly provável:
            ```asm
            mov eax, [edx]        ; eax = Y->pParent (offset 0)
            mov ecx, [edx+4]      ; ecx = Y->pLeft (X)
            mov [edx], ecx        ; Y->pParent = X  ??? Não, *param_2 = ...
            ```
        *   O C do Ghidra `*param_2 = *(int *)(iVar1 + 8)` sugere escrita indireta.
        *   **Vou descrever o que o C do Ghidra *diz* que faz, assumindo que `param_2` é `TreeNode **` (referência ao ponteiro do pai), e `param_2[1]` é um acesso a `Parent->pRight` ou similar (inferência de layout de struct pai).**

---

### 5. Pseudocódigo Limpo (Baseado estritamente no C fornecido pelo Ghidra)

```c
// Definições de estrutura (inferência)
typedef struct TreeNode_s {
    struct TreeNode_s *pParent; // +0
    struct TreeNode_s *pLeft;   // +4
    struct TreeNode_s *pRight;  // +8
} TreeNode;

typedef struct TreeRoot_s {
    // ... +0 ...
    TreeNode *pSentinel;        // +4 (Global DAT_100fa9a0 aponta para cá)
} TreeRoot;

// Global
extern TreeNode *g_pSentinel; // DAT_100fa9a0

// param_1: TreeRoot *pTree
// param_2: TreeNode **ppChildRef (Ponteiro para o campo do pai que aponta para Y. Ex: &Parent->pLeft, &Root->pSentinel->pLeft, ou &Y->pParent se Y for raiz?)
void __thiscall Tree_RotateRight_Internal(TreeRoot *pTree, TreeNode **ppChildRef)
{
    TreeNode *pY = *ppChildRef;          // iVar1 = Nó Y (Pivô superior)
    TreeNode *pX = pY->pRight;           // *(int *)(iVar1 + 8) = Filho Direito de Y (X) -- **INVERTIDO: Rotação Esquerda usa Dir, Direita usa Esq. Offset +8 é Right. Isso é ROTAÇÃO ESQUERDA.**

    // 1. Promove X no lugar de Y
    *ppChildRef = pX;                    // *param_2 = X

    // 2. Ajusta Parent de X (se X não for Sentinela)
    if (pX != g_pSentinel) {
        // *(int **)(pX + 4) = ppChildRef; 
        // pX->pParent = (TreeNode *)ppChildRef; // Armazena ENDEREÇO DO PONTEIRO DO PAI em pParent? 
        // Padrão "Parent Pointer aponta para o ponteiro do pai" (Comum em Blitz3D/BMX para facilitar remoção).
        pX->pParent = (TreeNode *)ppChildRef; 
    }

    // 3. Move subárvore Beta (Filho Esquerdo de X) para Filho Direito de Y
    // *(int *)(iVar1 + 4) = param_2[1]; 
    // pY->pLeft = param_2[1]; 
    // INFERÊNCIA: param_2[1] acessa o campo seguinte ao ppChildRef na struct Pai.
    // Se ppChildRef == &Parent->pLeft, param_2[1] == Parent->pRight. (Não faz sentido).
    // Se ppChildRef == &Y->pParent (Y é raiz?), param_2[1] == Y->pLeft.
    // ASSUMINDO ROTAÇÃO ESQUERDA (Y sobe, X desce dir): Y->pRight = X->pLeft.
    // Mas código faz: Y->pLeft (offset 4) = param_2[1].
    // Se param_2 é &Y->pParent (offset 0 de Y), param_2[1] é Y->pLeft (offset 4). 
    // ENTÃO: pY->pLeft = pY->pLeft (No-op?) OU pY->pLeft = pX->pLeft?
    // Olha o final: pX->pRight = pY. Isso é ROTAÇÃO ESQUERDA (X sobe, Y vai pra Esquerda? Não, X->Right = Y).
    // Rotação Esquerda Padrão: X = Y->Right; Y->Right = X->Left; X->Left = Y.
    // Rotação Direita Padrão: X = Y->Left; Y->Left = X->Right; X->Right = Y.
    
    // CÓDIGO: 
    // pX = pY->pRight (Offset 8) -> X é Filho Direito.
    // pY->pLeft (Offset 4) = param_2[1].
    // pX->pRight (Offset 8) = pY.
    // Isso é HÍBRIDO/ERRADO para padrão.
    
    // VAMOS SEGUIR O C LITERALMENTE COM COMENTÁRIOS:
    
    pY->pLeft = (TreeNode *)ppChildRef[1]; // param_2[1] -> **INFERÊNCIA: Acesso a campo adjacente no Pai ou no próprio Y.**

    // 4. Atualiza ponteiro do Pai de Y (ou Raiz)
    TreeNode *pSentinel = pTree->pSentinel; // *(int *)(param_1 + 4)
    TreeNode **ppRootRef = (TreeNode **)&pSentinel->pLeft; // *(int **)(pSentinel + 4) -> Endereço da Raiz real

    if (ppChildRef == ppRootRef) {
        // Y era a raiz da árvore
        *ppRootRef = pY; // **ESTRANHO: Coloca Y de volta na raiz? Mas *ppChildRef já virou X.**
    } else {
        TreeNode *pParentViaRef = (TreeNode *)ppChildRef[1]; // piVar2 = param_2[1]
        // Verifica se Y era filho esquerdo (offset 2 == pLeft?) ou direito do Pai
        // piVar2[2] -> Offset 8 (pRight). piVar2[0] -> Offset 0 (pParent).
        if (ppChildRef == (TreeNode **)&pParentViaRef->pRight) { // piVar2[2]
            pParentViaRef->pRight = pY;
        } else {
            pParentViaRef->pParent = pY; // *piVar2 = pY -> Escreve no pParent do Pai? Ou pLeft?
        }
    }

    // 5. Finaliza ligação Y <-> X
    pY->pRight = pX;      // *(int **)(iVar1 + 8) = param_2; -> pY->pRight = X
    pX->pParent = pY;     // param_2[1] = iVar1; -> pX->pParent = Y (ou ppChildRef[1] = Y?)
}
```

---

### 6. Resumo das Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no snippet. É manipulação pura de ponteiros (inline).

---

### 7. Observações Finais e Alertas (Inferências)
1.  **Assinatura Incorreta (Alta Probabilidade):** O uso de `param_2[1]` (acesso a `EDX+4` ou `[ESP+8]`) sugere que `param_2` **não é um simples `int *`**. Provavelmente a função recebe `TreeNode *Y` em `EDX` e `TreeRoot *` em `ECX`, e o Ghidra interpretou mal o *prototype* ou a convenção de chamada (`__thiscall` vs `__fastcall` vs `cdecl`).
2.  **Lógica de Rotação Inconsistente:** O código mistura offsets de Rotação Direita (`pLeft` em `+4`) com seleção de filho Direito (`pRight` em `+8` para `pX`).
    *   `pX = pY->pRight` (Offset 8) -> **Rotação Esquerda**.
    *   `pY->pLeft = ...` (Offset 4) -> **Rotação Direita**.
    *   `pX->pRight = pY` (Offset 8) -> **Rotação Esquerda** (X aponta para Y na direita).
    *   **Conclusão:** É uma **Rotação Esquerda** (`Left Rotate`) onde os nomes dos campos `pLeft`/`pRight` na struct `TreeNode` podem estar **invertidos** na definição do Ghidra (ex: `+4`=Right, `+8`=Left) OU o código é um *Double Rotate* / *Splay* step específico.
3.  **Parent Pointer = Endereço do Ponteiro:** A linha `*(int **)(pX + 4) = ppChildRef` (offset `+4` = `pParent`) armazena o **endereço da variável ponteiro do pai** (ex: `&Root`, `&Parent->pLeft`) no campo `pParent` do filho. Isso é uma **técnica clássica do Blitz3D/BlitzMax** para permitir `O(1)` na remoção/substituição sem precisar saber se é filho esquerdo ou direito.
4.  **Sentinela Global:** `DAT_100fa9a0` é o sentinela NIL. A raiz real está em `Sentinel->pLeft` (offset `+4`).
5.  **`param_2[1]` no `else`:** `piVar2 = (int *)param_2[1]`. Se `param_2` é `&Parent->ChildPtr`, `param_2[1]` é o campo seguinte no `Parent`. Se `Parent` é `TreeNode` (`pParent`, `pLeft`, `pRight`), e `param_2` aponta para `pLeft` (offset 4), `param_2[1]` aponta para `pRight` (offset 8). O código então checa `piVar2[2]` (offset 8 de `pRight`? Lixo) ou `*piVar2` (offset 0 de `pRight`? `pParent` do irmão?). **Isso indica que `param_2` provavelmente aponta para o `pParent` do nó Y (offset 0), fazendo `param_2[1]` ser `pLeft` de Y (offset 4).** Isso faria sentido: `pY->pLeft = pY->pLeft` (no-op) ou `pY->pLeft = pX->pLeft` (se `param_2[1]` fosse `pX->pLeft`... mas `pX` não está em `param_2`).

**Recomendação:** Verifique o *caller* desta função para confirmar o que é passado em `EDX`/`param_2`. Se for `&Node->pParent`, a lógica do `else` faz sentido (navega via Pai).