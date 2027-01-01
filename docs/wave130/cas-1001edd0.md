## Relatório de Análise: `FUN_1001edd0` (Busca em Árvore Binária)

### 1. Nome Provável
**`FindNodeByKey`** ou **`TreeLowerBound`** (inferência)
*   Função membro (`__thiscall`) que percorre uma estrutura de árvore binária de busca (BST) a partir de um nó raiz armazenado no objeto `this`, procurando o nó com a maior chave menor que um valor alvo (ou o local de inserção para essa chave).

### 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `this` | `TreeContainer *` | Ponteiro para o objeto container que mantém o ponteiro para a raiz da árvore no offset `+4`. |
| `param_2` | `outNode` | `TreeNode **` | Ponteiro de saída: recebe o endereço do nó encontrado (ou o sentinela `nil` se a árvore estiver vazia/todos os nós forem maiores). |
| `param_3` | `targetKey` | `uint *` | Ponteiro para a chave de busca (valor `uint` a ser comparado com `node->key`). |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_1012b634`** (`0x1012B634`): **Sentinela `nil` / Nulo da Árvore** (inferência).
    *   Usado como marcador de fim de folha (`left`/`right` de folhas apontam para ele) e como valor de raiz para árvore vazia.
    *   Verificação: `puVar3[1] != DAT_1012b634` checa se a raiz é nula.

#### Estrutura: `TreeNode` (Tamanho mínimo: 16 bytes / `0x10`)
Baseado nos acessos a `puVar1` (ponteiro para nó atual):

| Offset | Tipo | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `TreeNode *` | `left` | Filho esquerdo (`*puVar1`). Acessado quando `node->key >= targetKey`. |
| `+0x4` | `TreeNode *` | `right` | Filho direito (`puVar1[1]`). **Nota:** `puVar3[1]` no início acessa `root->right`, mas a lógica de loop usa `puVar1[2]` para `right`. **Correção:** O acesso inicial `puVar3[1]` lê o offset `+4` da **Raiz**. Se a Raiz for o container, `+4` é a raiz da árvore. Se `puVar3` já é o nó raiz, `puVar3[1]` é `right`. Assumindo `puVar3` = nó raiz: `puVar1[1]` = `right`. |
| `+0x8` | `TreeNode *` | `right` (?) | **Conflito de offsets detectado.** `puVar1[2]` (offset `+8`) é usado como `right` no loop. `puVar1[1]` (offset `+4`) é verificado contra `DAT_1012b634` no início. |
| `+0xC` | `uint` | `key` | Chave de comparação (`puVar1[3]`). Comparado com `*param_3`. |

**Reconciliação da Estrutura (Inferência):**
Provavelmente o nó tem um ponteiro `parent` no offset `+4` ou a estrutura é:
*   `+0`: `left`
*   `+4`: `parent` (ou `right` se estrutura diferente)
*   `+8`: `right`
*   `+C`: `key`

*Porém*, o código inicial faz: `puVar3 = *(undefined4 **)(param_1 + 4);` -> `puVar3` = Root Node.
Depois: `if ((undefined4 *)puVar3[1] != DAT_1012b634)` -> Verifica `Root->offset_4`.
Se `offset_4` fosse `right`, a verificação faria sentido (árvore com apenas raiz?).
Mas no loop: `puVar2 = (undefined4 *)puVar1[2];` (offset `+8`) recebe `right`.
E `puVar2 = (undefined4 *)*puVar1;` (offset `+0`) recebe `left`.

**Estrutura Mais Provável (Inferência):**
```c
struct TreeNode {
    TreeNode *left;      // +0
    TreeNode *parent;    // +4  (Ou metadata, verificado contra nil no início)
    TreeNode *right;     // +8
    uint      key;       // +C
};
```
*O check inicial `puVar3[1] != nil` checa se o nó raiz tem parent != nil (estranho) ou se é uma sentinela de header.*
*Alternativa:* `param_1` aponta para um **Header da Árvore** (comum em STL/RB-Tree).
`param_1 + 4` = `header->parent` (que aponta para a **Raiz Real**).
`header->left` = `min`, `header->right` = `max`, `header->parent` = `root`.
Se `puVar3` = `header->parent` (Root Real).
Então `puVar3[1]` = `Root->parent` (que aponta de volta para `header` / `nil`).
O check `puVar3[1] != DAT_1012b634` verifica se `Root->parent != nil` (sempre verdade se árvore não vazia?).
**Conclusão:** `DAT_1012b634` é o endereço do **Header/Sentinela**.
`param_1` é o próprio Header (ou aponta para ele).
`*(param_1 + 4)` é o ponteiro para a Raiz (`header->parent`).
O loop usa offsets padrão de nó: `0=left`, `8=right`, `C=key`.

### 4. Passo a Passo (Lógica)

1.  **Obter Raiz:** Carrega `root = this->root` (offset `+4` de `param_1`).
2.  **Verificar Árvore Vazia:** Checa se `root->parent` (offset `+4` do nó raiz) é o sentinela `nil` (`DAT_1012b634`).
    *   *Inferência:* Em implementações de Sentinela (Header), `root->parent == header`. Se `header == nil` (árvore vazia), `root` costuma ser `nil`. Aqui `root` é lido de `this+4`. Se `root->parent == nil`, trata como vazio.
    *   Se "vazio" (condição falsa): Salva `root` (que provavelmente é `nil` ou o próprio header) em `*param_2` e retorna.
3.  **Inicializar Busca:** `current = root`, `candidate = root` (armazenado em `puVar3`).
4.  **Loop de Descida (BST):**
    *   Enquanto `current != nil` (`DAT_1012b634`):
        *   Compara `current->key` (offset `+C`) com `*targetKey`.
        *   **Se `current->key < targetKey`:** (Chave atual menor que alvo)
            *   Atualiza `candidate = current` (`puVar3 = puVar1`). *Este é o melhor candidato "menor que" encontrado até agora.*
            *   Desce para a **direita**: `current = current->right` (offset `+8`).
        *   **Senão (`current->key >= targetKey`):**
            *   Não atualiza `candidate`.
            *   Desce para a **esquerda**: `current = current->left` (offset `+0`).
5.  **Resultado:** Loop termina quando `current == nil` (chegou numa folha).
6.  **Retorno:** Escreve `candidate` (`puVar3`) em `*param_2`.

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada. Função puramente algorítmica (walk de ponteiros).

### 6. Pseudocódigo Limpo

```c
// Estruturas Inferidas
struct TreeHeader { // param_1 (this)
    // ... outros campos ...
    TreeNode *root;      // Offset +4
    // ...
};

struct TreeNode {       // Tamanho 0x10
    TreeNode *left;      // Offset +0
    TreeNode *parent;    // Offset +4 (Usado no check inicial contra sentinela)
    TreeNode *right;     // Offset +8
    uint32_t  key;       // Offset +C
};

// Sentinela Global (Nil / Header)
extern TreeNode *g_pTreeNil; // DAT_1012b634

// ---------------------------------------------------------
// Busca o maior nó com chave < targetKey (Lower Bound / Predecessor)
// Se targetKey for menor que todas as chaves, retorna o sentinela (nil).
// ---------------------------------------------------------
void __thiscall Tree_FindLowerBound(TreeHeader *this, TreeNode **outNode, uint32_t *targetKey)
{
    TreeNode *root = this->root; // Offset +4
    TreeNode *nil  = g_pTreeNil; // DAT_1012b634

    // Verificação de árvore vazia / inválida via parent da raiz
    // (Comum em implementações com Header/Sentinela: root->parent == header/nil)
    if (root->parent != nil) 
    {
        TreeNode *current = root;
        TreeNode *bestCandidate = root; // puVar3

        // Descida padrão BST
        while (current != nil)
        {
            if (current->key < *targetKey) // Offset +C
            {
                // current é um candidato válido (menor que alvo), 
                // tenta achar um maior mais à direita
                bestCandidate = current;
                current = current->right; // Offset +8
            }
            else
            {
                // current >= alvo, descarta current e subárvore direita, vai para esquerda
                current = current->left; // Offset +0
            }
        }
        
        *outNode = bestCandidate;
    }
    else
    {
        // Árvore vazia: retorna a raiz (provavelmente nil/header)
        *outNode = root;
    }
}
```

### 7. Observações Finais
*   **Comportamento Edge Case:** Se `targetKey` for menor que a menor chave da árvore, o loop nunca entra no `if (key < target)`, `bestCandidate` permanece como `root`, e a função retorna a raiz (que tem chave `>= target`). O chamador deve verificar se `result->key < targetKey` para validar.
*   **Convencao `__thiscall`:** Confirma que `param_1` é `this` (passado em `ECX`).
*   **Otimização:** O compilador otimizou a variável `puVar3` (candidate) mantendo-a em registrador/stack slot, atualizando apenas quando necessário.