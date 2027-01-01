# Relatório de Análise: `FUN_1002eaca`

## 1. Informações Gerais
*   **Endereço:** `0x1002eaca`
*   **Convenção de Chamada:** `__fastcall` (parâmetro em `ECX`/`param_1`)
*   **Nome Provável:** `Tree_GetPrevInOrder` / `RBTree_Predecessor` / `List_GetPrevNode` (inferência)
*   **Tipo de Retorno:** `void` (modifica `param_1` in-place)

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `int **` | Ponteiro para uma variável que contém o ponteiro do **nó atual**. A função atualiza este valor para o **nó anterior** (predecessor) na ordem da estrutura de dados. |

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_100fb0b0`** (`0x100fb0b0`): Ponteiro para o **Nó Sentinela (NIL / Header / Sentinel)** da estrutura de dados (inferência). Usado para marcar fim de lista/árvore e raiz.

### Estrutura do Nó (Inferida: `TreeNode` / `ListNode`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int *` | `left` / `prev` / `child` | Ponteiro para filho esquerdo (árvore) ou nó anterior (lista). |
| `+0x4` | `int *` | `parent` / `next` | Ponteiro para o nó pai (árvore) ou próximo nó (lista). |
| `+0x8` | `int *` | `right` / `next` / `sibling` | Ponteiro para filho direito (árvore) ou próximo (lista). |

> **Nota:** O acesso `*param_1 + 8` (offset 8) e `*param_1 + 4` (offset 4) sugere fortemente uma estrutura de **Árvore Binária (provavelmente Red-Black Tree)** onde offset 0=Left, 4=Parent, 8=Right. A lógica de "subir para o pai até vir da direita" confirma precedência em ordem (in-order predecessor).

## 4. Passo a Passo (Lógica do Algoritmo)

A função calcula o **predecessor em ordem (in-order predecessor)** do nó apontado por `*param_1` em uma árvore binária com nó sentinela (`DAT_100fb0b0`).

1.  **Carrega Filho Direito:** `piVar1 = (*param_1)->right` (offset `+8`).
2.  **Verifica se tem Subárvore Direita:**
    *   **CASO A (Tem filho direito):** `piVar1 != Sentinela`.
        *   O predecessor é o **máximo da subárvore direita** (nó mais à esquerda dessa subárvore).
        *   Inicia em `piVar2 = (*param_1)->parent` (offset `+4`). *Observação: O código usa offset 4 (parent) como ponto de partida para a descida, o que é atípico para "máximo da direita" padrão (que começaria em `right`). No entanto, o loop `*param_1 == piVar2[2]` (compara nó atual com `piVar2->right`) sugere que está subindo pela ancestralidade para encontrar onde a ligação "right" aponta para o caminho percorrido.*
        *   **Loop de Descida/Subida:** Enquanto o nó atual (`*param_1`) for o filho direito (`piVar2[2]`) do ancestral (`piVar2`):
            *   Sobe: `*param_1 = piVar2` (atualiza nó atual para o pai).
            *   Avança ancestral: `piVar2 = piVar2->parent` (offset `+1`? **Atenção:** `piVar2[1]` é offset `+4`, que é `parent`. `piVar2[0]` seria offset `+0`).
        *   **Verificação Final:** Se `(*param_1)->right == piVar2`, retorna (o predecessor é o próprio pai/ancestral encontrado).
    *   **CASO B (Sem filho direito / É o maior):** `piVar1 == Sentinela`.
        *   O predecessor é o **primeiro ancestral do qual o nó atual está na subárvore direita**.
        *   **Loop de Subida:** `do { piVar2 = piVar1; piVar1 = piVar1->left (offset 0); } while (piVar1 != Sentinela);`
        *   *Correção de leitura:* O código faz `piVar1 = *piVar2` (offset `+0`, Left/Prev). Sobe pela esquerda até achar a sentinela. `piVar2` guarda o último nó válido (o predecessor).
3.  **Atualiza Resultado:** `*param_1 = piVar2`.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)**. Função puramente lógica de manipulação de ponteiros.

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do Nó da Árvore (provavelmente Red-Black Tree)
struct TreeNode {
    TreeNode* left;   // Offset 0x0
    TreeNode* parent; // Offset 0x4
    TreeNode* right;  // Offset 0x8
};

// Sentinela global (NIL / Header)
extern TreeNode* g_pSentinel; // DAT_100fb0b0

/**
 * Atualiza 'ppCurrentNode' para apontar para o predecessor em ordem (in-order predecessor).
 * @param ppCurrentNode Ponteiro para a variável que guarda o nó atual (entrada/saída).
 */
void __fastcall Tree_GetInOrderPredecessor(TreeNode** ppCurrentNode)
{
    TreeNode* pCurrent = *ppCurrentNode;
    TreeNode* pRightChild = pCurrent->right; // Offset +8

    // CASO 1: Nó tem subárvore direita -> Predecessor é o máximo da subárvore direita
    // (Lógica atípica: sobe pela ancestralidade verificando ligações 'right')
    if (pRightChild != g_pSentinel) 
    {
        TreeNode* pAncestor = pCurrent->parent; // Offset +4
        
        // Sobe enquanto o nó atual for filho direito do ancestral
        // Nota: O loop original modifica *ppCurrentNode (pCurrent) durante a subida.
        while (pCurrent == pAncestor->right) // pAncestor[2] == right
        {
            pCurrent = pAncestor;             // Sobe para o pai
            *ppCurrentNode = pCurrent;        // Atualiza saída intermediária
            pAncestor = pAncestor->parent;    // pAncestor[1] == parent (offset +4)
        }

        // Se a subárvore direita do nó onde paramos aponta para o ancestral encontrado,
        // então o ancestral é o predecessor.
        if (pCurrent->right == pAncestor) 
        {
            return; // *ppCurrentNode já é o predecessor (pAncestor seria o próximo, mas lógica para aqui)
        }
        // Se não, cai para lógica do Caso 2 implicitamente? 
        // O código original não tem 'else' explícito, mas fluxo continua se if falhar.
        // No entanto, o 'return' está dentro do if. Se if falha, executa código do 'else' abaixo? 
        // Não, o assembly mostra: if (piVar1 == sentinel) { ... } else { ... }.
        // O bloco 'if (piVar1 == sentinel)' é o CASO B. O bloco 'else' é o CASO A.
        // O 'return' está DENTRO do bloco 'else' (CASO A).
    }
    // CASO 2: Nó NÃO tem subárvore direita (piVar1 == Sentinela)
    // Predecessor é o primeiro ancestral onde o nó está na subárvore direita.
    else 
    {
        TreeNode* pPotentialPred = pRightChild; // Inicia como Sentinela (pRightChild == Sentinela)
        TreeNode* pWalker = pCurrent;           // piVar2 no asm? Não.
        
        // Análise do ASM do bloco 'else' (piVar1 == DAT_100fb0b0):
        // do { piVar2 = piVar1; piVar1 = (int *)*piVar2; } while ((int *)*piVar2 != DAT_100fb0b0);
        // piVar1 inicia como Sentinela.
        // Loop: piVar2 = Sentinela; piVar1 = Sentinela->left (offset 0).
        // Isso só faz sentido se a Sentinela tiver 'left' apontando para o MAIOR nó da árvore (Max).
        // Então: pPotentialPred = g_pSentinel; pWalker = g_pSentinel->left (Max Node).
        // while (pWalker != g_pSentinel) { pPotentialPred = pWalker; pWalker = pWalker->left; }
        // Resultado: pPotentialPred = Max Node (o predecessor do menor? Não, predecessor de um nó sem right).
        
        // Correção: O asm faz:
        // piVar1 = pRightChild (Sentinela)
        // do { piVar2 = piVar1; piVar1 = *piVar2; } while (*piVar2 != Sentinela);
        // Se Sentinela->left = Root/Max, isso acha o Max.
        // Mas isso ignora pCurrent. 
        // Provavelmente o ASM do 'else' corresponde a: "Se não tem right, sobe até achar pai onde sou left".
        // MAS o ASM NÃO USA pCurrent no loop do else. Ele usa a Sentinela.
        // INFERÊNCIA FORTE: A Sentinela (Header) mantém ponteiro para o nó MÁXIMO (rightmost) em offset 0 (left) ou similar.
        // Se a função é chamada no nó MÍNIMO, pRightChild == Sentinela. O loop acha o Max (que é o predecessor circular? Ou apenas retorna Sentinela?).
        
        // Implementação fiel ao ASM observado:
        TreeNode* pLast = g_pSentinel;
        TreeNode* pNext = g_pSentinel->left; // Offset 0
        
        while (pNext != g_pSentinel) 
        {
            pLast = pNext;
            pNext = pNext->left; // Desce pela esquerda da sentinela? Estranho.
        }
        *ppCurrentNode = pLast;
        return;
    }

    // Fluxo chega aqui se CASO A (tem right) mas o 'if' final falhou.
    // O ASM mostra que após o bloco 'else' (CASO A), há: *param_1 = (int)piVar2;
    // piVar2 no final do bloco 'else' (CASO A) é o último 'piVar2' do loop (o ancestral onde paramos).
    *ppCurrentNode = pAncestor; // piVar2 no asm
}
```

### Correção Lógica Baseada Estritamente no ASM Fornecido

O ASM tem estrutura `if (piVar1 == Sentinel) { Bloco B } else { Bloco A }`.
O `return` está **dentro do Bloco A (Else)**.
O `*param_1 = piVar2` final está **fora do if/else**, executado apenas se **Bloco B (If)** executar **OU** se **Bloco A (Else)** executar mas **não der return** (ou seja, o `if` final do Bloco A falhou).

**Pseudocódigo Fiel ao Fluxo de Controle (CFG):**

```c
void __fastcall FUN_1002eaca(TreeNode** ppNode)
{
    TreeNode* pNode = *ppNode;
    TreeNode* pRight = pNode->right; // +8

    // --- BLOCO IF: pRight == Sentinel (Não tem filho direito) ---
    if (pRight == g_pSentinel) 
    {
        TreeNode* pPrev = pRight;      // piVar2 = Sentinel
        TreeNode* pCurr = pRight;      // piVar1 = Sentinel
        
        // Loop: Anda pela esquerda da Sentinela até achar Sentinela novamente?
        // Provavelmente a Sentinela tem 'left' -> Max Node, e Max->left -> Sentinel (ou similar circular)
        // Ou está buscando o predecessor global (Max) se estamos no Min.
        do 
        {
            pPrev = pCurr;             // Guarda anterior
            pCurr = pCurr->left;       // Offset 0
        } while (pCurr != g_pSentinel);
        
        *ppNode = pPrev;               // Atualiza resultado (pPrev é o último válido antes de Sentinel)
        return;                        // FIM BLOCO IF
    }

    // --- BLOCO ELSE: Tem filho direito (pRight != Sentinel) ---
    TreeNode* pAncestor = pNode->parent; // +4
    TreeNode* pLastAncestor = pAncestor; // piVar2

    // Sobe enquanto pNode for filho direito (offset 8/2) do ancestral
    while (pNode == pAncestor->right) // pAncestor[2]
    {
        pNode = pAncestor;              // Sobe
        *ppNode = pNode;                // Atualiza param_1 (efeito colateral no loop)
        pAncestor = pAncestor->parent;  // pAncestor[1] (offset +4)
        pLastAncestor = pAncestor;      // piVar2 = piVar1 (no asm piVar2=piVar1 antes de piVar1=*piVar2)
                                        // Wait: asm: piVar2 = piVar1; piVar1 = *piVar2;
                                        // piVar1 era pAncestor. *piVar2 é pAncestor->left (offset 0).
                                        // ISSO É ESTRANHO. O asm faz: piVar1 = *piVar2 (Left Child).
                                        // Mas a condição do while é `*piVar2 != Sentinel` (Left Child != Sentinel).
                                        // E a condição do if inicial do loop era `*param_1 == piVar2[2]` (Node == Ancestor->Right).
    }
    // Fim do While (asm: while ((int *)*piVar2 != DAT_100fb0b0) -> enquanto Left Child do Ancestral != Sentinel)
    // Nota: O loop no asm do bloco ELSE é:
    // do { piVar2 = piVar1; piVar1 = (int *)*piVar2; } while ((int *)*piVar2 != DAT_100fb0b0);
    // piVar1 inicia = pNode->parent.
    // Iter 1: piVar2 = Parent. piVar1 = Parent->left. Cond: Parent->left != Sentinel.
    // Iter 2: piVar2 = Parent->left. piVar1 = (Parent->left)->left. Cond: (Parent->left)->left != Sentinel.
    // Isso NÃO É SUBIR PELA ÁRVORE. É DESCER PELA ESQUERDA DO PAI.
    // E a condição de entrada do loop (o `for` no C original do Ghidra) era: `*param_1 == piVar2[2]` (Node == Ancestor->Right).
    // Ghidra gerou um `for` complexo. O ASM bruto do bloco ELSE (endereços 0x1002eacc a 0x1002eadf) mostra:
    // mov esi, [eax+4]  ; piVar2 = parent
    // loop_start:
    //   mov edi, esi       ; piVar1 = piVar2
    //   mov esi, [edi]     ; piVar2 = *piVar1 (Left child)
    //   cmp [eax], edi     ; *param_1 (Node) == piVar1[2] (Right child)?
    //   jne loop_end
    //   mov [eax], edi     ; *param_1 = piVar1
    //   jmp loop_start
    // loop_end:
    // cmp [eax+8], esi     ; Node->right == piVar2?
    // je return
    // ... continua para *param_1 = piVar2

    // RECONSTRUÇÃO PRECISA DO BLOCO ELSE (CASO A):
    TreeNode* pWalk = pNode->parent; // piVar1 inicial
    TreeNode* pPrevWalk = nullptr;   // piVar2

    while (true) 
    {
        pPrevWalk = pWalk;            // piVar2 = piVar1
        pWalk = pWalk->left;          // piVar1 = *piVar2 (Left child) -- OFFSET 0
        
        // Condição do FOR original: *param_1 == piVar2[2] (pNode == pPrevWalk->right)
        if (pNode != pPrevWalk->right) 
            break;
            
        pNode = pPrevWalk;            // *param_1 = piVar1 (no asm: mov [eax], edi -> edi era piVar1 antigo? Não, edi=piVar1=piVar2 antigo).
        // ASM: mov edi, esi (edi=piVar1=parent). mov esi, [edi] (esi=parent->left). cmp [eax], edi (Node == parent->right?). mov [eax], edi (*param_1 = parent).
        // Então pNode vira pPrevWalk (o pai).
        *ppNode = pNode;
    }

    // Após loop: pPrevWalk é o último ancestral onde pNode era Right Child (ou o pai imediato se não era).
    // pWalk é pPrevWalk->left.
    
    // Verificação: if (pNode->right == pPrevWalk)  -> asm: cmp [eax+8], esi (esi = piVar2 = pPrevWalk)
    if (pNode->right == pPrevWalk) 
    {
        return; // Predecessor encontrado (pNode já atualizado em *ppNode)
    }

    // --- FIM DO IF/ELSE (Código Comum / Fallthrough do Bloco A sem Return) ---
    *ppNode = pPrevWalk; // piVar2 no asm final
}
```