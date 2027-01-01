# Relatório de Análise: `FUN_100acd28`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100acd28` |
| **Nome Provável** | `Entity_GetPropertyOrMethod` (inferência) / `HandleEntityMessage` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (padrão BBB3D/Blitz3D) |
| **Retorno** | `int` (`undefined4`) - Código de erro/Sucesso ou valor de retorno da operação interna. |

### Parâmetros
| Ordem | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| 1 | `void*` / `int` | `entityHandle` | Handle/ponteiro para a entidade alvo (objeto, mesh, pivot, etc.). |
| 2 | `void*` / `int` | `argPtr` | Ponteiro para argumentos adicionais (string de nome de propriedade, valor a setar, etc.). |

---

## 2. Passo a Passo (Análise de Fluxo)

1.  **Inicialização de Contexto Local**
    *   Aloca um buffer de **16 bytes** na stack (`local_14`).
    *   Chama `FUN_100b08c5(local_14)` para inicializar/zerar essa estrutura temporária (provável `TList` temporário, `TVector` ou struct de contexto de parsing).

2.  **Resolução da Entidade**
    *   Chama `FUN_1009cc11(param_1, &DAT_10112ae4)`.
    *   `param_1` é o handle passado pelo chamador.
    *   `DAT_10112ae4` é um **TypeID/ClassID global** (offset `0x10112ae4`) usado para validar se o handle pertence ao tipo esperado (ex: `TEntity`, `TMesh`, `TBrush`).
    *   **Se falhar (`iVar1 == 0`):** Retorna `0xFFFFFFFF` (-1) indicando "Handle inválido" ou "Tipo incompatível".

3.  **Execução da Operação Principal**
    *   Se a entidade é válida (`iVar1 != 0`), chama `FUN_100acd73(local_14, iVar1, param_2)`.
    *   Passa o contexto local inicializado, o ponteiro/estrutura da entidade resolvida (`iVar1`) e o segundo argumento original (`param_2`).
    *   `FUN_100acd73` provavelmente implementa a lógica de *Get/Set Property*, *Call Method* ou *Process Message*.

4.  **Limpeza de Referência**
    *   Chama `FUN_1009afda(iVar1)`.
    *   Provavelmente decrementa contador de referência (`Release`/`DecRef`) ou libera lock temporário obtido em `FUN_1009cc11`.

5.  **Retorno**
    *   Retorna o resultado de `FUN_100acd73` (sucesso `0`, valor da propriedade, ou código de erro).

---

## 3. Globais e Estruturas (Offsets Conhecidos)

| Offset / Endereço | Tipo Provável | Descrição | Uso na Função |
| :--- | :--- | :--- | :--- |
| **`0x10112ae4`** | `int` / `TypeInfo*` | **Global Type Descriptor** (ClassID/TypeID). | Parâmetro de validação de tipo em `FUN_1009cc11`. |
| **`local_14` (Stack -16h)** | `struct [16 bytes]` | **Contexto Temporário** / Buffer de argumentos. | Inicializado por `FUN_100b08c5`; consumido por `FUN_100acd73`. |

> **Nota:** Nenhum acesso direto a campos de estrutura (offsets de membro) é visível neste snippet; a manipulação de campos ocorre dentro das funções chamadas.

---

## 4. Chamadas Importantes (Callees)

| Endereço | Nome Sugerido (inferência) | Função Provável |
| :--- | :--- | :--- |
| `FUN_100b08c5` | `TempContext_Init` / `Vector_Clear` | Inicializa buffer local de 16 bytes (stack). |
| `FUN_1009cc11` | `Entity_ResolveHandle` / `Object_FindByHandleAndType` | Valida `param_1` contra TypeID `0x10112ae4`. Retorna ponteiro interno (`iVar1`) ou 0. |
| `FUN_100acd73` | `Entity_DispatchAction` / `Property_GetSet` | **Lógica central**. Processa `param_2` sobre a entidade `iVar1` usando contexto `local_14`. |
| `FUN_1009afda` | `Entity_ReleaseRef` / `Handle_Unlock` | Libera referência/contador obtida na resolução. |

---

## 5. Pseudocódigo Limpo (Reconstruído)

```c
// Tipos inferidos para legibilidade
typedef int EntityHandle;      // Handle opaco passado por scripts/BB
typedef int EntityPtr;         // Ponteiro interno real (resultado da resolução)
typedef int TypeID;            // Identificador de tipo (ex: OT_ENTITY, OT_MESH)
typedef int ResultCode;        // 0 = Sucesso, -1 = Erro Handle, >0 = Valor/Outro erro

// Global: TypeID esperado para esta operação (ex: "Entity" base type)
extern TypeID g_TargetTypeID;  // Endereço: 0x10112ae4

// Forward declarations das chamadas internas
void    TempContext_Init(void* ctxBuffer);                    // FUN_100b08c5
EntityPtr Entity_ResolveHandle(EntityHandle h, TypeID* type); // FUN_1009cc11
ResultCode Entity_DispatchAction(void* ctx, EntityPtr ent, void* args); // FUN_100acd73
void    Entity_ReleaseRef(EntityPtr ent);                     // FUN_1009afda

/**
 * Processa uma ação (Get/Set Property, Method Call) sobre uma entidade.
 * 
 * @param entityHandle Handle da entidade alvo (vindo do script/VM).
 * @param actionArgs   Ponteiro para estrutura de argumentos (nome prop, valor, etc).
 * @return Código de resultado da operação interna ou -1 se handle inválido.
 */
int Entity_ProcessAction(EntityHandle entityHandle, void* actionArgs)
{
    // 1. Buffer temporário na stack (16 bytes)
    char tempContext[16]; 
    
    // 2. Inicializa contexto temporário
    TempContext_Init(tempContext);

    // 3. Resolve handle para ponteiro interno validando tipo
    EntityPtr internalEnt = Entity_ResolveHandle(entityHandle, &g_TargetTypeID);
    
    if (internalEnt == 0) 
    {
        // Handle inválido, nulo ou tipo errado
        return -1; // 0xFFFFFFFF
    }

    // 4. Executa a ação principal (Get/Set/Call) usando o contexto temp
    ResultCode result = Entity_DispatchAction(tempContext, internalEnt, actionArgs);

    // 5. Libera referência temporária da resolução
    Entity_ReleaseRef(internalEnt);

    // 6. Retorna resultado da operação
    return result;
}
```

---

## 6. Observações Finais (Inferências)

*   **Padrão "Resolve -> Use -> Release"**: Claramente visível. `FUN_1009cc11` faz o *Acquire/Resolve*, `FUN_100acd73` o *Use*, `FUN_1009afda` o *Release*.
*   **Contexto de 16 bytes**: Tamanho pequeno sugere struct simples (ex: `{ int type; int flags; void* data[2]; }`) ou vetor pequeno de argumentos para passar para o dispatcher.
*   **`DAT_10112ae4`**: Provavelmente aponta para um descriptor de tipo global (`TypeInfo` ou `ClassDef`) definindo a classe base "Entity" ou similar no sistema de tipos do Blitz3D.
*   **`FUN_100acd73`**: É a função "irmã" imediata (endereço `0x100acd73` vs `0x100acd28`), quase certamente a implementação do *dispatcher* de propriedades/métodos.