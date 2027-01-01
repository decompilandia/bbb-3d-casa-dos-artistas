## Relatório de Análise: `FUN_1001aab0` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Identificação e Assinatura
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `Entity_ClearLists` / `TEntity__ClearRenderLists` (inferência) |
| **Convenção** | `__fastcall` (`param_1` em `ECX`) |
| **Endereço** | `0x1001AAB0` |
| **Tipo** | Método de instância (provavelmente `TEntity` ou `TMesh`) |

---

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `this` | `TEntity*` / `TMesh*` | Ponteiro para o objeto entidade/malha. |

---

### 3. Globais, Estruturas e Offsets (Inferidos)
| Offset | Nome Provável | Tamanho | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0000` | `list_head_0` | `LinkList*` / `void*` | Primeira lista ligada (chamada 2). |
| `+0x3E80` (16000) | `list_head_1` | `LinkList*` / `void*` | Segunda lista ligada (chamada 1), offset grande sugere array ou subestrutura distante. |
| `0x1009ADAB` | `List_Clear` / `LinkList__Clear` | `void(__fastcall*)(void*, int, int, void*)` | Função genérica de limpeza de lista. |
| `0x1003E880` | `Node_FreeCallback` / `TListNode__Delete` | `void(__fastcall*)(void*)` | Callback de liberação de nó (passado como argumento). |

> **Nota sobre Offset `0x3E80` (16000):** Valor alto sugere que `param_1` aponta para uma estrutura grande (ex: `TEntity` com arrays de buffers) ou que `list_head_1` está em uma subestrutura alocada separadamente (inferência).

---

### 4. Chamadas Importantes
| Endereço | Nome Simbólico | Propósito |
| :--- | :--- | :--- |
| `FUN_1009adab` | `List_Clear` | Limpa uma lista ligada, invocando callback de destruição para cada nó. |
| `FUN_1003e880` | `Node_Destructor` | Destrói/libera um nó individual da lista. |
| `ExceptionList` / `LAB_100fb5d6` | `__except_handler3` / `SEH` | Bloco `__try/__finally` implícito para garantir limpeza em exceção. |

---

### 5. Passo a Passo (Lógica de Alto Nível)
1.  **Prologo SEH**: Configura frame de exceção (`ExceptionList`) para garantir que a segunda lista seja limpa mesmo se a primeira falhar (bloco `finally`).
2.  **Limpa Lista Secundária** (`offset +16000`):
    *   Chama `List_Clear(this + 16000, 0x10, 1000, Node_Destructor)`.
    *   `0x10` (16): Tamanho do nó/stride (inferência).
    *   `1000`: Capacidade máxima ou contagem (inferência).
3.  **Limpa Lista Primária** (`offset +0`):
    *   Chama `List_Clear(this, 0x10, 1000, Node_Destructor)`.
4.  **Epílogo SEH**: Restaura `ExceptionList` e retorna.

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida do objeto (TEntity / TMesh)
typedef struct _TEntity {
    // ... outros membros ...
    void*  render_list_primary;   // Offset 0x0000
    // ... ~16KB de dados / outros arrays ...
    void*  render_list_secondary; // Offset 0x3E80 (16000)
} TEntity;

// Callback de destruição de nó (assinatura inferida)
void __fastcall Node_Destructor(void* node_ptr);

// Função genérica de limpeza de lista (assinatura inferida)
// Provavelmente: void __fastcall List_Clear(void* list_head, int node_size, int max_count, void(__fastcall* destructor)(void*));
void __fastcall List_Clear(void* list_head, int node_size, int max_count, void* destructor);

void __fastcall Entity_ClearRenderLists(TEntity* this)
{
    // --- Bloco SEH (Try/Finally) Garantido pelo Compilador ---
    // Garante que a lista primária seja limpa mesmo se a secundária lançar exceção.
    
    // 1. Limpa lista secundária (offset alto: 0x3E80)
    // Parâmetros: Head, NodeSize=16, MaxNodes=1000, Destructor
    List_Clear(&this->render_list_secondary, 16, 1000, Node_Destructor);

    // 2. Limpa lista primária (offset 0)
    List_Clear(&this->render_list_primary, 16, 1000, Node_Destructor);
    
    // Fim do bloco Finally (ExceptionList restaurado automaticamente)
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D:** Limpeza dupla de listas de renderização/culling (ex: `visible_list` vs `render_list` ou `mesh_list` vs `entity_list`).
*   **Segurança:** Uso de SEH (`ExceptionList`) indica código compilado com `/EHa` (C++ exceptions + SEH) ou proteção nativa do runtime Blitz3D para evitar vazamentos de memória em falhas de alocação/destruição.
*   **Constantes:** `0x10` (tamanho nó) e `1000` (limite) são hardcoded; sugerem pool fixo de nós.