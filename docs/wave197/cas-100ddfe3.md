## Relatório de Análise: `FUN_100ddfe3`

### 1. Nome Provável
**`Entity_ReleaseChildOrResource`** (inferência)  
*Alternativas:* `Object_CleanupMember24`, `Entity_DestroyAttached`

**Justificativa:** A função verifica um ponteiro no offset `0x24` da estrutura passada, chama uma rotina de liberação (`FUN_100d0ef5`) sobre ele, zera o campo e depois chama uma rotina de limpeza geral (`FUN_100d5c2d`) na entidade principal. Padrão típico de destrutor ou liberação de sub-recurso (ex: mesh, som, colisão anexada).

---

### 2. Parâmetros
| Nome | Tipo | Descrição |
|------|------|-----------|
| `param_1` | `Entity*` / `struct GameObject*` | Ponteiro para a estrutura do objeto/entidade principal (inferência). |

---

### 3. Passo a Passo
1.  **Verifica membro no offset `0x24`**: Testa se `*(int*)(param_1 + 0x24)` é diferente de zero (ponteiro válido).
2.  **Libera recurso anexado**: Se válido, chama `FUN_100d0ef5` passando o ponteiro armazenado em `0x24` (provável destrutor/free do sub-objeto).
3.  **Zera a referência**: Define `*(int*)(param_1 + 0x24) = 0` para evitar double-free ou dangling pointer.
4.  **Limpeza geral da entidade**: Chama `FUN_100d5c2d(param_1)` (provavelmente limpeza de estado, remoção de listas globais, ou destrutor base).
5.  **Retorno**: Fim da função.

---

### 4. Globais / Estruturas (Offsets)
| Offset | Tamanho | Tipo Provável | Descrição |
|--------|---------|---------------|-----------|
| `+0x24` | 4 bytes | `void*` / `SubResource*` | Ponteiro para um recurso filho ou componente anexado (mesh, som, physics body, etc.) (inferência). |

*Nenhuma variável global acessada diretamente no snippet.*

---

### 5. Chamadas Importantes
| Endereço | Nome Atribuído | Provável Finalidade |
|----------|----------------|---------------------|
| `FUN_100d0ef5` | `SubResource_Free` / `Component_Destroy` | Libera/destrói o objeto apontado pelo offset `0x24`. |
| `FUN_100d5c2d` | `Entity_CleanupBase` / `Object_Finalize` | Realiza limpeza final na entidade principal (`param_1`). |

---

### 6. Pseudocódigo Limpo

```c
// Inferência: Estrutura base da entidade
typedef struct Entity {
    // ... outros campos (0x00 - 0x20)
    void* pAttachedResource; // Offset 0x24
    // ... demais campos
} Entity;

/**
 * Libera o recurso anexado no offset 0x24 e finaliza a entidade.
 * @param pEntity Ponteiro para a entidade principal.
 */
void Entity_ReleaseChildAndCleanup(Entity* pEntity)
{
    // 1. Verifica se há recurso anexado
    if (pEntity->pAttachedResource != NULL)
    {
        // 2. Destrói o recurso filho (mesh, som, corpo físico, etc.)
        SubResource_Free(pEntity->pAttachedResource); // FUN_100d0ef5
        
        // 3. Invalida o ponteiro na entidade pai
        pEntity->pAttachedResource = NULL;
    }

    // 4. Executa limpeza/destrutor base da entidade
    Entity_CleanupBase(pEntity); // FUN_100d5c2d
}
```