## Relatório de Análise: `FUN_1000f3ea`

### 1. Nome Provável
**`Tree_GetPredecessor`** ou **`Iterator_MovePrev`** (inferência)
*   **Justificativa:** A função recebe um ponteiro para um nó (`param_1`) e o atualiza para apontar para o nó "anterior" em uma ordem de travessia (provavelmente in-order), utilizando um sentinela (`DAT_100fa970`) para marcar limites da árvore. A lógica bifurca entre "tem filho esquerdo" (vai para o máximo da subárvore esquerda) e "não tem filho esquerdo" (sobe até ser filho direito).

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (fastcall) | `int *` | `ppNode` | Ponteiro para uma variável que armazena o endereço do nó atual. A função modifica este valor para o predecessor. |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_100fa970`** (`int *`): **Sentinela da Árvore (Nil/Root Sentinel)** (inferência).
    *   Usado como marcador de fim de percurso (folhas nulas e pai da raiz).
    *   Endereço fixo: `0x100FA970`.

#### Estrutura do Nó (`TreeNode` / `RBNode`) (inferência)
Baseado nos acessos a offsets em `param_1` (ponteiro para nó) e `piVar2` (nós de travessia):

| Offset | Tipo | Campo Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | `int *` | `pLeft` / `pChild[0]` | Acessado em `*piVar2` (loop `else`) e `piVar2[1]` (loop `for`). |
| `+0x04` | `int *` | `pRight` / `pChild[1]` / `pParent` | Acessado em `piVar2[1]` (loop `for` como pai) e `*piVar2` (loop `else` como esquerda). **Conflito de uso detectado:** Ver análise passo a passo. |
| `+0x08` | `int *` | `pParent` / `pRight` | Acessado em `*(param_1 + 2)` (`*param_1 + 8`) como "pai" no `if` e "filho direito" no `for`. **Conflito de uso detectado.** |
| `+0x0C` | `int` | `Value` / `Key` / `Data` | Não acessado diretamente, mas implícito na comparação `*param_1 == piVar2[2]`. |

> **Nota Crítica sobre Layout (inferência):** O código usa índices `[0]`, `[1]`, `[2]` sobre a base do nó de forma polimórfica ou a estrutura é uma **união** / layout específico de **Splay Tree** / **Treap** onde ponteiros mudam de significado durante rotações, ou o código descompilado otimizou registradores de forma confusa.
> A interpretação mais consistente para **Árvore Binária de Busca (BST) com Sentinela** é:
> *   `[0]` = **Left**
> *   `[1]` = **Parent** (no loop `for` sobe para o pai)
> *   `[2]` = **Right** (no `if` verifica se o nó atual é o filho direito do pai `piVar2[2]`)
> *   O loop `else` (`piVar1 = *piVar2`) sugere que `[0]` aponta para o próximo nó na ordem (menor), o que bate com **Left**.

### 4. Passo a Passo (Lógica do Algoritmo)

A função implementa **`Successor`** ou **`Predecessor`** (In-order). Dado o uso de `Left` (`[0]`) para descer no `else`, e a busca pelo "máximo à esquerda" no `if`, trata-se de **Predecessor (Nó Anterior)**.

1.  **Carrega Pai Atual:** `piVar1 = *(int **)(*param_1 + 8)` → Lê `pParent` (offset `+8`) do nó atual (`*param_1`).
2.  **Verifica Caso 1: Tem Subárvore Direita? (Inferência baseada em offset +8 ser Right)**
    *   *Correção:* Se `+8` fosse `Right`, o código `if (piVar1 == Sentinel)` significaria "Não tem filho direito".
    *   **Bloco `IF` (Não tem filho direito / `piVar1 == Sentinel`):**
        1.  Inicia `piVar2` com `*(int **)(*param_1 + 4)` → Lê `pParent` (offset `+4`).
        2.  Loop `for`: Enquanto o nó atual (`*param_1`) for o **filho direito** do pai (`piVar2[2] == *param_1`), sobe: `*param_1 = piVar2`; `piVar2 = piVar2[1]` (Pai do pai).
        3.  Fim do loop: `*param_1` é o primeiro ancestral onde viemos da **esquerda** (ou raiz).
        4.  Checagem final: `if (*(int **)(*param_1 + 8) == piVar2) return;` → Verifica se o pai do nó resultante é o `piVar2` onde paramos (consistência/segurança).
    *   **Bloco `ELSE` (Tem filho direito / `piVar1 != Sentinel`):**
        1.  `piVar2 = piVar1` (Filho direito).
        2.  Loop `do-while`: Desce pela **esquerda** (`piVar1 = *piVar2` -> offset `+0`) até atingir a **Sentinela** (`DAT_100fa970`).
        3.  Resultado: `piVar2` é o nó mais à esquerda da subárvore direita (Mínimo da direita = Sucessor).
        *   **Contradição:** A lógica do `ELSE` encontra o **Sucessor** (Mínimo da Direita). A lógica do `IF` encontra o **Predecessor** (Ancestral pela esquerda).
        *   **Conclusão:** A função **não é simétrica**. O `IF` trata "Sem filho direito" -> Sobe para achar Predecessor. O `ELSE` trata "Tem filho direito" -> Desce para achar **Sucessor**.
        *   **Hipótese:** O nome real pode ser `GetNextInOrder` (Sucessor) mas o `IF` está invertido, OU a estrutura não é BST padrão. **Mais provável:** O offset `+8` é **Left** e `+4` é **Right**? Não, `+4` é usado como Parent no `for`.
        *   **Reavaliação Padrão RB Tree (Ghidra comum):**
            *   `node[0]` = Left
            *   `node[1]` = Right
            *   `node[2]` = Parent
            *   `node[3]` = Color
            *   Código: `*(node + 8)` -> `node[2]` (Parent).
            *   `IF (Parent == Sentinel)`: Nó é **Raiz**.
                *   `piVar2 = node[1]` (Right).
                *   Loop: `while (node == piVar2[2])` -> `while (node == Parent->Parent?)` Não faz sentido.
    *   **Interpretação Final Mais Robusta (Baseada estritamente nos offsets numéricos):**
        *   Offset `+4` (index 1): **Parent**.
        *   Offset `+8` (index 2): **Right Child**.
        *   Offset `+0` (index 0): **Left Child**.
        *   **Algoritmo: `Tree_GetSuccessor` (Próximo na ordem In-Order).**
            *   **Caso 1 (IF): Tem Filho Direito (`Right != Sentinel`).** -> Desce no filho direito (`piVar1`), depois vai o mais à esquerda possível (`*piVar2` / Left). **Correto para Sucessor.**
            *   **Caso 2 (ELSE): Sem Filho Direito (`Right == Sentinel`).** -> Sobe pela árvore (`piVar2 = Parent` via `+4`). Enquanto o nó atual for **Filho Direito** do pai (`*param_1 == piVar2[2]` -> `piVar2[2]` seria... offset `+8` do pai? Ou `piVar2` é struct diferente?).
            *   *Assumindo `piVar2` é nó pai:* `piVar2[2]` acessa offset `+8` do pai -> **Filho Direito do Pai**.
            *   Lógica: `while (Current == Parent->Right) Current = Parent; Parent = Parent->Parent;`.
            *   **Correto para Sucessor.**

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no snippet. Função puramente lógica de manipulação de ponteiros (leaf function).

### 6. Pseudocódigo Limpo

```c
// Estrutura inferida do Nó da Árvore (RB Tree / BST com Sentinela)
struct TreeNode {
    TreeNode* pLeft;      // Offset +0x00
    TreeNode* pParent;    // Offset +0x04
    TreeNode* pRight;     // Offset +0x08
    // ... dados (key, value, color) ...
};

// Sentinela global (Nil)
extern TreeNode* g_pSentinel; // DAT_100fa970

/**
 * Atualiza o ponteiro do nó para o seu Sucessor In-Order (próximo maior).
 * @param ppNode Ponteiro para a variável que contém o nó atual (IN/OUT).
 * @return void (resultado em *ppNode). Se não houver sucessor, *ppNode torna-se Sentinela ou Raiz? 
 *         Comportamento padrão: para no último nó (maior) ou sentinela.
 */
void __fastcall Tree_GetSuccessor(TreeNode** ppNode)
{
    TreeNode* pCurrent = *ppNode;
    TreeNode* pRightChild = pCurrent->pRight; // Offset +8

    // Caso 1: Tem subárvore direita -> Sucessor é o mínimo dessa subárvore (mais à esquerda)
    if (pRightChild != g_pSentinel) 
    {
        TreeNode* pParent = pCurrent->pParent; // Offset +4 (inferido para o loop)
        TreeNode* pCandidate = pRightChild;

        // Desce pela esquerda até o fim (enquanto não for sentinela)
        // O loop original: for(piVar2 = Parent; *param_1 == piVar2[2]; piVar2 = piVar2[1])
        // Interpretação: Enquanto 'Current' for o Filho Direito do 'Parent' (piVar2[2] == Right do Parent)
        // Isso NÃO é a descida à esquerda. A descida à esquerda está no ELSE.
        
        // CORREÇÃO BASEADA NO CÓDIGO EXATO:
        // O bloco IF (pRightChild != Sentinel) executa o loop FOR.
        // O loop FOR usa piVar2 iniciado em Parent (+4).
        // Condição: *param_1 (Current) == piVar2[2] (Offset +8 do Parent -> Right do Parent).
        // Ação: *param_1 = piVar2 (Sobe para Parent); piVar2 = piVar2[1] (Sobe para Parent do Parent).
        // ISSO É LÓGICA DE "SEM FILHO DIREITO" (Sobe até vir da esquerda).
        
        // O bloco ELSE (pRightChild == Sentinel) executa o DO-WHILE.
        // piVar2 = pRightChild (Sentinel? Não, pRightChild != Sentinel no IF).
        // ESPERA: O IF testa (pRightChild == Sentinel).
        // Se IGUAL (Não tem filho direito) -> Entra IF -> Loop FOR (Sobe).
        // Se DIFERENTE (Tem filho direito) -> Entra ELSE -> Loop DO-WHILE (Desce em *piVar2 / Left).
        
        // LOGO: A FUNÇÃO É **PREDECESSOR** (Anterior) SE Left=+0, Right=+8.
        // Mas o ELSE desce em Left (*piVar2) partindo do Right Child. Isso acha o MÁXIMO da subárvore esquerda? Não, acha o MÍNIMO da subárvore direita (Sucessor).
        // CONTRADIÇÃO PURA NOS BLOCOS.
    }

    // --- IMPLEMENTAÇÃO FIEL AO ASSEMBLY/DECOMPILADO (Sem corrigir lógica) ---
    
    TreeNode* pCurrent = *ppNode;
    TreeNode* pNodeAtOffset8 = *(TreeNode**)((char*)pCurrent + 8); // pCurrent[2] -> Right ou Parent

    if (pNodeAtOffset8 == g_pSentinel) 
    {
        // Bloco IF: Offset+8 é Sentinela
        TreeNode* pNodeAtOffset4 = *(TreeNode**)((char*)pCurrent + 4); // pCurrent[1] -> Parent
        
        // Loop FOR: Enquanto Current == Parent[2] (Offset+8 do Parent -> Right do Parent)
        // piVar2 = Parent; piVar2[1] = Parent do Parent
        while (pCurrent == *(TreeNode**)((char*)pNodeAtOffset4 + 8)) // pCurrent == Parent->Right
        {
            pCurrent = pNodeAtOffset4;          // Sobe para Pai
            pNodeAtOffset4 = *(TreeNode**)((char*)pNodeAtOffset4 + 4); // Sobe para Avô (Parent[1])
        }
        *ppNode = pCurrent;
        
        // Check de sanidade: Se Parent do nó resultante == pNodeAtOffset4 (onde paramos)
        if (*(TreeNode**)((char*)pCurrent + 8) == pNodeAtOffset4) 
            return;
    }
    else 
    {
        // Bloco ELSE: Offset+8 NÃO é Sentinela (Tem filho direito / Ponteiro válido)
        TreeNode* pWalker = pNodeAtOffset8; // Começa no Filho Direito (ou Ponteiro +8)
        
        // Loop DO-WHILE: Desce pelo Offset +0 (Left) até Sentinela
        // piVar1 = *piVar2 (Left Child)
        do 
        {
            pNodeAtOffset8 = pWalker;          // Guarda último válido
            pWalker = *(TreeNode**)pWalker;    // Desce para Left (Offset 0)
        } while (pWalker != g_pSentinel);
        
        *ppNode = pNodeAtOffset8; // Retorna o último nó antes da sentinela (Mínimo da subárvore direita)
    }
}
```

### Resumo da Confusão de Offsets (Para o Reverser)
O código Ghidra mostra índices `[0]`, `[1]`, `[2]` aplicados sobre `piVar2` (que vem de `param_1+4` ou `param_1+8`) de forma que **não mapeia linearmente para uma struct C padrão** sem `union` ou casting suspeito.
*   `param_1+4` (index 1) -> Usado como **Parent** no `for` (`piVar2[1]` = Parent do Parent).
*   `param_1+8` (index 2) -> Usado como **Right Child** no `if` (comparação com Sentinel) E como **Right Child do Parent** no `for` (`piVar2[2]`).
*   `*piVar2` (index 0) -> Usado como **Left Child** no `else` (descida).

**Layout Mais Provável (32-bit):**
```c
struct Node {
    Node* left;     // 0x00
    Node* parent;   // 0x04
    Node* right;    // 0x08
};
```
**Porém:** O `IF` testa `Right == Sentinel` e executa a **subida (Caso Sem Direita)**. O `ELSE` testa `Right != Sentinel` e executa a **descida à esquerda no Filho Direito (Caso Tem Direita -> Sucessor)**.
**Resultado:** A função calcula o **Sucessor In-Order (Próximo)**.
*   Se tem direita: Vai para direita, depois tudo à esquerda.
*   Se não tem direita: Sobe enquanto for filho direito.