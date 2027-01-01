## Relatório de Análise: `FUN_10088efa`

### 1. Nome Provável
`Entity_InitializePhysics` ou `Entity_SetupCollision` (inferência)
*   **Justificativa:** A função verifica um tipo/subtipo de entidade (comparação com 100), limpa/prepara o estado chamando `FUN_10088e35` e registra um callback (`FUN_10089071`) armazenando o handle retornado no offset `0x1C` da estrutura da entidade. O padrão sugere inicialização de sistema de física/colisão para um tipo específico de entidade.

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (EAX/ECX/Stack) | `Entity*` / `int` | `entityPtr` | Ponteiro para a estrutura da entidade (objeto do jogo). |

---

### 3. Passo a Passo (Análise Lógica)

1.  **Preservação do Ponteiro:** Salva `param_1` em `iVar1` para uso posterior (já que `param_1` é sobrescrito na chamada de callback).
2.  **Verificação de Tipo/Subtipo:** Chama `FUN_10088e56(entityPtr)` (provavelmente `Entity_GetType` ou `Entity_GetSubType`).
3.  **Comparação Constante:** Subtrai `100` (0x64) do resultado.
    *   **Caminho Falso (Tipo != 100):** Retorna valor não-zero (o resultado da subtração), indicando falha ou "não processado". Não inicializa física.
    *   **Caminho Verdadeiro (Tipo == 100):**
        1.  Zera `iVar2` (valor de retorno = 0 / Sucesso).
        2.  Chama `FUN_10088e35(entityPtr)` → Provavelmente `Entity_ResetPhysicsState` ou `Entity_ClearCollisionData` (limpa estado anterior).
        3.  Registra Callback: Chama função ponteiro global `DAT_100d10b4` (provavelmente `bbCreateCallback` ou similar do motor Blitz3D) passando:
            *   Contexto/Parâmetros: `0, 0`
            *   Função de Callback: `FUN_10089071` (lógica de colisão/tick de física).
            *   User Data: `entityPtr` (o `this` da entidade).
            *   Parâmetros extras: `0, &param_1` (endereço de variável local, possivelmente para receber ID/Handle).
        4.  Armazena Handle: Salva o retorno do callback (`uVar3`) no offset `0x1C` da estrutura da entidade (`entityPtr->physicsCallbackHandle`).
4.  **Retorno:** Retorna `0` (sucesso) se tipo == 100, caso contrário retorna diferença (erro/código tipo).

---

### 4. Globais, Estruturas e Offsets

#### Globais
| Endereço | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100d10b4` | `g_pfnCreateCallback` / `BB3D_CreateCallback` | `function pointer` | Ponteiro para função de registro de callbacks do motor (inferência: `int (*)(int, int, void*, void*, int, int*)`). |

#### Estrutura da Entidade (`Entity` / `TEntity`) — Offset `param_1` base
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x1C` | `int` / `Handle` | `physicsCallbackHandle` | Handle/ID retornado pelo sistema de callbacks ao registrar `FUN_10089071`. Usado para remoção posterior. |
| *(Outros)* | *(Desconhecido)* | *(Acessados via `FUN_10088e56` / `FUN_10088e35`)* | Provavelmente `type`/`subtype` em offsets baixos (ex: `+0x0`, `+0x4`). |

---

### 5. Chamadas Importantes

| Endereço | Nome Sugerido | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_10088e56` | `Entity_GetSubType` | `int (Entity*)` | Retorna subtipo da entidade. Espera-se `100` para prosseguir. |
| `FUN_10088e35` | `Entity_ResetPhysics` | `void (Entity*)` | Limpa estado de física/colisão anterior da entidade. |
| `DAT_100d10b4` | `BB_CreateCallback` | `int (int, int, void*, void*, int, int*)` | **Função de Motor (Blitz3D).** Registra `FUN_10089071` para ser chamado periodicamente (ex: cada frame ou step de física). |
| `FUN_10089071` | `Entity_PhysicsCallback` | `void (Entity*)` | **Callback de Física/Colisão.** Lógica executada pelo motor para esta entidade (movimento, colisão, resposta). |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Tipos inferidos
typedef struct Entity Entity;
typedef int (*CallbackFunc_t)(void*); // Assinatura genérica do callback do motor
typedef int (*CreateCallback_t)(int a, int b, CallbackFunc_t func, void* userData, int flags, int* outHandle);

// Global: Ponteiro para função do motor Blitz3D (ex: bbCreateCallback)
extern CreateCallback_t g_pfnCreateCallback; // DAT_100d10b4

// Forward declarations das funções auxiliares
int  Entity_GetSubType(Entity* ent);        // FUN_10088e56
void Entity_ResetPhysicsState(Entity* ent); // FUN_10088e35
int  Entity_PhysicsCallback(Entity* ent);   // FUN_10089071

/**
 * Inicializa o sistema de física/colisão para entidades do tipo 100.
 * 
 * @param entity Ponteiro para a entidade.
 * @return 0 se sucesso (tipo 100 inicializado), != 0 caso contrário (código de diferença).
 */
int Entity_InitializePhysics(Entity* entity)
{
    int subType = Entity_GetSubType(entity);
    
    // Verifica se é o tipo específico que possui física customizada (inferência: Tipo 100)
    if (subType != 100) 
    {
        // Retorna diferença (ex: 1 se tipo 101, -50 se tipo 50), indicando "não tratado"
        return subType - 100;
    }

    // Tipo 100 confirmado: Inicialização bem-sucedida (retorno 0)
    int result = 0;

    // 1. Limpa estado físico anterior (velocidade, flags de colisão, etc.)
    Entity_ResetPhysicsState(entity);

    // 2. Registra callback de simulação no motor (Blitz3D)
    //    g_pfnCreateCallback(0, 0, Entity_PhysicsCallback, entity, 0, &dummyHandle);
    int callbackHandle = 0;
    g_pfnCreateCallback(0, 0, (CallbackFunc_t)Entity_PhysicsCallback, entity, 0, &callbackHandle);

    // 3. Armazena handle do callback na entidade (offset 0x1C) para futura remoção (ex: OnDestroy)
    entity->physicsCallbackHandle = callbackHandle; // *(int*)((char*)entity + 0x1C) = callbackHandle;

    return result; // 0
}
```

---

### Observações Finais
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (típico Blitz3D/BB3D). O uso de `&param_1` como último argumento sugere parâmetro de saída (`out parameter`) para o handle.
*   **Magia `100`:** Constante hardcoded. Em um projeto real, seria um `enum EntityType { ..., TYPE_PHYSICS_PROP = 100, ... }`.
*   **Gerenciamento de Memória:** A ausência de verificação de erro no `CreateCallback` sugere confiança no motor ou que a falha é tratada no callback. A limpeza (`FUN_10088e35`) antes de registrar evita callbacks duplicados se a função for chamada múltiplas vezes (ex: reset de fase).