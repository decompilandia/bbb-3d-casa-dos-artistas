## Relatório de Análise: `FUN_1000b0ec`

### 1. Informações Gerais
*   **Endereço:** `0x1000B0EC`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB3D)
*   **Nome Provável:** `GetEntityFieldAtOffset20` ou `GetEntityTypeSpecificData` (inferência)
*   **Retorno:** `undefined4` (ponteiro ou handle de 32 bits)

---

### 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` | `entityHandle` / `self` | Handle da entidade/objeto (passado para `FUN_1000af7c`). |
| `param_2` | `int` | `index` / `slotIndex` | Índice usado para indexar um array de ponteiros dentro de uma estrutura global. |

---

### 3. Globais e Estruturas (Offsets)

#### Global: `g_RuntimeContext` (inferência) @ `FUN_10047600()`
*   **Acesso:** `iVar1 = FUN_10047600()`
*   **Estrutura Inferida (`RuntimeContext`):**
    ```c
    struct RuntimeContext {
        // ... outros campos ...
        void*   entityTablePtr;      // Offset +0x4
        // ...
    };
    ```
*   **Offset `+0x4`:** Ponteiro para uma tabela/array de ponteiros para estruturas de entidade.

#### Estrutura: `EntityArrayEntry` (inferência)
*   **Localização:** `*(int *)(iVar1 + 4) + -4 + param_2 * 4`
*   **Lógica de Indexação:** Base (`entityTablePtr`) - 4 + `index * 4`.
    *   Isso sugere um array **baseado em 1** (1-based) ou um header de 4 bytes antes do array de ponteiros.
*   **Tipo:** `void*` (Ponteiro para `EntityStruct`).

#### Estrutura: `EntityStruct` (inferência)
*   **Acesso Final:** `*(undefined4 *)(entityPtr + 0x20)`
*   **Offset `0x20` (32 bytes):** Campo de dados específico (ponteiro, handle, ou valor inteiro).

---

### 4. Chamadas Importantes
1.  **`FUN_1000af7c(param_1, param_2)`**
    *   **Provável:** `Entity_ValidateAndPrepare` ou `Entity_SyncState` (inferência).
    *   **Efeito:** Side-effect na entidade `param_1` usando `param_2`. Não usa o retorno.
2.  **`FUN_10047600()`**
    *   **Provável:** `BBGetRuntimeContext` ou `GetGlobalState` (inferência).
    *   **Retorno:** Ponteiro para estrutura de contexto global do motor (`RuntimeContext*`).

---

### 5. Passo a Passo (Lógica da Função)
1.  **Validação/Preparação:** Chama `FUN_1000af7c(entityHandle, index)`. Provavelmente verifica se a entidade é válida ou atualiza estado interno baseado no índice.
2.  **Obtenção do Contexto Global:** Chama `FUN_10047600()` para obter o ponteiro base do runtime (`pContext`).
3.  **Acesso à Tabela de Entidades:** Lê o ponteiro da tabela de entidades em `pContext + 0x4` (`pEntityTable`).
4.  **Cálculo do Índice (Base 1):** Calcula o endereço do slot: `pEntityTable - 4 + (index * 4)`.
    *   *Nota:* Se `index` for 1, acessa `pEntityTable + 0`. Se 0, acessa `pEntityTable - 4` (perigoso/inesperado).
5.  **Desreferenciação do Slot:** Lê o ponteiro da entidade real (`pEntity`) armazenado nesse slot.
6.  **Leitura do Campo Alvo:** Retorna o valor de 32 bits localizado em `pEntity + 0x20`.

---

### 6. Pseudocódigo Limpo (C)

```c
// Inferência de tipos baseada no uso padrão do Blitz3D (BBB3D)
typedef void* EntityHandle;
typedef void* RuntimeContextHandle;

// Estruturas inferidas (layout de memória)
struct RuntimeContext {
    char _pad_0[4];
    EntityHandle* entityTable; // Offset 0x4: Array de ponteiros para Entity (base 1)
    // ...
};

struct Entity {
    char _pad_0[0x20];
    void* field_20;            // Offset 0x20: Dado alvo (ponteiro, handle, ou int)
    // ...
};

// Protótipos das chamadas externas
void Entity_PrepareOrValidate(EntityHandle entity, int index); // FUN_1000af7c
RuntimeContextHandle BB_GetRuntimeContext(void);               // FUN_10047600

// ---------------------------------------------------------
// FUN_1000b0ec
// ---------------------------------------------------------
void* GetEntityFieldAtOffset20(EntityHandle entityHandle, int index)
{
    // 1. Side-effect: Valida/Prepara entidade (ignora retorno)
    Entity_PrepareOrValidate(entityHandle, index);

    // 2. Pega contexto global do motor
    RuntimeContextHandle ctx = BB_GetRuntimeContext();
    if (!ctx) return NULL; // Segurança (inferência)

    // 3. Acessa tabela de entidades (Offset 0x4 no contexto)
    EntityHandle* entityTable = *(EntityHandle**)((char*)ctx + 0x4);
    if (!entityTable) return NULL; // Segurança (inferência)

    // 4. Indexação Base-1: entityTable[-1 + index]
    //    Equivalente a: entityTable[index - 1] se array fosse base 0.
    //    Cuidado: index == 0 lê memória antes do array (entityTable[-1]).
    EntityHandle targetEntity = entityTable[index - 1]; 

    if (!targetEntity) return NULL; // Segurança (inferência)

    // 5. Retorna campo no offset 0x20 da estrutura da entidade
    return *(void**)((char*)targetEntity + 0x20);
}
```

---

### 7. Observações e Riscos (Inferências)
*   **Indexação Base-1 (Crítico):** A aritmética `-4 + index * 4` implica que `index` **deve começar em 1**. Passar `0` causa *buffer underflow* lendo `entityTable[-1]`. (inferência forte).
*   **`param_1` não utilizado no retorno:** O handle `entityHandle` passado no primeiro argumento é usado apenas na chamada de preparação (`FUN_1000af7c`). O retorno depende **exclusivamente** do `index` na tabela global. Isso sugere que `param_1` pode ser o "caller" ou "owner" e `param_2` o ID do "target" a ser buscado na tabela global. (inferência).
*   **Offset `0x20`:** Comum em Blitz3D para campos como `mesh`, `brush`, `parent`, ou `userData` dependendo do tipo de entidade. (inferência).
*   **Tipos de Retorno:** `undefined4` sugere ponteiro genérico (`void*`) ou handle de 32 bits. O cast para `void*` no pseudocódigo reflete isso.