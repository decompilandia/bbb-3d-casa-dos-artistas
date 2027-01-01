## Relatório de Análise: `FUN_100b3b9d` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`ProcessEntityCallback`** ou **`DispatchEntityEvent`** (inferência)
*   A função verifica um estado global, busca dados de uma entidade (`param_1`), invoca um callback específico da entidade (vtable offset `0x28`) e finaliza chamando um callback de "limpeza" ou "finalização" (vtable offset `0x8`) no objeto passado em `param_2`.

### 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (prov. `Entity*` ou `int`) | `entityHandle` | Identificador/ponteiro da entidade de origem (passado para `FUN_100b3523`). |
| `param_2` | `int` | `eventObj` | Ponteiro para um objeto de evento/contexto (possui vtable e dados em `+0xC`). |
| `param_3` | `undefined4` | `eventData` | Dado genérico passado para os callbacks (argumento de usuário). |

**Retorno:** `undefined4` (`uVar4`) - Retorno do callback específico da entidade (offset `0x28`), ou 0 se falhar/estado global desligado.

---

### 3. Passo a Passo (Lógica Geral)
1.  **Guarda Global:** Verifica `DAT_1011e898`. Se zero (falso), retorna `0` imediatamente.
2.  **Busca Entidade:** Chama `FUN_100b3523(entityHandle)` para obter ponteiro interno da entidade (`iVar2`). Se nulo, retorna `0`.
3.  **Pré-processamento (Event Obj):** Chama o callback no offset `+0xC` da vtable de `eventObj`, passando `eventData`. Guarda retorno em `uVar3` (parece ser um estado/ID de evento).
4.  **Callback Específico da Entidade:**
    *   Verifica se `entity->field_0x10 != 0` (flag de ativo/visível/tipo).
    *   Pega função no offset `+0x28` da vtable apontada por `entity->field_0x8`.
    *   Se função existe, chama `(eventObj, eventData)`. Resultado salvo em `uVar4` (valor de retorno final).
5.  **Pós-processamento/Limpeza (Event Obj):** Chama o callback no offset `+0x8` da vtable de `eventObj`, passando `(eventData, uVar3, 0)`.
6.  **Retorno:** Retorna `uVar4` (resultado do callback da entidade).

---

### 4. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_1011e898`** (`int`): Flag global de sistema ativo (ex: `g_EventSystemEnabled` ou `g_GameRunning`). Se 0, nada processa.

#### Estrutura: Entidade Interna (`EntityInternal*`, resultado de `FUN_100b3523`) — `iVar2`
| Offset | Tipo | Nome Sugerido | Uso |
| :--- | :--- | :--- | :--- |
| `+0x08` | `void**` | `vtablePtr` | Ponteiro para tabela de funções virtuais da entidade. |
| `+0x10` | `int` | `activeFlag` | Verificado `!= 0` antes de chamar callback específico. |
| **VTable Offset `+0x28`** | `int (*)(void* eventObj, void* eventData)` | `OnEventCallback` | Callback específico da entidade para processar o evento. |

#### Estrutura: Objeto Evento/Contexto (`EventContext*`) — `param_2`
| Offset | Tipo | Nome Sugerido | Uso |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void**` | `vtablePtr` | Tabela de funções do objeto de evento. |
| `+0x08` | `void (*)(void* eventData, void* prevResult, int zero)` | `OnEventEnd` | Callback de finalização/limpeza (chamado por último). |
| `+0x0C` | `void* (*)(void* eventData)` | `OnEventStart` | Callback de inicialização/pré-processamento (chamado primeiro). Retorna `uVar3`. |

---

### 5. Chamadas Importantes
1.  **`FUN_100b3523(param_1)`**: Resolve handle `param_1` para ponteiro de estrutura interna da entidade. Essencial para achar a vtable e flags.
2.  **`(*(code **)(param_2 + 0xC))(param_3)`** (`OnEventStart`): Inicializa contexto do evento. Retorno (`uVar3`) passado para limpeza.
3.  **`(*(code **)(*(int *)(iVar2 + 8) + 0x28))(param_2, param_3)`** (`Entity::OnEventCallback`): **Lógica principal do jogo** — entidade reage ao evento.
4.  **`(*(code **)(param_2 + 0x8))(param_3, uVar3, 0)`** (`OnEventEnd`): Finaliza contexto do evento (passa resultado da inicialização `uVar3` e `0`).

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Tipos inferidos para clareza
typedef struct EventContext EventContext;
typedef struct EntityInternal EntityInternal;

// VTables (inferência)
typedef struct {
    // ... outros métodos ...
    void* (*OnEventStart)(void* eventData);        // Offset +0xC
    void  (*OnEventEnd)(void* eventData, void* startResult, int zero); // Offset +0x8
} EventContextVTable;

typedef struct {
    // ... outros métodos ...
    int (*OnEventCallback)(EventContext* ctx, void* eventData); // Offset +0x28
} EntityVTable;

struct EventContext {
    EventContextVTable* vtable; // +0x0
    // ... dados internos ...
};

struct EntityInternal {
    void*           unknown_0x0;
    EntityVTable*   vtable;      // +0x8
    int             activeFlag;  // +0x10 (deve ser != 0)
    // ...
};

// Global
extern int g_EventSystemEnabled; // DAT_1011e898

// Forward declaration
EntityInternal* ResolveEntityInternal(void* entityHandle); // FUN_100b3523

int ProcessEntityCallback(void* entityHandle, EventContext* evtCtx, void* eventData)
{
    // 1. Guarda global
    if (g_EventSystemEnabled == 0) {
        return 0;
    }

    // 2. Resolve entidade
    EntityInternal* ent = ResolveEntityInternal(entityHandle);
    if (ent == NULL) {
        return 0;
    }

    // 3. Pré-processamento do Evento (OnEventStart)
    // Retorna um valor de contexto (uVar3) para ser usado na limpeza
    void* startResult = evtCtx->vtable->OnEventStart(eventData);

    int callbackResult = 0; // uVar4

    // 4. Callback Específico da Entidade (OnEventCallback)
    // Verifica flag de ativação +0x10 e existência da função na vtable +0x28
    if (ent->activeFlag != 0 && ent->vtable != NULL && ent->vtable->OnEventCallback != NULL) {
        callbackResult = ent->vtable->OnEventCallback(evtCtx, eventData);
    }

    // 5. Pós-processamento/Limpeza do Evento (OnEventEnd)
    // Passa o dado original, o resultado do Start e 0 (flag fixa)
    evtCtx->vtable->OnEventEnd(eventData, startResult, 0);

    // 6. Retorna resultado da lógica da entidade
    return callbackResult;
}
```

---

### Observações Finais
*   **Padrão "Sandwich"**: A função implementa um padrão clássico de *wrapper* de eventos: `Start -> EntityLogic -> End`.
*   **`uVar3` (startResult)**: O retorno de `OnEventStart` é guardado e repassado *apenas* para `OnEventEnd`. A lógica da entidade (`OnEventCallback`) **não** recebe esse valor diretamente (recebe apenas `evtCtx` e `eventData`).
*   **Blitz3D Context**: `FUN_100b3523` provavelmente mapeia um `THandle` (int) do Blitz3D para o ponteiro C++ interno (`EntityInternal*`). O offset `+0x8` na entidade aponta para a vtable de métodos polimórficos (TypeInfo/Object).