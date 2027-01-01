# Relatório de Análise: `FUN_100e87fc`

## 1. Informações Gerais
*   **Endereço:** `0x100e87fc`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), recebe 1 argumento inteiro/ponteiro em `param_1` (registrador `ECX` ou pilha).
*   **Nome Provável:** `Entity_DeleteTree` / `Node_RecursiveFree` / `BB3D_FreeEntityHierarchy` (inferência)
*   **Propósito:** Libera recursivamente uma hierarquia de objetos/entidades (árvore), chamando o destrutor virtual de cada nó e uma função de limpeza final.

---

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ptr) | Ponteiro para o nó raiz da estrutura de dados (Entity/Node) a ser liberada. Se `NULL` (0), a função retorna imediatamente. |

---

## 3. Estruturas e Offsets (Inferidos do Uso)
*Estrutura base do nó (tamanho mínimo > 0x298 bytes)*

| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x294` | `int *` (ptr para vtable) | `pChild` / `pFirstChild` / `pNext` | Ponteiro para o **primeiro filho** (ou próximo na lista de filhos). Aponta para uma estrutura com vtable. |
| `+0x298` | `int` (ptr) | `pSibling` / `pNextSibling` | Ponteiro para o **próximo irmão** (next sibling). Passado recursivamente para `FUN_100e87fc`. |
| `+0x0` (via `piVar1`) | `void **` | `vtable` | Tabela de métodos virtuais. Offset `+8` (3º método) é o **Destrutor / Release**. |

> **Nota:** A ordem `+0x298` (irmão) processado *antes* de `+0x294` (filho) sugere uma lista de irmãos onde cada nó pode ter um filho (árvore N-ária representada como Filho-Irmão).

---

## 4. Chamadas Importantes

| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100e87fc` | `FUN_100e87fc` (Recursiva) | `void (int nodePtr)` | Chamada recursiva para processar o próximo irmão (`pSibling`). |
| `*piVar1 + 8` | `Virtual_Destructor` / `Release` | `void (int *this)` | **3º entrada da vtable** (offset 8). Libera o nó filho (`pChild`). Convenção `thiscall` (`ECX = piVar1`). |
| `0x1008cc5c` | `FUN_1008cc5c` | `void (int nodePtr)` | Função de limpeza final / free de memória do nó atual (`param_1`). Chamada após filhos e irmãos. |

---

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Nulo:** Se `param_1 == 0`, encerra (caso base da recursão).
2.  **Processa Irmãos (Recursão em Profundidade/Ordem):**
    *   Lê `param_1 + 0x298` (ponteiro para próximo irmão).
    *   Chama `FUN_100e87fc` recursivamente para esse irmão.
    *   *Isso garante que toda a cadeia de irmãos seja processada antes de voltar para o pai.*
3.  **Processa Filho Único:**
    *   Lê `param_1 + 0x294` (ponteiro para filho/primeiro filho).
    *   Se não nulo:
        *   Obtém a vtable (`*piVar1`).
        *   Chama o método no offset `+8` (Destrutor/Release) passando `piVar1` como `this`.
        *   *Isso delega a liberação da subárvore do filho para o próprio objeto filho (polimorfismo).*
4.  **Limpeza Própria:**
    *   Chama `FUN_1008cc5c(param_1)` para liberar recursos do nó atual (memória, handles, etc.).
5.  **Retorno.**

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do nó (Entity/Node)
typedef struct Node {
    // ... outros campos (0x0 a 0x293) ...
    void*       pChild;      // Offset 0x294: Ponteiro para filho (tem vtable)
    struct Node* pSibling;   // Offset 0x298: Ponteiro para próximo irmão
} Node;

// VTable padrão esperada para pChild
typedef struct NodeVTable {
    void* method_0;  // Offset 0
    void* method_4;  // Offset 4
    void (__thiscall *Destructor)(void* this); // Offset 8
    // ...
} NodeVTable;

// Função de limpeza externa (0x1008cc5c)
void __cdecl Node_Finalize(Node* node); // (inferência)

// Função Principal: 0x100e87fc
void __cdecl Entity_DeleteTree(Node* root) // (inferência: nome)
{
    if (root == NULL) {
        return;
    }

    // 1. Processa recursivamente a cadeia de irmãos (Next Sibling)
    // Offset 0x298
    Entity_DeleteTree(root->pSibling);

    // 2. Processa o filho (First Child) via Destrutor Virtual
    // Offset 0x294
    void* pChild = root->pChild;
    if (pChild != NULL) {
        NodeVTable* vtable = *(NodeVTable**)pChild;
        // Chama o 3º método virtual (offset 8) - Destrutor/Release
        // Convenção thiscall: ECX = pChild
        if (vtable->Destructor != NULL) {
            vtable->Destructor(pChild);
        }
    }

    // 3. Finaliza/Libera o nó atual
    Node_Finalize(root);
}
```

---

## 7. Observações Finais
*   **Padrão Filho-Irmão (Left-Child Right-Sibling):** A estrutura usa `0x294` para o primeiro filho e `0x298` para o próximo irmão. A recursão em `0x298` primeiro sugere uma travessia em pré-ordem invertida (irmãos antes de limpar o pai/filho) ou apenas garantia de que a lista de irmãos é toda destruída antes do pai ser finalizado.
*   **Polimorfismo no Filho:** O filho (`pChild`) é destruído via vtable (`offset +8`), indicando que filhos podem ser de tipos derivados diferentes (ex: `MeshEntity`, `LightEntity`, `PivotEntity` herdando de `Entity`).
*   **Não-Polimorfismo no Irmão/Pai:** O irmão (`pSibling`) e o nó atual (`root`) são processados por chamadas diretas (`FUN_100e87fc` e `FUN_1008cc5c`), sugerindo que a gestão da lista de irmãos e a liberação do container base são responsabilidade do sistema base (engine), não do tipo derivado.
*   **Segurança:** Não há verificação de ponteiros inválidos além de `NULL`. Assumem-se ponteiros válidos.