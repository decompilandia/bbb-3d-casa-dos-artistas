# Relatório de Análise: `FUN_100b3f0d` (Busca em Árvore Binária)

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100b3f0d`
*   **Convenção:** `__thiscall` (ECX = `param_1` = `this`)
*   **Nome Sugerido:** `Tree_FindNode` ou `BST_LowerBound` (inferência)
*   **Retorno:** `undefined4 *` (Ponteiro para nó encontrado ou nó sentinela/raiz)
*   **Parâmetros:**
    *   `param_1` (`this`): `TreeManager *` (Estrutura contendo ponteiro para raiz/sentinela no offset `+4`)
    *   `param_2`: `int *` (Ponteiro para chave de busca `key`)

---

## 2. Estruturas de Dados e Globais (Offsets)

### `TreeManager` (Estrutura apontada por `param_1`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `undefined4` | Desconhecido (possível contador/tamanho ou flags) |
| `+0x4` | `TreeNode *` | Ponteiro para **Nó Raiz** (ou nó sentinela se árvore vazia) |

### `TreeNode` (Nó da Árvore Binária)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `TreeNode *` | Filho **Esquerdo** (`left`) |
| `+0x4` | `TreeNode *` | **Pai** (`parent`) ou Sentinela (ver `DAT_1011e8a0`) |
| `+0x8` | `int` | **Chave/Valor** (`key`) usado para comparação |
| `+0xC` | `TreeNode *` | Filho **Direito** (`right`) |

### Variável Global
*   **`DAT_1011e8a0`**: `TreeNode *` — **Nó Sentinela (NIL/Null Node)**. Usado para marcar fim de árvore e pai da raiz. Verificado em `puVar2[1] == DAT_1011e8a0` (offset `+4` do nó = pai == sentinela indica raiz? Ou nó vazio). A lógica sugere ser o marcador de "fim de percurso" (folha nula).

---

## 3. Passo a Passo da Lógica

1.  **Obter Raiz:** Carrega `root = this->root` (offset `+4` de `param_1`).
2.  **Verificação Inicial (Raiz/Sentinela):** Verifica se `root->parent` (offset `+4`) é a sentinela `DAT_1011e8a0`.
    *   Se **sim**: A árvore está vazia ou `root` é a própria sentinela. Retorna `root` imediatamente.
    *   Se **não**: Entra no loop de busca.
3.  **Loop de Busca (BST Padrão):**
    *   Mantém `current` (`puVar3`) e `parent_candidate` (`puVar1`/`puVar2`).
    *   Compara `current->key` (offset `+8`) com `*param_2` (chave alvo).
    *   **Se `current->key < key`:** Desce para **Direita** (`current->right`, offset `+C`). Atualiza `parent_candidate = current`.
    *   **Se `current->key >= key`:** Desce para **Esquerda** (`current->left`, offset `+0`). `parent_candidate` **não** atualizado (permanece o último nó onde foi para direita).
    *   Atualiza `current` para o filho escolhido.
    *   Repete até `current == DAT_1011e8a0` (sentinela/folha nula).
4.  **Retorno:** Retorna `parent_candidate` (`puVar2`).
    *   **Semântica:** Retorna o **maior nó com chave `< key`** (Predecessor In-Order) ou a **Raiz** se todos os nós forem `>= key`. Comportamento típico de `lower_bound` ajustado para retornar o nó *anterior* à posição de inserção.

---

## 4. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo. Função puramente algorítmica (walk de ponteiros).

---

## 5. Pseudocódigo Limpo (C Style)

```c
// Definições de tipo (inferência baseada em offsets)
typedef struct TreeNode_s TreeNode;
typedef struct TreeManager_s TreeManager;

struct TreeNode_s {
    TreeNode *left;      // +0x0
    TreeNode *parent;    // +0x4 (Aponta para DAT_1011e8a0 se for raiz ou sentinela)
    int       key;       // +0x8
    TreeNode *right;     // +0xC
};

struct TreeManager_s {
    int        unknown_0; // +0x0
    TreeNode  *root;      // +0x4
};

// Sentinela Global (Nil Node)
extern TreeNode *g_NilNode; // DAT_1011e8a0

/**
 * Busca o nó predecessor (maior chave < key) ou a raiz se key for menor que tudo.
 * Equivalente a: "Encontrar onde inserir 'key' e retornar o nó anterior na ordem in-order".
 *
 * @param this   Gerenciador da árvore (contém raiz em +0x4)
 * @param pKey   Ponteiro para inteiro contendo a chave de busca
 * @return       TreeNode* (Nó encontrado ou g_NilNode/Root)
 */
TreeNode* __thiscall Tree_FindPredecessorOrRoot(TreeManager *this, int *pKey)
{
    TreeNode *root = this->root;
    int key = *pKey;

    // Se árvore vazia (root é sentinela) ou root->parent é sentinela (raiz única?)
    // A checagem root->parent == g_NilNode identifica se a raiz é válida ou se a árvore é o nó sentinela.
    if (root->parent != g_NilNode) 
    {
        TreeNode *current = root;
        TreeNode *candidate = root; // Último nó onde viramos à direita (chave < key)
        TreeNode *next;

        do 
        {
            // Compara chave do nó atual [+0x8] com key
            if (current->key < key) 
            {
                // Chave alvo é MAIOR: Vai para DIREITA [+0xC]
                // Atualiza candidato: este nó é < key, logo é candidato a predecessor
                next = current->right;
                candidate = current;
            }
            else 
            {
                // Chave alvo é MENOR ou IGUAL: Vai para ESQUERDA [+0x0]
                // Não atualiza candidate (nós à esquerda são menores que current, logo < key também, 
                // mas current NÃO é < key, então current não serve. O predecessor deve estar à esquerda).
                next = current->left;
            }

            current = next;

        } while (current != g_NilNode); // Para ao atingir sentinela (folha nula)

        return candidate;
    }

    // Árvore vazia ou estado inicial: retorna root (que deve ser g_NilNode)
    return root;
}
```

---

## 6. Observações Finais
*   **Algoritmo:** Busca Binária Iterativa (BST) para encontrar **Lower Bound / Predecessor**.
*   **Sentinela:** Uso clássico de nó `NIL` (`DAT_1011e8a0`) para evitar checks de `NULL` dentro do loop.
*   **Comportamento de Igualdade:** Se `current->key == key`, vai para **ESQUERDA**. Retorna o maior nó **estritamente menor** que `key`. Não retorna o nó igual.
*   **Contexto Blitz3D:** Comum em gerenciamento de entidades, octrees, ou listas ordenadas de renderização (Z-sort).