# Relatório de Análise: `FUN_1002eca4` (Liberação de Recurso/Interface)

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `ReleaseResource` / `CleanupInterface` / `Entity_Release` |
| **Convenção de Chamada** | `__fastcall` (parâmetro `this` em `ECX`/`param_1`) |
| **Arquivo/Modulo** | BBB3D / Casa dos Artistas (Blitz3D Runtime) |
| **Endereço** | `0x1002ECA4` |

---

## 2. Parâmetros
| Reg/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `pEntity` / `pObject` | `void*` / `struct Entity*` | Ponteiro para a estrutura do objeto/entidade que possui o recurso a ser liberado. |

---

## 3. Estruturas e Offsets (Inferidos)
A função acessa offsets específicos em `param_1` e desreferencia um ponteiro de função (vtable) no offset `+0x4`.

```c
// Estrutura principal do objeto (Tamanho mínimo: 0x18 bytes)
struct ManagedObject {
    // +0x00: Provavelmente ponteiro para vtable principal do objeto ou flags
    void*       pUnknown0;           // Offset 0x00
    
    // +0x04: Ponteiro para uma sub-estrutura/interface que possui métodos de liberação
    //        Provavelmente uma interface gráfica (Mesh, Texture, Brush, VB/IB) ou componente de som.
    struct IReleasable* pResource;   // Offset 0x04
    
    // +0x08 .. +0x10: Desconhecido (padding ou outros membros)
    char        padding[0xC];        // Offset 0x08 - 0x13
    
    // +0x14: Flag de estado / Contador de referências / Handle válido
    //        Se != 0, o recurso está ativo e deve ser liberado.
    int         bResourceActive;     // Offset 0x14
    
    // +0x18: Fim da estrutura conhecida
};

// VTable da Interface de Liberação (IReleasable)
struct IReleasable_VTable {
    // ... outros métodos (QueryInterface, AddRef, etc) ...
    // Offset 0x10 (16 bytes / 4 ponteiros) = 4º método da vtable
    void (__fastcall *Release)(struct IReleasable* this); // Offset 0x10
};

struct IReleasable {
    struct IReleasable_VTable* vtable;
    // ... dados da interface ...
};
```

---

## 4. Chamadas Importantes
| Endereço / Offset | Convenção | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `**(int**)(param_1 + 4) + 0x10` | `__fastcall` (thiscall) | `void Release(IReleasable* this)` | **Método `Release` da interface no offset `+0x4`**. Chamado para decrementar refcount ou liberar memória nativa (Direct3D resource, etc). |

---

## 5. Passo a Passo (Lógica Reversada)
1.  **Verificação de Guarda (Guard Clause):**
    *   Lê `param_1 + 0x14` (`bResourceActive`).
    *   Se for **0 (falso)**, a função retorna imediatamente (recurso já liberado ou nunca alocado).
2.  **Obtenção da Interface:**
    *   Lê `param_1 + 0x4` (`pResource`), obtendo o ponteiro para a estrutura da interface.
3.  **Chamada Virtual (VCall):**
    *   Acessa a **vtable** da interface (`*pResource`).
    *   Indexa o **offset `0x10`** (4º entrada da vtable, padrão COM/Blitz3D para `Release`).
    *   Chama a função passando `pResource` como `this`.
4.  **Limpeza de Estado:**
    *   Zera `param_1 + 0x14` (`bResourceActive = 0`), marcando que o recurso não está mais válido/associado.
5.  **Retorno.**

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Definições de tipo para clareza
typedef struct IReleasable_VTable IReleasable_VTable;
typedef struct IReleasable IReleasable;
typedef struct ManagedObject ManagedObject;

struct IReleasable_VTable {
    void* _gap[3]; // 0x00, 0x04, 0x08 (QueryInterface, AddRef, etc - inferência)
    void (__fastcall *Release)(IReleasable* this); // 0x10
};

struct IReleasable {
    IReleasable_VTable* vtable;
};

struct ManagedObject {
    void* pUnknown0;      // +0x00
    IReleasable* pResource; // +0x04
    char  gap_08[0xC];    // +0x08
    int   bResourceActive;  // +0x14
};

// ---------------------------------------------------------
// FUN_1002eca4 -> Entity_ReleaseResource / Component_Cleanup
// ---------------------------------------------------------
void __fastcall Entity_ReleaseResource(ManagedObject* pObj)
{
    // 1. Verifica se há recurso ativo para liberar (Offset +0x14)
    if (pObj->bResourceActive != 0)
    {
        // 2. Recupera a interface do recurso (Offset +0x04)
        IReleasable* pRes = pObj->pResource;
        
        // 3. Validação defensiva implícita (código original assume ponteiro válido se flag ativo)
        if (pRes != NULL && pRes->vtable != NULL)
        {
            // 4. Chama o método Release (4º slot da vtable, offset 0x10)
            //    Padrão COM/Blitz3D: Release decrementa refcount e libera se 0.
            pRes->vtable->Release(pRes);
        }

        // 5. Marca recurso como inativo/liberado no objeto dono
        pObj->bResourceActive = 0;
    }
}
```

---

## 7. Observações e Inferências Finais
*   **(Inferência) Padrão COM/Reference Counting:** A assinatura `vtable[4]` (offset `0x10`) sendo `Release` é extremamente forte. Indica que `pResource` é um objeto com contagem de referências (ex: `IDirect3DTexture9`, `IDirect3DVertexBuffer9`, ou wrappers Blitz3D `TMesh`, `TTexture`, `TSound`).
*   **(Inferência) Ownership:** O objeto `ManagedObject` **possui** uma referência forte sobre `pResource`. Ao chamar esta função, ele abre mão dessa referência.
*   **(Inferência) Idempotência:** A função é segura para ser chamada múltiplas vezes graças à checagem do flag `bResourceActive` no início e ao zeramento no final.
*   **(Inferência) Contexto Blitz3D:** No runtime Blitz3D, isso geralmente ocorre no destrutor de um `Type` que contém um campo gráfico/sonoro, ou no comando `FreeEntity` / `FreeMesh` / `FreeTexture` quando o motor gerencia o ciclo de vida.
*   **Segurança:** O código original **não** verifica se `pObj->pResource` é `NULL` antes de desreferenciar a vtable. Assume-se que `bResourceActive != 0` garante ponteiro válido.