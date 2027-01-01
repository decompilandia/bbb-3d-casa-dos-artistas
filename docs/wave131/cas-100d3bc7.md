# Relatório de Análise: `FUN_100d3bc7` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Informações Gerais
*   **Endereço:** `0x100d3bc7`
*   **Convenção de Chamada:** `cdecl` / `thiscall` (provavelmente `thiscall` pois `param_1` é usado como ponteiro `this`).
*   **Nome Provável:** `CleanupEntityResources` / `ReleaseEntityReferences` / `Entity_Shutdown` (inferência).
*   **Retorno:** `int` (Bool: `1` = Sucesso/Limpeza realizada, `0` = Falha/Estado inválido).

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `Entity*` / `struct Entity*` | Ponteiro para a instância da entidade/objeto do jogo (ponteiro `this`). |

## 3. Globais e Estruturas (Offsets)

### Globais
| Endereço | Nome Provável | Tipo | Uso no Código |
| :--- | :--- | :--- | :--- |
| `DAT_1013a9d4` | `g_GameState` / `g_IsInitialized` | `int` | Flag global de estado. Se `0`, define `DAT_101337d8 = 2`. |
| `DAT_1013a9d0` | `g_Renderer` / `g_GraphicsDevice` | `IDirect3DDevice9*` / `void**` (vtable) | Usado para chamar método no offset `0x14` (provavelmente `BeginScene` ou `Clear` ou similar). |
| `DAT_101337d8` | `g_ErrorCode` / `g_LastState` | `int` | Código de estado/erro global. Setado para `2` (se `g_GameState==0`) ou `0xB` (11) (se entidade inválida). |

### Estrutura da Entidade (`param_1` / `Entity`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0xA24` | `Component*` / `SubSystem*` | `pComponent` | Ponteiro para um subcomponente crítico (provavelmente `Model` / `Mesh` / `RenderComponent`). |

### Estrutura do Componente (`pComponent` / `piVar1`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `Resource*` / `D3DResource*` | `pResource` | Ponteiro para recurso gráfico (Vertex Buffer, Texture, Mesh nativo). Se `!= 0`, dispara limpeza. |
| `+0x4` | `RefCounted*` / `IUnknown*` | `pRefObject` | Ponteiro para objeto com contagem de referência (vtable em `*piVar2`). Liberado via `Release` (offset `0x8`). |

### VTables Conhecidas (Inferidas)
*   **`DAT_1013a9d0` (Device/Renderer):** Offset `0x14` -> `Method_14(args: 0,0,0,0)`.
*   **`*pResource` (Recurso Gráfico):** Offset `0x54` -> `Method_54(this, 0)`.
*   **`pRefObject` (Objeto COM/RefCounted):** Offset `0x8` -> `Release(this)` (Padrão COM `IUnknown::Release`).

## 4. Chamadas Importantes (Call Graph)
1.  `g_Renderer->vtable[0x14/4](g_Renderer, 0, 0, 0, 0)` -> **Render Call** (inferência: `BeginScene` / `SetRenderState` / `Clear`).
2.  `pResource->vtable[0x54/4](pResource, 0)` -> **Resource Cleanup/Release** (inferência: `Release` / `Invalidate` / `Unload`).
3.  `pRefObject->vtable[0x8/4](pRefObject)` -> **COM Release** (Decrementa ref count, deleta se 0).

## 5. Passo a Passo (Lógica da Função)
1.  **Obtém Componente:** Lê `param_1 + 0xA24` para obter ponteiro `piVar1` (Componente principal).
2.  **Checa Estado Global (`DAT_1013a9d4`):**
    *   **Se `0` (Não inicializado/Inválido):**
        *   Define `DAT_101337d8 = 2` (Código de erro/estado).
        *   Retorna `0` (Falha).
    *   **Se `!= 0` (Inicializado):**
        *   **Valida Componente:** Se `piVar1 == NULL`, define `DAT_101337d8 = 11 (0xB)` e retorna `0`.
        *   **Valida Recurso Interno:** Se `*piVar1 == NULL` (recurso não alocado), pula limpeza direta do recurso, mas prossegue para limpar `piVar1[1]`.
        *   **Limpeza do Recurso Gráfico (Se `*piVar1 != 0`):**
            1.  Chama `g_Renderer->Method_14(0,0,0,0)` (Prepara device/contexto).
            2.  Chama `(*piVar1)->Method_54(0)` (Libera/Invalida recurso específico no device).
        *   **Libera Objeto Referenciado (`piVar1[1]`):**
            *   Se `piVar1[1] != NULL`: Chama `Release()` (offset `0x8` na vtable do objeto). Zera `piVar1[1]`.
        *   Retorna `1` (Sucesso).

## 6. Pseudocódigo Limpo (C Style)

```c
// Inferências de tipos marcadas com (inferência)

// Definições de Structs Parciais (inferência)
typedef struct _D3DResourceVTable {
    // ... offsets 0x0 a 0x50 ...
    void (__stdcall *Method_54)(void* this, int arg); // Offset 0x54
} D3DResourceVTable;

typedef struct _D3DResource {
    D3DResourceVTable* vtable;
} D3DResource;

typedef struct _RefCountedVTable {
    // ... QueryInterface (0), AddRef (4) ...
    void (__stdcall *Release)(void* this); // Offset 0x8
} RefCountedVTable;

typedef struct _RefCounted {
    RefCountedVTable* vtable;
} RefCounted;

typedef struct _RendererVTable {
    // ...
    void (__stdcall *Method_14)(void* this, int a, int b, int c, int d); // Offset 0x14
} RendererVTable;

typedef struct _Component { // Tamanho >= 0x8
    D3DResource*   pResource;   // Offset 0x0
    RefCounted*    pRefObject;  // Offset 0x4
} Component;

typedef struct _Entity { // Tamanho >= 0xA28
    char padding[0xA24];
    Component* pComponent;      // Offset 0xA24
} Entity;

// Globais (inferência)
extern int      g_GameState;        // DAT_1013a9d4
extern void**   g_Renderer;         // DAT_1013a9d0 (ponteiro para vtable)
extern int      g_LastErrorCode;    // DAT_101337d8

int __thiscall CleanupEntityResources(Entity* this) {
    Component* pComp = this->pComponent; // Offset 0xA24

    // 1. Checa estado global do jogo/engine
    if (g_GameState == 0) {
        g_LastErrorCode = 2; // Estado inválido para limpeza
        return 0;
    }

    // 2. Valida se entidade possui componente
    if (pComp == NULL) {
        g_LastErrorCode = 11; // 0xB: Componente ausente
        return 0;
    }

    // 3. Limpeza do Recurso Gráfico Principal (pComp->pResource)
    if (pComp->pResource != NULL) {
        // Prepara Device/Renderer (inferência: BeginScene, SetRenderTarget, etc)
        // Chamada: g_Renderer->vtable[0x14/4](g_Renderer, 0, 0, 0, 0);
        ((RendererVTable*)g_Renderer)->Method_14(g_Renderer, 0, 0, 0, 0);

        // Libera/Invalida recurso no Device (inferência: Release, Unload, Invalidate)
        // Chamada: pResource->vtable[0x54/4](pResource, 0);
        pComp->pResource->vtable->Method_54(pComp->pResource, 0);
    }

    // 4. Libera Objeto Secundário com RefCount (pComp->pRefObject)
    if (pComp->pRefObject != NULL) {
        // Chamada COM Standard Release (Offset 0x8)
        pComp->pRefObject->vtable->Release(pComp->pRefObject);
        pComp->pRefObject = NULL; // Zera ponteiro para evitar double-free
    }

    return 1; // Sucesso
}
```