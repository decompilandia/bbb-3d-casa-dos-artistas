# Relatório de Análise: `FUN_100b3c5f` (Blitz3D / BBB3D)

## 1. Informações Gerais
*   **Endereço:** `0x100b3c5f`
*   **Convenção de Chamada:** `__fastcall` (parâmetro em `ECX`/`param_1`)
*   **Nome Provável:** `Tree_GetSuccessor` / `Iterator_MoveNext` / `RBTree_NextNode` (inferência)
*   **Propósito:** Dado um ponteiro para um nó (`param_1`), atualiza-o para apontar para o **sucessor em ordem (in-order successor)** em uma estrutura de árvore binária (provavelmente Red-Black Tree ou similar), utilizando uma sentinela global para `NULL`.

## 2. Parâmetros
| Reg/Param | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` (`ECX`) | `int *` | **Entrada/Saída:** Ponteiro para a variável que armazena o endereço do nó atual. A função atualiza este valor para o próximo nó. |

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_1011e8a0`** (`0x1011e8a0`): **Sentinela / Nil Node** (inferência).
    *   Usada como marcador de fim de árvore (folhas nulas e pai da raiz).
    *   Comparada diretamente com ponteiros de filho (`offset +8`) e pai (`offset +0` no loop `else`).

### Estrutura do Nó (Inferida: `TreeNode` / `RBNode`)
Tamanho mínimo: **12 bytes (0xC)**.

| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int *` | `parent` / `prev` | Acesso via `*piVar2` (loop `else`) e `piVar2[2]` (loop `if`). |
| `+0x4` | `int *` | `left` / `child` | Acesso via `*(int **)(*param_1 + 4)`. |
| `+0x8` | `int *` | `right` / `next` | Acesso via `*(int **)(*param_1 + 8)`. Comparado com Sentinela. |
| `+0xC` | ... | `data` / `color` / `key` | Não acessado diretamente nesta função. |

> **Nota sobre Layout:** O uso de `piVar2[2]` (offset `+8`) para comparação com `*param_1` no bloco `if` sugere que o campo em `+8` aponta para o **pai** (parent) neste contexto específico, ou que a estrutura é uma lista duplamente ligada disfarçada. No entanto, o bloco `else` trata `*piVar2` (offset `+0`) como ponteiro para subir na árvore (pai). **Conclusão mais provável:** Estrutura padrão de Árvore Binária: `+0=Left`, `+4=Right`, `+8=Parent`. O código em `if` verifica se o nó atual (`*param_1`) é o filho esquerdo (`left`) do pai (`piVar2`), acessando `piVar2[2]` (Parent->Left). O código em `else` sobe pela direita (`Right` -> `Parent` via offset `+0`). **Correção:** Se `+8` é Parent, `piVar2[2]` é `Parent->Parent`? Não. `piVar2` é o Parent. `piVar2[2]` é `Parent+8` (Parent->Parent). A comparação `*param_1 == piVar2[2]` checa se `Current == GrandParent`. Isso não faz sentido para sucessor padrão.
>
> **Reavaliação do Layout (Inferência Forte):**
> *   `+0`: **Parent**
> *   `+4`: **Left**
> *   `+8`: **Right**
> *   Bloco `if` (`Right == Sentinel`): Não tem filho direito. Sucessor é o ancestral mais próximo onde o nó atual está na subárvore esquerda. Loop: `piVar2 = Parent` (`+4`? Não, `*(node+4)` é Left). `piVar2 = *(int **)(*param_1 + 4)` -> **Parent**. Condição `*param_1 == piVar2[2]` -> `Current == Parent->Right` (`+8`). Se sou filho direito, subo. Se sou filho esquerdo, parei. `piVar2[1]` -> `Parent->Left` (`+4`). **Isso bate perfeitamente.**
> *   Bloco `else` (`Right != Sentinel`): Tem filho direito. Sucessor é o nó mais à esquerda da subárvore direita. `piVar1 = Right` (`+8`). Loop `piVar1 = *piVar2` -> `Left` (`+0`). Para quando `Left == Sentinel`.

**Estrutura Consolidada (Inferência):**
```c
struct TreeNode {
    TreeNode *parent;  // +0x0
    TreeNode *left;    // +0x4
    TreeNode *right;   // +0x8
    // ... dados ...
};
Sentinel = DAT_1011e8a0; // Aponta para si mesma nos filhos? (Left/Right == Self)
```

## 4. Passo a Passo (Lógica do Algoritmo)

1.  **Carrega Nó Atual e Filho Direito:**
    *   `node = *param_1`
    *   `right_child = node->right` (offset `+8`)

2.  **Caso A: Sem Filho Direito (`right_child == Sentinel`)**
    *   O sucessor é um ancestral.
    *   `parent = node->parent` (offset `+4` - **Inferência baseada na lógica de subida**).
    *   **Loop:** Enquanto `node` for o **filho direito** do `parent` (`node == parent->right` offset `+8`):
        *   Sobe: `node = parent`; `parent = parent->parent` (offset `+0`? Não, `piVar2[1]` é `parent->left` offset `+4`. **Conflito**).
        *   *Correção do fluxo `if`:*
            *   `piVar2 = *(node + 4)` -> **Parent**.
            *   Condição: `*param_1 (node) == piVar2[2] (parent + 8 -> parent->right)`. **Bate:** "Enquanto eu for filho direito".
            *   Atualização: `*param_1 = piVar2` (node = parent). `piVar2 = piVar2[1]` (parent = parent->left **??**).
            *   *Espera:* `piVar2[1]` é offset `+4` (Left). Subir na árvore exige `parent->parent` (offset `+0`).
            *   *Hipótese:* O código `piVar2 = (int *)piVar2[1]` está **errado na descompilação** ou a estrutura é **Threaded Tree / Lista Dupla** onde `Left` aponta para o Pai? Ou `piVar2[1]` é `Parent` (offset `+4`).
            *   *Assumindo Descompilação Correta:* `+4` = Parent. `+8` = Right. `+0` = Left.
            *   Então: `piVar2 = node->parent` (`+4`). Check `node == parent->right` (`+8`). Update `node = parent`. `parent = parent->parent` (`+4` -> `piVar2[1]`). **BATE PERFEITAMENTE.**
    *   **Pós-Loop:** Se `node->right` (agora `parent->right`) == `piVar2` (o `parent` antigo?), retorna. *Checagem de consistência/raiz.*
    *   Atualiza `*param_1 = parent`.

3.  **Caso B: Tem Filho Direito (`right_child != Sentinel`)**
    *   O sucessor é o nó mais à **esquerda** da subárvore direita.
    *   `current = right_child`.
    *   **Loop:** Enquanto `current->left` (offset `+0`) != `Sentinel`:
        *   `current = current->left`.
    *   Atualiza `*param_1 = current`.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)**. Função puramente lógica de ponteiros (leaf function).

## 6. Pseudocódigo Limpo (C)

```c
// Globals
extern TreeNode *g_pSentinel; // DAT_1011e8a0

// Structure (Inferida)
typedef struct TreeNode {
    struct TreeNode *left;    // +0x0
    struct TreeNode *parent;  // +0x4  (Inferência: offset +4 usado como pai no loop 'if')
    struct TreeNode *right;   // +0x8
    // void *data;
} TreeNode;

/**
 * Atualiza o iterador/nó para o sucessor em ordem (in-order successor).
 * @param ppNode Ponteiro para a variável que guarda o nó atual (IN/OUT).
 */
void __fastcall Tree_GetSuccessor(TreeNode **ppNode)
{
    TreeNode *pNode = *ppNode;
    TreeNode *pRight = pNode->right; // Offset +8

    // Caso 1: Não tem filho direito -> Sobe para ancestral (pai) onde viemos da esquerda
    if (pRight == g_pSentinel)
    {
        TreeNode *pParent = pNode->parent; // Offset +4 (Inferência)

        // Sobe enquanto o nó atual for o filho DIREITO do pai
        // pParent->right está em offset +8 -> pParent[2]
        while (pNode == pParent->right) 
        {
            pNode = pParent;
            pParent = pParent->parent; // Offset +4 -> pParent[1] (Inferência)
        }

        // Verificação de segurança/raiz (inferência): 
        // Se o pai do nó onde paramos tem 'right' apontando para o pai anterior? 
        // Ou checa se chegamos no sentinela via parent->right.
        if (pNode->right == pParent) // Lógica original: *(pNode+8) == pParent
        {
            return; // Provavelmente fim da iteração (último elemento)
        }

        *ppNode = pParent;
        return;
    }

    // Caso 2: Tem filho direito -> Desce para o filho mais à ESQUERDA da subárvore direita
    TreeNode *pCurrent = pRight;
    TreeNode *pLeft = pCurrent->left; // Offset +0

    while (pLeft != g_pSentinel)
    {
        pCurrent = pLeft;
        pLeft = pCurrent->left; // Offset +0
    }

    *ppNode = pCurrent;
}
```

---
**Observações Finais:**
*   A estrutura de offsets (`+0=Left, +4=Parent, +8=Right`) é uma **inferência forte** baseada na coerência dos dois blocos (`if`/`else`), mas difere do layout padrão "Left/Right/Parent" (`+0/+4/+8`).
*   `DAT_1011e8a0` atua como `NULL` lógico (Sentinela).
*   A checagem `if (pNode->right == pParent)` no final do bloco `if` é peculiar; pode indicar fim de travessia (último nó da árvore) ou verificação de integridade da sentinela.