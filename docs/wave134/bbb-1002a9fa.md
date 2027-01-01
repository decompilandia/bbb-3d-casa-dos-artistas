# Relatório de Análise: `FUN_1002a9fa` (Blitz3D/BBB3D)

## 1. Identificação e Assinatura
| Item | Detalhe |
|------|---------|
| **Endereço** | `0x1002A9FA` |
| **Convenção** | `__fastcall` (primeiro argumento em `ECX`/`param_1`) |
| **Nome Provável** | `Tree_GetNextInOrder` / `List_GetSuccessor` / `BBNode_GetNext` |
| **Retorno** | `void` (resultado escrito no ponteiro de entrada `param_1`) |

> **Inferência:** A função recebe um ponteiro para um "iterador" ou "cursor" (`int **param_1`) e o avança para o **sucessor em ordem** (in-order successor) numa estrutura de árvore binária ou lista duplamente ligada com sentinela. Comum em `TList`/`TMap` do Blitz3D.

---

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Sentido | Descrição |
|-----------|------|------|---------|-----------|
| `ECX` (`param_1`) | `ppNode` | `int **` | **In/Out** | Ponteiro para variável que guarda o nó atual. Ao final, `*ppNode` aponta para o sucessor. |

---

## 3. Globais e Estruturas (Offsets)

### Global
| Endereço | Símbolo (Ghidra) | Nome Provável | Tipo | Descrição |
|----------|------------------|---------------|------|-----------|
| `0x100FAF14` | `DAT_100faf14` | `g_TreeSentinel` / `g_NilNode` | `int *` | Nó sentinela (nil) que marca fim de árvore/lista. |

### Layout do Nó (inferido por offsets)
| Offset | Campo | Tipo | Significado |
|--------|-------|------|-------------|
| `+0`   | `left` / `prev` | `int *` | Filho esquerdo (árvore) ou anterior (lista). |
| `+4`   | `parent` / `next` | `int *` | Pai (árvore) ou próximo (lista). |
| `+8`   | `right` / `child` | `int *` | Filho direito (árvore) ou filho/próximo lógico. |
| `+10h` | `flags` / `type` | `int` | `piVar2[4]` — marca se nó tem filho direito válido (0 = não tem). |

> **Nota:** Offsets baseados em `piVar2[0]`, `piVar2[1]`, `piVar2[2]`, `piVar2[4]`. Tamanho do nó ≥ 20 bytes.

---

## 4. Passo a Passo (Lógica de Sucessor In-Order)

1. **Carrega nó atual**  
   `piVar2 = *ppNode`

2. **Caso A — Tem sub-árvore direita (`right != 0`)**  
   - Verifica `piVar2[4] == 0` (flag "sem filho direito") **E** `*(piVar2[1] + 4) == piVar2` (pai aponta de volta para ele → nó é filho esquerdo do pai).  
   - Se verdadeiro: **desce para o filho direito** (`piVar2 = piVar2[2]`) e **para** (sucessor é o nó mais à esquerda dessa sub-árvore — *mas o código só dá um passo; o loop externo chamará de novo até achar o mínimo*).

3. **Caso B — Não tem sub-árvore direita (ou flag indica fim)**  
   - `piVar1 = piVar2[0]` (pai / anterior).  
   - **Sub-caso B1 — Pai é a sentinela (`piVar1 == g_NilNode`)**  
     - Sobe pela cadeia de `parent` (`piVar2[1]`) enquanto `*ppNode == *piVar2` (enquanto o nó original for o filho esquerdo do pai).  
     - Atualiza `*ppNode = piVar2` a cada subida.  
   - **Sub-caso B2 — Pai normal**  
     - Loop `do { piVar2 = piVar1; piVar1 = piVar2[2]; } while (piVar1 != g_NilNode)`  
     - Sobe até encontrar um ancestral cujo filho direito **não** seja a sentinela (ou seja, até achar um nó onde viemos da esquerda).

4. **Escreve resultado**  
   `*ppNode = piVar2`

---

## 5. Chamadas Importantes
> **Nenhuma chamada externa** — função puramente de ponteiros/estrutura de dados.

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida do nó da árvore/lista
typedef struct BBNode {
    struct BBNode *left;      // +0  (filho esquerdo / anterior)
    struct BBNode *parent;    // +4  (pai / próximo)
    struct BBNode *right;     // +8  (filho direito / próximo lógico)
    int            flags;     // +10h (bit 0: tem_filho_direito?)
    // ... possíveis campos extras (key, value, etc.)
} BBNode;

// Sentinela global (nil node)
extern BBNode *g_NilNode;     // 0x100FAF14

// Avança *ppNode para o sucessor em ordem (in-order successor)
void __fastcall Tree_GetNextInOrder(BBNode **ppNode)
{
    BBNode *cur = *ppNode;

    // ---- Caso 1: Existe sub-árvore direita (flags[4]==0 indica "tem direito") ----
    // A condição extra *(cur->parent + 1) == cur verifica se cur é filho esquerdo do pai.
    if (cur->flags == 0 && cur->parent->right == cur) {
        // Sucessor imediato é a raiz da sub-árvore direita
        *ppNode = cur->right;
        return;
    }

    // ---- Caso 2: Não há sub-árvore direita -> sobe na árvore ----
    BBNode *parent = cur->left;   // offset 0 usado como "pai" neste contexto

    if (parent == g_NilNode) {
        // Sub-caso 2.1: Chegamos ao topo (pai é sentinela)
        // Sobe enquanto o nó original for filho esquerdo (parent->left == cur)
        do {
            cur = cur->parent;          // sobe para o pai
            *ppNode = cur;              // atualiza cursor do chamador
        } while (*ppNode == cur->left); // enquanto cur for filho esquerdo do novo pai
    }
    else {
        // Sub-caso 2.2: Pai normal — sobe até achar ancestral onde viemos da esquerda
        do {
            cur = parent;
            parent = cur->right;        // offset 2 = right
        } while (parent != g_NilNode);
    }

    *ppNode = cur;
}
```

---

## 7. Observações Finais
- A função **não aloca/libera memória**; apenas navega.  
- O uso de `piVar2[4]` como flag e a checagem `*(piVar2[1]+4)==piVar2` sugerem uma **árvore binária balanceada (ex.: AA-Tree / Red-Black)** onde a sentinela `g_NilNode` substitui `NULL`.  
- O chamador típico faria:
  ```c
  BBNode *it = tree->root;
  while (it != g_NilNode) {
      // processa it
      Tree_GetNextInOrder(&it);
  }
  ```
- **Risco de inferência:** O significado exato de `piVar2[4]` (offset 10h) e a dualidade `left/parent` no offset 0 dependem do layout real do `TList`/`TMap` do Blitz3D; valide com dump de estrutura em tempo de execução.