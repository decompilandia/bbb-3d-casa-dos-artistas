# Relatório de Análise: `FUN_100a38da`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100a38da`
*   **Nome Provável:** `Entity_GetProperty` ou `GetEntityField` (inferência)
*   **Assinatura:** `int32_t FUN_100a38da(uint32_t entity_handle)`
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, parâmetro em registrador/pilha).

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint32_t` | Handle/ID da entidade (índice no array global de entidades). |

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo | Descrição | Offset/Índice |
| :--- | :--- | :--- | :--- |
| `DAT_1016a5a0` | `uint32_t` | Contador global do número máximo de entidades alocadas / tamanho do pool (`g_maxEntities` ou `g_entityCount`). | N/A (Valor direto) |
| `DAT_1016a4a0` | `uint32_t *` | **Array de ponteiros para blocos de entidades** (Page Table). Cada entrada aponta para um bloco de 32 entidades. | Base do Page Table |
| **Estrutura da Entidade** | `struct Entity` | Tamanho: **0x24 bytes (36 bytes)**. | Início do bloco + `index * 0x24` |
| `Entity.flags` | `uint8_t` | Byte de flags/status. | **Offset +0x04** |
| `Entity.flags & 1` | `bit 0` | Flag **"Ativo/Existente"** (`ENTITY_FLAG_ALIVE` ou similar). | Bit 0 do byte em +0x04 |

**Lógica de Endereçamento (inferência baseada no código):**
```c
// param_1 >> 5  == param_1 / 32 (Índice do bloco/page)
// param_1 & 0x1f == param_1 % 32 (Índice dentro do bloco)
// Endereço da Entidade = DAT_1016a4a0[page_index] + 4 + (slot_index * 0x24)
```

## 4. Chamadas Importantes (Callees)

| Endereço | Nome Provável | Descrição (inferência) |
| :--- | :--- | :--- |
| `FUN_100a8bbb` | `Entity_Lock` / `Entity_AcquireRef` | Trava a entidade ou incrementa contagem de referência (início de seção crítica). |
| `FUN_100a3937` | `Entity_ReadPropertyInternal` | **Função principal** que lê o valor da propriedade/campo da entidade válida. Retorna o valor lido. |
| `FUN_100a8c1a` | `Entity_Unlock` / `Entity_ReleaseRef` | Destrava a entidade ou decrementa contagem de referência (fim de seção crítica). |
| `FUN_1009dd1d` | `Error_GetLastErrorPtr` | Retorna ponteiro para variável global de código de erro (`g_lastError`). |
| `FUN_1009dd26` | `Error_GetAuxErrorPtr` | Retorna ponteiro para variável global de erro auxiliar (`g_auxError`). |

## 5. Passo a Passo (Análise Lógica)

1.  **Validação do Handle (Bounds Check):**
    *   Verifica se `entity_handle` (`param_1`) é menor que `DAT_1016a5a0` (total de entidades alocadas).
    *   Se **falso**: Salta para **Tratamento de Erro (Passo 5)**.

2.  **Cálculo do Endereço da Entidade (Page Table):**
    *   Calcula `page_index = entity_handle >> 5` (divisão por 32).
    *   Calcula `slot_index = entity_handle & 0x1f` (módulo 32).
    *   Obtém ponteiro base do bloco: `block_ptr = DAT_1016a4a0[page_index]`.
    *   Calcula offset da entidade: `entity_ptr = block_ptr + 4 + (slot_index * 0x24)`.
    *   *Nota:* O `+4` sugere que a estrutura do bloco tem um cabeçalho de 4 bytes ou que o primeiro campo da entidade está em +0x4.

3.  **Validação de Estado (Flag Check):**
    *   Lê o byte em `entity_ptr` (Offset +0x04 da estrutura).
    *   Verifica se o **Bit 0 (mask `1`)** está setado (`flags & 1 != 0`).
    *   Se **falso** (entidade inativa/nula): Salta para **Tratamento de Erro (Passo 5)**.

4.  **Execução Principal (Sucesso):**
    *   Chama `FUN_100a8bbb(entity_handle)` -> **Lock/Adquire**.
    *   Chama `FUN_100a3937(entity_handle)` -> **Leitura Real**. Guarda retorno em `uVar1`.
    *   Chama `FUN_100a8c1a(entity_handle)` -> **Unlock/Libera**.
    *   Retorna `uVar1` (valor da propriedade).

5.  **Tratamento de Erro (Handle Inválido ou Entidade Morta):**
    *   Chama `FUN_1009dd1d()` -> Obtém ponteiro `pLastError`. Define `*pLastError = 9` (Código de Erro: **`ERR_INVALID_HANDLE`** ou **`ERR_ENTITY_NOT_FOUND`**, inferência).
    *   Chama `FUN_1009dd26()` -> Obtém ponteiro `pAuxError`. Define `*pAuxError = 0`.
    *   Retorna `0xFFFFFFFF` (-1) indicando falha.

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Definições de Tipos (inferência)
typedef uint32_t EntityHandle;
typedef int32_t  PropertyValue; // Tipo genérico do retorno

// Globais (inferência de nomes)
extern uint32_t g_maxEntityCount;        // DAT_1016a5a0
extern uint32_t* g_entityPageTable[];    // DAT_1016a4a0 (Array de ponteiros para blocos de 32 entidades)

// Constantes de Erro (inferência)
#define ERR_INVALID_ENTITY_HANDLE 9

// Estrutura da Entidade (Parcial - inferência do layout)
struct EntityBlockHeader { uint32_t blockInfo; }; // 4 bytes header (inferido pelo +4)
struct Entity {
    // Offset 0x00 - 0x03: Desconhecido (provavelmente ponteiro vtable ou next/prev)
    uint8_t  flags;        // Offset 0x04
    uint8_t  padding[3];   // Offset 0x05-0x07
    // ... outros campos até completar 0x24 bytes
};

// Funções Externas (Stubs)
void Entity_Lock(EntityHandle h);           // FUN_100a8bbb
PropertyValue Entity_ReadPropertyInternal(EntityHandle h); // FUN_100a3937
void Entity_Unlock(EntityHandle h);         // FUN_100a8c1a
int32_t* Error_GetLastErrorPtr();           // FUN_1009dd1d
int32_t* Error_GetAuxErrorPtr();            // FUN_1009dd26

// ---------------------------------------------------------
// Função Principal: Obtém valor de propriedade de uma entidade
// ---------------------------------------------------------
PropertyValue Entity_GetProperty(EntityHandle handle)
{
    // 1. Verifica limites do handle
    if (handle >= g_maxEntityCount) {
        goto INVALID_HANDLE_ERROR;
    }

    // 2. Calcula endereço via Page Table (32 entidades por página)
    uint32_t pageIndex = handle >> 5;        // handle / 32
    uint32_t slotIndex = handle & 0x1F;      // handle % 32
    
    uint8_t* pageBase = (uint8_t*)g_entityPageTable[pageIndex];
    if (pageBase == NULL) {                  // Segurança extra (inferência)
        goto INVALID_HANDLE_ERROR;
    }

    // Estrutura da entidade começa em +4 do bloco (pula header do bloco)
    // Tamanho da entidade = 0x24 bytes
    uint8_t* entityPtr = pageBase + 4 + (slotIndex * 0x24);

    // 3. Verifica Flag de Validade (Bit 0 em Offset +0x04)
    // *(entityPtr + 0x04) == flags
    if ((entityPtr[0x04] & 0x01) == 0) {
        goto INVALID_HANDLE_ERROR;
    }

    // 4. Seção Crítica: Lock -> Leitura -> Unlock
    Entity_Lock(handle);
    PropertyValue result = Entity_ReadPropertyInternal(handle);
    Entity_Unlock(handle);

    return result;

// 5. Bloco de Erro Unificado
INVALID_HANDLE_ERROR:
    *Error_GetLastErrorPtr() = ERR_INVALID_ENTITY_HANDLE; // 9
    *Error_GetAuxErrorPtr()  = 0;
    return (PropertyValue)-1; // 0xFFFFFFFF
}
```