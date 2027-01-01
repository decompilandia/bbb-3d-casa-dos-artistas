# Relatório de Análise: `FUN_100bf4ef`

## 1. Informações Gerais
*   **Endereço:** `0x100bf4ef`
*   **Convenção de Chamada:** Provavelmente `__thiscall` (o primeiro parâmetro `param_1` é `this`).
*   **Nome Provável:** `Entity_InitComponentArray` ou `Object_SetupVTableAndState` (inferência).
*   **Retorno:** `void`.

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `void*` / `Entity*` | Ponteiro para a instância do objeto (`this`). Espera-se que tenha um allocator em `+0x4` e espaço para ponteiro de componente em `+0x198`. |

## 3. Estruturas e Offsets (Inferidos do Uso)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x004` | `Allocator*` | Ponteiro para estrutura de alocação (contém vtable com função de alocação no índice 0). |
| `+0x198` | `ComponentState*` | Ponteiro para a estrutura de estado alocada (44 bytes / 0x2C). |
| **Estrutura Alocada (`ComponentState`)** | **Tamanho: 0x2C (44 bytes)** | |
| `+0x00` | `void*` | Ponteiro para função virtual `FUN_100bf52c` (provavelmente `Update` ou `Tick`). |
| `+0x04` | `void*` | Ponteiro para função virtual `FUN_100bf662` (provavelmente `Render` ou `Destructor`). |
| `+0x08` a `+0x17` | `int[4]` | Array de 4 inteiros inicializados com 0 (flags, contadores ou handles). |
| `+0x18` a `+0x27` | `int[4]` | Array de 4 ponteiros/inteiros inicializados com 0 (ponteiros para sub-objetos ou buffers). |
| *Nota:* O loop escreve 10 `dwords` (40 bytes) a partir de `+0x28` (índice 10), zerando offsets `+0x28` a `+0x4F`. Como a alocação é `0xAC` (172 bytes), há espaço extra não inicializado explicitamente aqui (inferência). |

## 4. Chamadas Importantes
| Endereço | Nome/Assinatura | Contexto |
| :--- | :--- | :--- |
| `**(undefined4 **)(param_1 + 4)` | `Allocator->Alloc` | Chama o alocador virtual do objeto pai para reservar `0xAC` bytes. |
| `FUN_100bf52c` | `vfunc_0` | Atribuído ao primeiro slot da vtable da estrutura alocada. |
| `FUN_100bf662` | `vfunc_1` | Atribuído ao segundo slot da vtable da estrutura alocada. |

## 5. Passo a Passo (Lógica da Função)
1.  **Obtém Alocador:** Lê o ponteiro do alocador em `param_1 + 0x4`.
2.  **Aloca Memória:** Chama a função virtual de alocação (índice 0 da vtable do alocador) passando `this` (`param_1`), `1` (flag/tipo?) e tamanho `0xAC` (172 bytes).
3.  **Armazena Ponteiro:** Salva o ponteiro retornado em `param_1 + 0x198`.
4.  **Configura VTable Inicial:** Escreve `FUN_100bf52c` no offset `+0x00` e `FUN_100bf662` no offset `+0x04` da estrutura alocada.
5.  **Zera Estado (Loop):** Avança 10 `dwords` (offset `+0x28`) e zera 4 `dwords` sequenciais (offsets `+0x28`, `+0x2C`, `+0x30`, `+0x34`).
    *   *Observação:* O código Ghidra mostra `puVar1 = puVar1 + 10` (avança 40 bytes) e depois zera 4 `dwords` (`puVar1[4] = 0; *puVar1 = 0;` dentro do loop). Isso zera offsets `+0x28` a `+0x37` (16 bytes). Os primeiros 10 `dwords` (`+0x00` a `+0x24`) contêm a vtable (2) + 8 `dwords` (provavelmente zerados pelo alocador ou lixo, mas não zerados explicitamente aqui exceto os 2 primeiros da vtable).

## 6. Pseudocódigo Limpo

```c
// Tamanho da alocação: 0xAC (172 bytes)
// Estrutura alocada parece ter uma vtable de 2 ponteiros + dados de estado

typedef struct AllocatorVTable {
    void* (*Alloc)(void* context, int flags, size_t size);
    // ... outros métodos
} AllocatorVTable;

typedef struct Allocator {
    AllocatorVTable* vtable;
} Allocator;

// Estrutura do componente/estado interno (inferência de layout)
typedef struct ComponentState {
    void* vfunc_0;          // +0x00 -> FUN_100bf52c
    void* vfunc_1;          // +0x04 -> FUN_100bf662
    int field_08[8];        // +0x08 a +0x24 (não zerados explicitamente aqui)
    int field_28[4];        // +0x28 a +0x34 (zerados no loop)
    // ... resto dos 0xAC bytes
} ComponentState;

typedef struct Entity {
    // ... campos anteriores
    Allocator* pAllocator;  // +0x04
    // ... campos intermediários
    ComponentState* pComponentState; // +0x198
} Entity;

void Entity_InitComponentArray(Entity* this)
{
    // 1. Aloca 0xAC bytes usando o alocador do objeto
    // Assinatura Alloc: (context, flag, size)
    ComponentState* pState = (ComponentState*)this->pAllocator->vtable->Alloc(this, 1, 0xAC);
    
    // 2. Guarda ponteiro no objeto
    this->pComponentState = pState;

    // 3. Seta ponteiros de função virtual (Mini-VTable)
    pState->vfunc_0 = (void*)FUN_100bf52c; // (inferência: Update/Process)
    pState->vfunc_1 = (void*)FUN_100bf662; // (inferência: Render/Free)

    // 4. Zera campos específicos (offsets +0x28 a +0x34)
    // Loop original: começa no 10º dword (offset 0x28), zera 4 dwords.
    for (int i = 0; i < 4; i++) {
        pState->field_28[i] = 0;
    }
    
    // Nota: Offsets +0x08 a +0x24 (8 dwords) não são zerados explicitamente nesta função.
}
```