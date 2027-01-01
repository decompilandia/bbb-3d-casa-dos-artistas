## Relatório de Análise: `FUN_1000a4ea`

### 1. Informações Gerais
*   **Endereço:** `0x1000a4ea`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão x86 32-bit)
*   **Nome Provável:** `Entity_SetTarget` ou `Object_SetUserData` (inferência baseada no padrão de setter + chamada de inicialização/limpeza prévia)
*   **Tipo de Retorno:** `void`

### 2. Parâmetros
| Ordem | Tipo | Nome (Original) | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `int` | `param_1` | `pEntity` / `this` | Ponteiro para a estrutura da entidade/objeto (provavelmente `TEntity` ou similar do Blitz3D). |
| 2 | `undefined4` (ponteiro/`int`) | `param_2` | `pTarget` / `userData` | Valor a ser armazenado no offset `0x230` (ponteiro para outra entidade, struct de alvo, ou dado genérico). |

### 3. Análise Passo a Passo
1.  **Chama `FUN_10009324(pEntity)`**:
    *   Executa uma rotina de preparação, validação, limpeza de estado anterior ou inicialização de subcomponentes na entidade passada em `param_1`.
    *   *Hipótese:* Garante que a entidade está em estado válido para receber o novo valor no offset `0x230` (ex: soltar referência anterior, zerar flags).
2.  **Escrita no Offset `0x230`**:
    *   Armazena o valor de `param_2` no endereço `pEntity + 0x230`.
    *   Indica que `0x230` é um campo de ponteiro/referência (32 bits).
3.  **Retorno**: Função termina sem valor de retorno.

### 4. Globais, Estruturas e Offsets
| Offset / Endereço | Tipo Provável | Nome Sugerido | Contexto / Uso |
| :--- | :--- | :--- | :--- |
| `param_1 + 0x230` | `void*` / `int` / `TEntity*` | `targetPtr` / `userData` / `focusEntity` | Campo na estrutura da entidade (`TEntity` ou similar) para armazenar uma referência alvo ou dado de usuário. Tamanho: 4 bytes. |
| `0x10009324` | `void (__cdecl*)(int)` | `Entity_PrepareSetTarget` / `Entity_ClearTargetRef` | Função auxiliar chamada antes da atribuição. |

**Estrutura Inferida (Parcial):**
```c
struct TEntity { // Tamanho mínimo: 0x234 bytes
    // ... campos anteriores (0x0 - 0x22F) ...
    void* field_230; // Offset 0x230 - Alvo / Dado de Usuário / Referência
    // ... possíveis campos seguintes ...
};
```

### 5. Chamadas Importantes
*   **`FUN_10009324(int pEntity)`**
    *   Chamada no início (`CALL`).
    *   Responsável por lógica pré-atribuição (limpeza, contagem de referências, validação).
    *   **Importante:** Deve ser analisada para entender se há liberação de recurso antigo no offset `0x230`.

### 6. Pseudocódigo Limpo

```c
// Inferência: Setter para campo 'target' ou 'userData' na entidade.
// Chama rotina de preparação (limpeza/validação) antes de atribuir.

void Entity_SetTarget(TEntity* pEntity, void* pNewTarget)
{
    // 1. Prepara a entidade (ex: decrementa refcount do alvo anterior, valida estado)
    Entity_PrepareSetTarget(pEntity); // FUN_10009324

    // 2. Atribui o novo valor ao offset 0x230
    pEntity->targetPtr = pNewTarget;  // *(undefined4*)(pEntity + 0x230) = param_2
}
```

---
**Notas Finais:**
*   O nome `Entity_SetTarget` é uma **inferência** baseada no padrão "Call Prep -> Set Pointer Field". O offset `0x230` é alto, sugerindo uma estrutura grande (típica de `TEntity` do Blitz3D com muitos campos de renderização, física, script).
*   A função `FUN_10009324` é crítica: se ela libera o objeto antigo em `0x230`, esta função gerencia posse de referência (ownership). Se apenas valida, é um setter simples com side-effect.