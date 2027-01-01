## Relatório de Análise: `FUN_1009dd1d`

### 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1009DD1D` |
| **Nome Original** | `FUN_1009dd1d` |
| **Nome Provável (inferência)** | `GetObjectField_Offset8` / `GetEntityBasePlus8` |
| **Convenção de Chamada** | `cdecl` (padrão Blitz3D/BBB) |
| **Retorno** | `int` (ponteiro/handle ou valor inteiro) |
| **Parâmetros** | `void` (nenhum parâmetro explícito na stack/registradores) |

---

### 2. Passo a Passo (Análise Lógica)
1.  **Chamada Interna**: Invoca `FUN_1009e954()` (provavelmente um getter de ponteiro base, *handle* de entidade, ou endereço de estrutura raiz).
2.  **Aritmética de Ponteiro**: Adiciona `8` (0x8 bytes) ao valor retornado.
3.  **Retorno**: Devolve o resultado da soma.

> **Observação**: Como não há parâmetros, a função depende inteiramente de **estado global** (variáveis estáticas/globais do motor) acessadas dentro de `FUN_1009e954`.

---

### 3. Globais, Estruturas e Offsets (Inferidos)
| Offset / Endereço | Uso Contexto | Descrição (Inferência) |
| :--- | :--- | :--- |
| `+8` | `return val + 8` | Acesso ao **segundo campo** (índice 1) de uma estrutura de 32-bit (ex: `next`, `child`, `mesh`, `vtable+8`, flags). |
| `FUN_1009e954` | `call` | Função getter raiz. Pode retornar: `g_CurrentEntity`, `g_RootNode`, `Camera`, ou `Player` pointer. |

**Estrutura Hipotética (inferência):**
```c
struct EntityOrNode { // Tamanho mínimo 0xC
    void*   field_0;   // +0: Ponteiro vtable / next / parent
    void*   field_4;   // +4: Mesh / Data / FirstChild
    int     field_8;   // +8: **Alvo desta função** (Flags / Count / Specific Pointer / Radius)
    // ...
};
```

---

### 4. Chamadas Importantes (Call Graph)
| Endereço | Nome | Tipo | Notas |
| :--- | :--- | :--- | :--- |
| `0x1009E954` | `FUN_1009e954` | **Callee** | Função crítica. Retorna `int` (base address). Sem args. Provavelmente lê uma global `g_ActiveObject`. |

---

### 5. Pseudocódigo Limpo (C Anotado)

```c
// FUN_1009dd1d - Provavelmente: GetActiveObject_Field8()
// Acessa o campo no offset +8 do objeto/contexto ativo global.
int GetObjectField_Offset8(void)
{
    // 1. Obtém ponteiro base do objeto ativo (contexto global implícito)
    //    Ex: Entity* e = g_CurrentEntity; ou Node* n = g_SceneRoot;
    int basePtr = FUN_1009e954();  // (inferência: getter de estado global)

    // 2. Retorna o membro no offset 8 (segundo inteiro/ponteiro da struct)
    //    Comum para: flags, radius, child pointer, mesh pointer, user_data.
    return basePtr + 8;            
}
```

---

### 6. Hipóteses de Contexto (Blitz3D / BBB3D)
*   **Padrão Comum**: Funções `FUN_1009dXXX` costumam ser *wrappers* de acesso a campos de `TEntity` / `TMesh` / `TBrush`.
*   **Offset `+8` em `TEntity` (Blitz3D padrão)**:
    *   `+0`: VTable
    *   `+4`: `next` (linked list global)
    *   `+8`: **`parent`** (ponteiro para pai) **OU** `child` (primeiro filho) **OU** `flags` / `type`.
*   **Uso Provável**: `GetEntityParent()` ou `GetEntityFirstChild()` ou `GetEntityFlags()`.

> **Recomendação**: Analisar `FUN_1009e954` para confirmar qual global é lida (ex: `dword_101XXXXX`). Se `FUN_1009e954` retorna `ESI`/`EDI` preservado de uma função pai, este é um helper de acesso a membro (`this->field_8`).