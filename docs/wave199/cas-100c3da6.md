# Relatório de Análise: `FUN_100c3da6`

## 1. Informações Gerais
*   **Endereço:** `0x100c3da6`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe 1 argumento inteiro (ponteiro `this`).
*   **Nome Provável:** `Entity_ReleaseMesh` ou `Object_ClearMeshReference` (inferência baseada no padrão de limpeza de ponteiro + chamada de função global).
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ptr) | Ponteiro para a estrutura da entidade/objeto (`Entity*` ou `TObject*`). |

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_10100328`** (Endereço: `0x10100328`)
    *   **Tipo:** Ponteiro para Função (`void (*)(int)`)
    *   **Nome Provável:** `bb3d_FreeMesh` ou `Mesh_Release` (inferência).
    *   **Descrição:** Função de runtime do Blitz3D responsável por decrementar contagem de referência ou liberar um mesh.

### Estrutura da Entidade (Offset base `param_1`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x27C` | `int` (ptr) | `mesh_ptr` / `pMesh` | Ponteiro para a estrutura de Mesh associada a esta entidade. `0` indica nenhum mesh. |

## 4. Chamadas Importantes
1.  **`(*DAT_10100328)(iVar1)`**
    *   Chama a função de liberação de mesh do runtime do Blitz3D passando o ponteiro do mesh armazenado no offset `0x27C`.
    *   Provavelmente gerencia contagem de referências (Reference Counting) interna da engine.

## 5. Passo a Passo (Lógica da Função)
1.  **Carrega Ponteiro do Mesh:** Lê o valor no offset `0x27C` da estrutura da entidade (`param_1`).
2.  **Verifica Existência:** Testa se o ponteiro do mesh (`iVar1`) é diferente de zero (nulo).
3.  **Libera Recurso (Se Válido):**
    *   Chama a função global `DAT_10100328` (FreeMesh) passando o ponteiro do mesh.
    *   Zera o campo `0x27C` na estrutura da entidade para evitar *double-free* ou acesso a ponteiro pendente.
4.  **Retorno:** Encerra a função.

## 6. Pseudocódigo Limpo

```c
// Globals
typedef void (*MeshReleaseFunc)(int mesh_ptr);
MeshReleaseFunc g_pFnFreeMesh = (MeshReleaseFunc)0x10100328; // DAT_10100328

// Entity Structure (Partial)
struct Entity {
    // ... outros campos ...
    // Offset 0x27C
    int* pMesh; // Ponteiro para estrutura de Mesh interno do Blitz3D
    // ...
};

void Entity_ReleaseMesh(Entity* pEntity)
{
    // 1. Obtém ponteiro do mesh associado
    int* pMesh = pEntity->pMesh; // *(int*)(param_1 + 0x27c)

    // 2. Se houver mesh válido
    if (pMesh != NULL)
    {
        // 3. Delega liberação para o runtime do Blitz3D (decrementa refcount ou free)
        g_pFnFreeMesh((int)pMesh); // (*DAT_10100328)(iVar1)

        // 4. Invalida referência na entidade
        pEntity->pMesh = NULL; // *(int*)(param_1 + 0x27c) = 0
    }
}
```