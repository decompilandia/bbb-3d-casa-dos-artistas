# Relatório de Análise: `FUN_100a8c1a`

## 1. Informações Gerais
*   **Endereço:** `0x100a8c1a`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Nome Provável:** `CallEntityMethod` / `InvokeEntityCallback` / `ExecuteEntityFunction` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
| Tipo | Nome | Descrição |
| :--- | :--- | :--- |
| `uint` | `param_1` | **Handle/ID da Entidade** (inferência). Codifica o índice do array de pools (bits altos) e o índice do slot dentro do pool (bits baixos). |

## 3. Globais e Estruturas (Offsets)

| Símbolo / Endereço | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `DAT_10100134` | `void (*)(void*)` ** | **Ponteiro de Função Global** (Function Pointer). Aponta para a rotina de despacho/execução do método da entidade (inferência). |
| `DAT_1016a4a0` | `uint*` / `PoolHeader*` | **Array de Ponteiros para Pools de Entidades** (Entity Pool Array). Cada entrada aponta para a base de um bloco de memória (pool) contendo múltiplas entidades. |
| **Offset `0xC`** | `uint` / `Entity*` | **Offset da Base de Dados do Pool** (inferência). Pulado a partir do ponteiro do pool (`DAT_1016a4a0[index]`) para alcançar o início do array de slots de entidade (provavelmente pula cabeçalho do pool: contagem, capacidade, etc.). |
| **Tamanho do Slot: `0x24` (36 bytes)** | `Entity` / `EntitySlot` | **Tamanho da Estrutura da Entidade** (Stride). Cada entidade ocupa 36 bytes no pool. |

## 4. Chamadas Importantes
*   **Chamada Indireta via `DAT_10100134`**:
    *   Chama a função apontada por `DAT_10100134` passando o ponteiro calculado para a estrutura da entidade específica (`Entity*`).
    *   Provavelmente executa lógica específica do tipo da entidade (Update, Render, Message Handling, etc.) (inferência).

## 5. Passo a Passo (Lógica Interna)

1.  **Calcular Índice do Pool (`pool_index`)**:
    *   Desloca `param_1` 5 bits para a direita (`param_1 >> 5`), equivalente a dividir por 32.
    *   Seleciona qual pool (bloco de memória) contém a entidade.
2.  **Obter Ponteiro Base do Pool (`pool_base_ptr`)**:
    *   Acessa `DAT_1016a4a0[pool_index]` para obter o endereço base do pool alocado.
3.  **Calcular Índice do Slot (`slot_index`)**:
    *   Aplica máscara `0x1F` (`param_1 & 0x1f`) em `param_1`, obtendo o resto da divisão por 32 (índice 0-31 dentro do pool).
4.  **Calcular Endereço da Entidade (`entity_ptr`)**:
    *   Início dos dados: `pool_base_ptr + 0xC` (pula cabeçalho do pool).
    *   Offset do slot: `slot_index * 0x24` (tamanho da entidade * índice).
    *   Resultado: `&DAT_1016a4a0[pool_index][0xC] + slot_index * 0x24`.
5.  **Executar Callback**:
    *   Chama a função global `DAT_10100134` passando `entity_ptr` como argumento.

## 6. Pseudocódigo Limpo

```c
// Definições de tipo inferidas para clareza
typedef void (*EntityCallbackFunc)(void* entity_ptr); // Assinatura inferida para DAT_10100134
typedef struct EntityPoolHeader EntityPoolHeader;     // Estrutura opaca do cabeçalho do pool (tamanho >= 0xC)
typedef char EntityData[0x24];                        // Dados da entidade (36 bytes)

// Globais (Endereços originais mantidos)
extern EntityCallbackFunc* g_pEntityDispatchFunc;     // DAT_10100134
extern EntityPoolHeader** g_ppEntityPools;            // DAT_1016a4a0 (Array de ponteiros para pools)

void CallEntityMethod(uint entity_handle)
{
    // 1. Decodifica Handle: Pool Index (bits 5+) e Slot Index (bits 0-4)
    int pool_index  = (int)entity_handle >> 5;        // Divide por 32 (tamanho do pool)
    int slot_index  = entity_handle & 0x1F;           // Módulo 32 (índice no pool)

    // 2. Obtém ponteiro para o pool selecionado
    EntityPoolHeader* pPool = g_ppEntityPools[pool_index];
    if (!pPool) return; // Segurança implícita (inferência)

    // 3. Calcula ponteiro para a entidade específica
    // Pula cabeçalho do pool (0xC bytes) + offset do slot (slot_index * 36 bytes)
    void* pEntity = (void*)((uintptr_t)pPool + 0xC + slot_index * 0x24);

    // 4. Invoca a função de despacho/global associada à entidade
    // Ex: Update, Render, HandleMessage, etc. dependendo do estado do motor
    (*g_pEntityDispatchFunc)(pEntity);
}
```