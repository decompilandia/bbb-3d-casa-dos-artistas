# Relatório de Análise: `FUN_100a8bbb`

## 1. Informações Gerais
*   **Endereço:** `0x100a8bbb`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (registro `ECX`/`EDX` não usados explicitamente para args, pilha usada).
*   **Nome Provável:** `Entity_Render` ou `Object_Draw` (inferência: padrão de acesso a array de entidades + chamada de função de desenho via ponteiro global).
*   **Retorno:** `void`

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint` | **ID/Handle da Entidade** (inferência: índice global único codificado). |

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_1016a4a0` (Array de "Baldes"/Chunks de Entidades)
*   **Tipo:** `int *` (Array de ponteiros para blocos de memória).
*   **Indexação:** `param_1 >> 5` (divisão por 32).
*   **Descrição:** Tabela de ponteiros para blocos contíguos de 32 entidades cada.

### Global: `DAT_10100128` (Ponteiro de Função - Inicialização/Setup)
*   **Tipo:** `void (*)(void *this_ptr)`
*   **Contexto:** Chamado se o campo no offset `+8` for zero. Provavelmente inicializa recursos gráficos (mesh, textura, vertex buffer).

### Global: `DAT_10100124` (Ponteiro de Função - Desenho/Render)
*   **Tipo:** `void (*)(void *this_ptr)`
*   **Contexto:** Chamado sempre no final. Função principal de submissão de draw call.

### Estrutura: `EntityRenderData` (Tamanho: `0x24` bytes / 36 bytes)
*   **Base:** `(&DAT_1016a4a0)[index_bucket] + (index_slot * 0x24)`
*   **Campos Conhecidos:**
    | Offset | Tipo | Nome Provável | Descrição |
    | :--- | :--- | :--- | :--- |
    | `+0x0` | `int` | `vtable_ptr` / `flags` | Não acessado diretamente no snippet, mas padrão de objeto. |
    | `+0x8` | `int` | `init_state` / `ref_count` | **Crítico:** Verificado se `== 0`. Incrementado após init. |
    | `+0xC` | `void *` | `render_context` / `mesh_ptr` | Passado para `DAT_10100128` (init) e `DAT_10100124` (draw). |

### Globals de Sincronização (Locks)
*   `FUN_1009de63(0x11)`: **Lock/Enter Critical Section** (inferência: `0x11` = ID do lock de render/entidades).
*   `FUN_1009dec4(0x11)`: **Unlock/Leave Critical Section**.

## 4. Passo a Passo (Lógica da Função)

1.  **Decodifica Índices:**
    *   `bucket_index = param_1 >> 5` (Entity ID / 32).
    *   `slot_offset = (param_1 & 0x1F) * 0x24` (Entity ID % 32 * tamanho struct).
2.  **Calcula Endereço Base da Entidade:**
    *   `entity_ptr = DAT_1016a4a0[bucket_index] + slot_offset`.
3.  **Verifica Necessidade de Inicialização (Lazy Init):**
    *   Se `entity_ptr[+8] == 0` (estado não inicializado):
        1.  Adquire Lock Global (`0x11`).
        2.  **Double-Check Locking:** Verifica `entity_ptr[+8] == 0` novamente (outra thread pode ter inicializado).
        3.  Chama `DAT_10100128(entity_ptr + 0xC)` -> Inicializa recurso gráfico no offset `+0xC`.
        4.  Incrementa `entity_ptr[+8]` (marca como inicializado/refcount=1).
        5.  Libera Lock Global (`0x11`).
4.  **Executa Desenho (Render):**
    *   Chama `DAT_10100124(entity_ptr + 0xC)` -> Submete comando de desenho para o recurso em `+0xC`.
5.  **Retorna.**

## 5. Chamadas Importantes
| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `FUN_1009de63` | `void (int lock_id)` | **Lock** (Seção Crítica Global ID `0x11`). |
| `FUN_1009dec4` | `void (int lock_id)` | **Unlock** (Seção Crítica Global ID `0x11`). |
| `DAT_10100128` | `void (*)(void*)` | **Callback Init Resource** (Ponteiro global). |
| `DAT_10100124` | `void (*)(void*)` | **Callback Draw/Render** (Ponteiro global). |

## 6. Pseudocódigo Limpo (C Style)

```c
// Globals (Inferidos do endereço)
extern void* g_EntityBuckets[];          // DAT_1016a4a0
extern void (*g_pfnInitRenderResource)(void*); // DAT_10100128
extern void (*g_pfnDrawRenderResource)(void*); // DAT_10100124

// Constantes
#define ENTITIES_PER_BUCKET 32
#define ENTITY_STRIDE       0x24
#define OFFSET_INIT_STATE   0x08
#define OFFSET_RENDER_CTX   0x0C
#define LOCK_ID_RENDER      0x11

// Estrutura Inferida (Parcial)
typedef struct {
    char _pad[0x08];      // +0x00
    int  init_state;      // +0x08 (0 = não init, >0 = init/refcount)
    void* render_context; // +0x0C (Mesh/VertexBuffer/Context)
    // ... resto da struct (0x18 bytes restantes)
} EntityRenderData;

void Entity_Render(uint entity_id)
{
    // 1. Localiza bucket e slot
    int bucket_idx = entity_id >> 5;                 // / 32
    int slot_offset = (entity_id & 0x1F) * ENTITY_STRIDE; // % 32 * 36
    
    EntityRenderData* entity = (EntityRenderData*)(
        (char*)g_EntityBuckets[bucket_idx] + slot_offset
    );

    // 2. Lazy Initialization (Thread-Safe Double-Checked Locking)
    if (entity->init_state == 0)
    {
        Lock_CriticalSection(LOCK_ID_RENDER);        // FUN_1009de63(0x11)
        
        // Re-check dentro do lock
        if (entity->init_state == 0)
        {
            // Inicializa recurso gráfico (passa ponteiro para o campo context)
            g_pfnInitRenderResource(&entity->render_context); // DAT_10100128(entity + 0xC)
            
            entity->init_state = 1; // Marca como inicializado
        }
        
        Unlock_CriticalSection(LOCK_ID_RENDER);      // FUN_1009dec4(0x11)
    }

    // 3. Draw Call
    // Passa o contexto de renderização (mesh, etc) para a pipeline
    g_pfnDrawRenderResource(entity->render_context);  // DAT_10100124(entity + 0xC)
}
```