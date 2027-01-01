# Relatório de Análise: `FUN_1007fcd8`

## 1. Informações Gerais
*   **Endereço:** `0x1007FCD8`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB)
*   **Nome Provável:** `EntityGetField` / `GetEntityProperty` / `BBGetEntityField` (inferência)
*   **Retorno:** `int` (`undefined4`) — Valor do campo solicitado ou `-1` (erro).

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `uint` | `entityHandle` / `index` | Handle/índice da entidade alvo (provavelmente índice em array global de entidades). |

## 3. Globais e Estruturas (Offsets)

| Símbolo / Endereço | Tipo Inferido | Descrição | Offsets Relevantes |
| :--- | :--- | :--- | :--- |
| `DAT_1012f920` | `uint` | **`g_entityCount`** ou **`g_maxEntities`** | Limite superior para validação do handle. |
| `DAT_1012f820` | `uint *` / `EntityBucket *` | **`g_entityBuckets`** | Array de ponteiros para "baldes" (buckets) de entidades (32 entidades por balde). |
| **Estrutura Bucket** | `struct EntityBucket` | Bloco contendo 32 slots de entidade. | `+0x4`: Início do array de slots (`EntitySlot[32]`). |
| **Estrutura Slot** | `struct EntitySlot` | Representa uma entidade ativa/inativa. | `+0x0`: **Flags** (`byte`, bit 0 = ativo/existe).<br>`+0x24`: Tamanho do slot (**36 bytes / 0x24**). |
| `FUN_1007ab41` | `int *` | **`BBGetErrorPtr`** | Retorna ponteiro para variável global de código de erro. |
| `FUN_1007ab4a` | `int *` | **`BBGetResultPtr`** | Retorna ponteiro para variável global de resultado/retorno. |

> **Nota sobre Indexação (inferência):**
> O cálculo `(&DAT_1012f820)[index >> 5] + 4 + (index & 0x1f) * 0x24` indica:
> 1.  `index >> 5` (div por 32): Seleciona o bucket.
> 2.  `index & 0x1f` (mod 32): Seleciona o slot dentro do bucket.
> 3.  `+ 4`: Pula header do bucket (provavelmente contador ou ponteiro next).
> 4.  `* 0x24`: Tamanho do slot (36 bytes).

## 4. Chamadas Importantes (Callees)

| Endereço | Nome Sugerido | Propósito Inferido |
| :--- | :--- | :--- |
| `FUN_100859c1` | `EntityPreAccess` / `LockEntity` | Preparação/Validação pré-leitura (ex: sync, ref count). |
| `FUN_1007fd35` | `EntityReadField` / `GetFieldValue` | **Lógica central** de leitura do campo/propriedade da entidade. |
| `FUN_10085a20` | `EntityPostAccess` / `UnlockEntity` | Limpeza pós-leitura. |
| `FUN_1007ab41` | `BBGetErrorPtr` | Obtém ponteiro para `g_lastError`. |
| `FUN_1007ab4a` | `BBGetResultPtr` | Obtém ponteiro para `g_lastResult`. |

## 5. Passo a Passo (Lógica)

1.  **Validação de Limites:** Verifica se `entityHandle < g_entityCount` (`DAT_1012f920`).
2.  **Cálculo de Endereço do Slot:**
    *   Bucket Index = `entityHandle >> 5`.
    *   Slot Index = `entityHandle & 0x1F`.
    *   Endereço Base Bucket = `g_entityBuckets[BucketIndex]`.
    *   Endereço Slot = `BaseBucket + 0x4 + SlotIndex * 0x24`.
3.  **Validação de Existência:** Lê `byte` em `SlotAddress + 0x0` (Flags). Testa **bit 0** (`& 1`).
    *   Se **ativo (1)**: Prossegue.
    *   Se **inativo (0)**: Vai para tratamento de erro (Passo 7).
4.  **Pré-Acesso:** Chama `FUN_100859c1(entityHandle)`.
5.  **Leitura do Valor:** Chama `FUN_1007fd35(entityHandle)`. Armazena retorno em `uVar1`.
6.  **Pós-Acesso:** Chama `FUN_10085a20(entityHandle)`.
7.  **Retorno Sucesso:** Retorna `uVar1` (valor lido).
8.  **Tratamento de Erro (Handle inválido ou entidade inexistente):**
    *   `*BBGetErrorPtr() = 9` (Código de erro 9: "Invalid Entity Handle" / "Entity does not exist" - inferência).
    *   `*BBGetResultPtr() = 0`.
    *   Retorna `0xFFFFFFFF` (-1).

## 6. Pseudocódigo Limpo (C Style)

```c
// Globals (inferidos)
extern uint g_entityCount;              // DAT_1012f920
extern EntityBucket* g_entityBuckets;   // DAT_1012f820

// Estruturas (inferidas do layout de memória)
struct EntitySlot {
    uint8_t flags;      // +0x0: Bit 0 = Ativo/Existente
    char pad[0x23];     // +0x1 a +0x23 (Total 0x24 bytes)
    // Provavelmente contém: type, ptr_dados, campos_variaveis...
};

struct EntityBucket {
    uint32_t header;    // +0x0: Contador ou ponteiro next (inferência)
    EntitySlot slots[32]; // +0x4: Início dos slots (32 * 0x24 = 0x484 bytes)
};

// Funções Auxiliares (inferidas)
extern void EntityPreAccess(uint handle);      // FUN_100859c1
extern int  EntityReadField(uint handle);      // FUN_1007fd35
extern void EntityPostAccess(uint handle);     // FUN_10085a20
extern int* BBGetErrorPtr();                   // FUN_1007ab41
extern int* BBGetResultPtr();                  // FUN_1007ab4a

// ---------------------------------------------------------

int EntityGetField(uint entityHandle)
{
    // 1. Validação de Range
    if (entityHandle >= g_entityCount) {
        goto ERROR_INVALID_HANDLE;
    }

    // 2. Cálculo do Slot (Bucket/Slot indexing)
    uint bucketIndex = entityHandle >> 5;        // / 32
    uint slotIndex   = entityHandle & 0x1F;      // % 32
    
    EntityBucket* bucket = g_entityBuckets[bucketIndex];
    if (!bucket) goto ERROR_INVALID_HANDLE;      // Segurança extra (inferência)

    EntitySlot* slot = &bucket->slots[slotIndex]; // bucket + 0x4 + slotIndex * 0x24

    // 3. Validação Flag Ativo (Bit 0)
    if ((slot->flags & 1) == 0) {
        goto ERROR_INVALID_HANDLE;
    }

    // 4. Fluxo de Sucesso
    EntityPreAccess(entityHandle);               // FUN_100859c1
    int fieldValue = EntityReadField(entityHandle); // FUN_1007fd35
    EntityPostAccess(entityHandle);              // FUN_10085a20

    return fieldValue;

ERROR_INVALID_HANDLE:
    // 5. Tratamento de Erro Padrão Blitz3D
    *BBGetErrorPtr() = 9;    // ERR_INVALID_ENTITY (inferência)
    *BBGetResultPtr() = 0;
    return -1;               // 0xFFFFFFFF
}
```