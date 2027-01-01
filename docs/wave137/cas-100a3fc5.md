# Relatório de Análise: `FUN_100a3fc5`

## 1. Informações Gerais
*   **Endereço:** `0x100a3fc5`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Nome Provável:** `EntityCallMethod` ou `InvokeEntityMethod` (inferência)
*   **Retorno:** `int` (Código de erro ou resultado do método; `-1` em falha de validação)

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `uint` | `entityHandle` / `index` | Identificador/índice da entidade (provavelmente índice em array global). |
| `param_2` | `undefined4` | `arg1` / `methodId` | Primeiro argumento genérico (pode ser ID do método ou `self`/`this`). |
| `param_3` | `undefined4` | `arg2` | Segundo argumento genérico. |

## 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo | Descrição | Offset/Índice |
| :--- | :--- | :--- | :--- |
| `DAT_1016a5a0` | `uint` | **`g_maxEntities`** ou **`g_entityCount`** | Limite superior para validação do `param_1`. |
| `DAT_1016a4a0` | `uint *` | **`g_entityTable`** (Array de ponteiros para "buckets") | Base da tabela de hash/array de entidades. |
| **Estrutura do Bucket/Slot** | `struct EntitySlot` | Acessado via `g_entityTable[index >> 5]` | Tamanho do slot: **`0x24` bytes** (36 bytes). |
| `+ 0x04` | `byte` | **`flags`** | Bit 0 (`& 1`): Flag de "Ativo/Existente/Valido". |
| `+ 0x00` ... `+ 0x23` | `bytes` | Demais dados da entidade (desconhecidos). | |

**Fórmula de Acesso ao Slot:**
`SlotPtr = g_entityTable[entityHandle >> 5] + 4 + (entityHandle & 0x1F) * 0x24`

## 4. Chamadas Importantes (Callees)

| Endereço | Nome Provável | Descrição (inferência) |
| :--- | :--- | :--- |
| `FUN_100a8bbb` | `EntityLock` / `EnterEntityCriticalSection` | Trava a entidade para acesso exclusivo (início da seção crítica). |
| `FUN_100a402a` | `EntityExecuteMethod` / `DispatchMethod` | **Núcleo da lógica:** Executa o método real da entidade com `param_2`, `param_3`. |
| `FUN_100a8c1a` | `EntityUnlock` / `LeaveEntityCriticalSection` | Libera a trava da entidade (fim da seção crítica). |
| `FUN_1009dd1d` | `GetLastErrorPtr` / `GetThreadErrorVar` | Retorna ponteiro para variável de erro da thread (escrita `9`). |
| `FUN_1009dd26` | `GetLastResultPtr` / `GetThreadResultVar` | Retorna ponteiro para variável de resultado da thread (escrita `0`). |

## 5. Passo a Passo (Lógica)

1.  **Validação de Limites:** Verifica se `entityHandle` (`param_1`) é menor que `g_maxEntities` (`DAT_1016a5a0`).
2.  **Validação de Existência:** Calcula o endereço do slot na `g_entityTable`.
    *   Índice do bucket: `entityHandle >> 5` (divisão por 32).
    *   Índice no bucket: `entityHandle & 0x1F` (módulo 32).
    *   Offset do slot: `4 + index_in_bucket * 0x24`.
    *   Verifica se o byte de `flags` (offset `+0`) tem o **bit 0 setado** (`& 1 != 0`).
3.  **Caminho de Sucesso (Entidade Válida):**
    1.  Chama `FUN_100a8bbb(entityHandle)` → **Trava a entidade**.
    2.  Chama `FUN_100a402a(entityHandle, param_2, param_3)` → **Executa o método/dispatch**.
    3.  Chama `FUN_100a8c1a(entityHandle)` → **Destrava a entidade**.
    4.  Retorna o valor retornado por `FUN_100a402a`.
4.  **Caminho de Falha (Entidade Inválida/Índice Fora dos Limites):**
    1.  Obtém ponteiro de erro via `FUN_1009dd1d()` e define `*ptr = 9` (Código de erro: **Entidade Inválida / Handle Inválido** (inferência)).
    2.  Obtém ponteiro de resultado via `FUN_1009dd26()` e define `*ptr = 0`.
    3.  Retorna `0xFFFFFFFF` (-1).

## 6. Pseudocódigo Limpo (C Style)

```c
// Globals (Inferidos do endereçamento)
extern uint g_maxEntities;          // DAT_1016a5a0
extern uint* g_entityTable;         // DAT_1016a4a0 (Array de 32-bit pointers para buckets)

// Estrutura inferida do Slot (Tamanho 0x24 bytes)
typedef struct {
    uint8_t flags;      // +0x00: Bit 0 = Ativo/Valido
    uint8_t pad[3];
    // ... 32 bytes de dados da entidade ...
} EntitySlot; // Size 0x24

// Códigos de Erro (Inferidos)
#define ERR_INVALID_ENTITY 9

int EntityCallMethod(uint entityHandle, uint32_t arg1, uint32_t arg2)
{
    // 1. Verifica limite superior do handle
    if (entityHandle >= g_maxEntities) {
        goto INVALID_HANDLE;
    }

    // 2. Calcula ponteiro para o slot (Bucket indexing: 32 entities per bucket)
    // Bucket index = entityHandle / 32
    // Slot index  = entityHandle % 32
    EntitySlot* bucket = (EntitySlot*)g_entityTable[entityHandle >> 5];
    EntitySlot* slot = (EntitySlot*)((uint8_t*)bucket + 4 + (entityHandle & 0x1F) * sizeof(EntitySlot));
    // Nota: O '+4' sugere um header de 4 bytes no bucket antes do array de slots.

    // 3. Verifica flag de validade (Bit 0)
    if ((slot->flags & 1) == 0) {
        goto INVALID_HANDLE;
    }

    // --- ENTIDADE VÁLIDA ---
    
    // 4. Trava entidade (Seção Crítica / Ref Count)
    EntityLock(entityHandle);                 // FUN_100a8bbb

    // 5. Dispatch/Execução do método real
    int result = EntityExecuteMethod(entityHandle, arg1, arg2); // FUN_100a402a

    // 6. Destrava entidade
    EntityUnlock(entityHandle);               // FUN_100a8c1a

    return result;

INVALID_HANDLE:
    // 7. Tratamento de Erro Global (Thread Local Storage)
    *GetLastErrorPtr() = ERR_INVALID_ENTITY;  // FUN_1009dd1d -> *ptr = 9
    *GetLastResultPtr() = 0;                  // FUN_1009dd26 -> *ptr = 0
    return -1;                                // 0xFFFFFFFF
}
```

## 7. Observações Finais
*   A estrutura de dados sugere um **Pool de Entidades com 32 slots por bucket** (comum em engines Blitz para cache locality).
*   O `+4` no cálculo do offset do bucket implica que cada bucket tem um cabeçalho de 4 bytes (possivelmente contador de slots ativos ou ponteiro para próximo bucket).
*   O par `Lock/Unlock` garante thread-safety ou integridade de estado durante o dispatch do método.
*   O código de erro `9` é escrito em uma variável global/TLS, padrão Blitz3D para `RuntimeError` ou similar.