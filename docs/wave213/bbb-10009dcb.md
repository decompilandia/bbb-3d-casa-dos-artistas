# Relatório de Análise: `FUN_10009dcb`

## 1. Informações Gerais
*   **Endereço:** `0x10009DCB`
*   **Nome Provável:** `Object_Destroy` / `Entity_Free` / `ReleaseObject` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, `param_1` passado em registrador/pilha)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `undefined4 *` | Ponteiro para a instância do objeto/entidade (provavelmente `TObject *` ou `TEntity *`). O primeiro DWORD aponta para a **vtable** (tabela de métodos virtuais). |

## 3. Análise Passo a Passo
1.  **Limpeza/Desinicialização Interna (`FUN_10007604`):** Chama uma rotina de limpeza específica do tipo de objeto (provavelmente destrói recursos gráficos, físicos, filhos, etc.).
2.  **Finalização Específica (`FUN_10009dec`):** Chama uma segunda rotina de finalização, possivelmente removendo o objeto de listas globais (cena, octree, gerenciador de entidades) ou liberando memória auxiliar.
3.  **Verificação de Ponteiro Nulo:** Verifica se `param_1` não é `NULL` antes de prosseguir para a liberação de memória.
4.  **Chamada ao Destrutor Virtual (Delete Operator):**
    *   Acessa a **vtable** em `param_1[0]` (offset `0x0`).
    *   Chama a função no **offset `0x0` da vtable** (primeiro entry).
    *   Passa o argumento `1` (flag `bDeleteMemory` = `true`), indicando que a memória do próprio objeto deve ser liberada após o destrutor.
    *   *Padrão Blitz3D/BBB3D:* O primeiro entry da vtable costuma ser o `Release`/`Delete` que chama o destrutor C++ e `free`/`operator delete` se a flag for verdadeira.

## 4. Globais, Estruturas e Offsets
*Nenhuma variável global acessada diretamente nesta função.*

**Estrutura Inferida do Objeto (`TObject` / `TEntity` base):**
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `0x0` | `void **` | **vtable** (Ponteiro para tabela de métodos virtuais). |
| `0x0` (vtable) | `void (*)(void *this, int flag)` | **Método `Release` / `Delete`** (Destrutor + Free). Recebe flag `1` para liberar memória. |

## 5. Chamadas Importantes (Callees)
| Endereço | Nome Original | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10007604` | `FUN_10007604` | `Object_Cleanup` / `Entity_ClearResources` | Limpeza de estado interno, buffers, filhos, componentes. |
| `0x10009DEC` | `FUN_10009DEC` | `Object_Unlink` / `Entity_RemoveFromScene` | Desvincula o objeto de estruturas globais (listas, cena, gerenciadores). |
| `vtable[0]` | `(**code **)*param_1` | `Object_Release` / `TObject::Release` | Destrutor virtual + liberação de memória (chamado com flag `1`). |

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Estrutura base inferida (inferência)
typedef struct _TObject {
    void **vtable;        // Offset 0x0
    // ... outros membros ...
} TObject;

// Protótipo do método virtual da vtable[0] (inferência)
typedef void (__thiscall *ReleaseFunc)(TObject *this, int bDeleteMemory);

// ---------------------------------------------------------

void Object_Destroy(TObject *pObject)
{
    // 1. Limpeza de recursos internos (gráficos, física, filhos, etc.)
    Object_Cleanup(pObject);          // FUN_10007604

    // 2. Remoção de listas globais / cena / gerenciadores
    Object_UnlinkFromGlobalLists(pObject); // FUN_10009DEC

    // 3. Liberação da memória do próprio objeto via destrutor virtual
    if (pObject != NULL)
    {
        // Chama vtable[0](pObject, 1)
        // Flag 1 = true -> chama 'delete this' / free(this) internamente
        pObject->vtable[0](pObject, 1); 
    }
}
```