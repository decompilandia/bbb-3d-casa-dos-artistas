## Relatório de Análise: `FUN_1007f7aa` (Blitz3D / BBB3D)

### 1. Nome Provável
**`Buffer_Init`** ou **`StreamBuffer_Create`** (inferência)
*   **Justificativa:** A função aloca um bloco de memória fixo (4096 bytes), inicializa ponteiros de leitura/escrita (`param_1[1] = 0`, `*param_1 = param_1[2]`) e configura flags de estado (heap vs stack/fallback). Típico de inicialização de buffer de I/O ou streaming de áudio/dados.

---

### 2. Parâmetros
| Reg/Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `BufferContext *` | `ctx` | Ponteiro para estrutura de controle do buffer (contexto). A função preenche seus campos. |

---

### 3. Globais e Estruturas (Offsets)

#### Global
| Endereço | Nome Original | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100fe768` | `_DAT_100fe768` | `int` (inferência) | Contador global de buffers ativos ou instâncias alocadas. Incrementado a cada chamada. |

#### Estrutura `BufferContext` (inferência baseada em `param_1` offsets)
Tamanho mínimo: **28 bytes (0x1C)** (índices 0 a 6).

| Offset | Índice `param_1[]` | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | `[0]` | `void *` | `ptr_current` | Ponteiro de posição atual (leitura/escrita). Inicializado = `buffer_base`. |
| `+0x04` | `[1]` | `int` / `size_t` | `offset` / `pos` | Offset lógico atual no buffer. Inicializado = 0. |
| `+0x08` | `[2]` | `void *` | `buffer_base` | Ponteiro base da memória alocada (heap) ou fallback (stack). |
| `+0x0C` | `[3]` | `uint32_t` | `flags` | Flags de estado. **Bit 2 (0x4)**: Fallback/Stack ativo. **Bit 3 (0x8)**: Heap alocado com sucesso. |
| `+0x10` | `[4]` | `undefined4` | `reserved_1` | Parte do fallback (ver `[2] = param_1 + 5`). |
| `+0x14` | `[5]` | `undefined4` | `reserved_2` | Parte do fallback (início do buffer inline/stack). |
| `+0x18` | `[6]` | `size_t` | `capacity` | Capacidade total do buffer em bytes (4096 ou 2). |

> **Nota sobre Fallback (inferência):** Se `malloc` falha, `buffer_base` aponta para `param_1 + 5` (offset `+0x14`), ou seja, usa os últimos 8 bytes da própria struct como buffer de emergência minúsculo (capacidade 2 bytes). Isso sugere que a struct é alocada no stack ou como membro de outro objeto.

---

### 4. Chamadas Importantes
| Endereço / Função | Convenção | Descrição |
| :--- | :--- | :--- |
| `_malloc` | `cdecl` | Aloca 0x1000 bytes (4 KB) no heap. Retorna `NULL` se falhar. |

---

### 5. Passo a Passo (Lógica de Alto Nível)
1.  **Incrementa Contador Global:** `_DAT_100fe768++` (rastreamento de instâncias).
2.  **Tenta Alocar Heap:** Chama `malloc(4096)`.
3.  **Sucesso (`malloc != NULL`):**
    *   Salva ponteiro em `ctx->buffer_base` (`param_1[2]`).
    *   Seta Flag **Heap OK** (`flags |= 0x8`).
    *   Define `capacity = 4096`.
4.  **Falha (`malloc == NULL`):**
    *   Seta Flag **Fallback/Stack** (`flags |= 0x4`).
    *   Aponta `ctx->buffer_base` para área interna da struct (`param_1 + 5`, offset `+0x14`).
    *   Define `capacity = 2` (tamanho residual disponível na struct).
5.  **Inicialização Comum:**
    *   Zera posição lógica: `ctx->offset = 0` (`param_1[1] = 0`).
    *   Aponta ponteiro atual para base: `ctx->ptr_current = ctx->buffer_base` (`*param_1 = param_1[2]`).
6.  **Retorno.**

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Inferência de estrutura baseada nos offsets acessados
typedef struct BufferContext {
    void   *ptr_current;   // +0x00  param_1[0] - Ponteiro atual (read/write head)
    size_t  offset;        // +0x04  param_1[1] - Offset lógico (bytes processados)
    void   *buffer_base;   // +0x08  param_1[2] - Base do buffer (heap ou fallback)
    uint32_t flags;        // +0x0C  param_1[3] - Flags de estado
    // +0x10  param_1[4] - Padding / Reservado (parte do fallback)
    // +0x14  param_1[5] - Início do buffer de fallback inline (stack)
    size_t  capacity;      // +0x18  param_1[6] - Capacidade total em bytes
} BufferContext;

// Flags (inferência)
#define FLAG_FALLBACK_STACK  0x4  // Bit 2: Usando buffer interno (malloc falhou)
#define FLAG_HEAP_ALLOCATED  0x8  // Bit 3: Buffer no heap alocado com sucesso

// Global
extern int g_active_buffer_count; // _DAT_100fe768

void Buffer_Init(BufferContext *ctx)
{
    // 1. Contabilidade global
    g_active_buffer_count++;

    // 2. Tentativa de alocação padrão (4KB)
    void *heap_mem = malloc(0x1000); // 4096 bytes

    if (heap_mem == NULL)
    {
        // --- Caminho de Falha (Fallback Stack/Inline) ---
        ctx->flags |= FLAG_FALLBACK_STACK;      // param_1[3] |= 4
        // Usa os últimos 8 bytes da própria struct (param_1 + 5) como buffer
        ctx->buffer_base = (void *)(ctx + 5);   // param_1[2] = param_1 + 5 (offset +0x14)
        ctx->capacity = 2;                      // param_1[6] = 2 (bytes)
    }
    else
    {
        // --- Caminho Sucesso (Heap) ---
        ctx->flags |= FLAG_HEAP_ALLOCATED;      // param_1[3] |= 8
        ctx->buffer_base = heap_mem;            // param_1[2] = pvVar1
        ctx->capacity = 0x1000;                 // param_1[6] = 4096
    }

    // 3. Inicialização de estado comum
    ctx->offset = 0;                   // param_1[1] = 0
    ctx->ptr_current = ctx->buffer_base; // *param_1 = param_1[2]
}
```