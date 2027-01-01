## Relatório de Análise: `FUN_100b7ea4`

### 1. Informações Gerais
*   **Endereço:** `0x100b7ea4`
*   **Convenção de Chamada:** `__cdecl` (limpeza de stack pelo chamador), com passagem de `this` via registrador `ECX` (típico `__thiscall` do MSVC) ou primeiro argumento na stack.
*   **Nome Provável:** `ProcessEntityRender` / `Entity_RenderHook` / `BB3D_RenderEntity` (inferência)
*   **Propósito Geral:** Preparar e executar a renderização de uma entidade/objeto 3D, invocando seu método virtual de "Update/PreRender", chamando rotinas globais de setup de cena/câmera e, por fim, despachando o desenho via pipeline gráfico (provavelmente Direct3D 7/8).

---

### 2. Parâmetros
| Reg/Stack | Tipo (inferido) | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (`ECX`/Stack) | `Entity*` / `TObject*` / `void**` | `pEntity` | Ponteiro para a instância do objeto/entidade. O primeiro DWORD aponta para a **vtable** (tabela de métodos virtuais). |

> **Nota:** `unaff_retaddr` é um artefato do descompilador (Ghidra) representando o endereço de retorno original na stack (`[EBP+4]`). Ele é usado aqui como um objeto `this` para uma chamada virtual no final da função, sugerindo que o chamador (provavelmente a loop principal de render) passa a si mesmo ou um contexto de "Renderer/Scene" como `this` para o callee.

---

### 3. Análise Passo a Passo

1.  **Chamada Virtual 1 (Offset `+8` na VTable):**
    *   `(**(code **)(*param_1 + 8))();`
    *   Chama o 3º método virtual (índice 2) do objeto `param_1` sem argumentos adicionais (além do `this` implícito).
    *   **Inferência:** Provavelmente `Entity::Update()` ou `Entity::PreRender()` — lógica de atualização de transformação, animação ou culling antes de desenhar.

2.  **Chamada `FUN_100b8000`:**
    *   `FUN_100b8000();`
    *   Rotina global sem argumentos aparentes.
    *   **Inferência:** Setup de estado de render global (ex: `SetupViewMatrix`, `BeginScene`, `SetWorldTransform` identidade).

3.  **Chamada `FUN_1009e50e`:**
    *   `FUN_1009e50e();`
    *   Outra rotina global sem argumentos.
    *   **Inferência:** Configuração de iluminação, material padrão, ou estado de textura/stencil para o frame/entidade atual.

4.  **Chamada Virtual 2 no Endereço de Retorno (Offset `+0xC`):**
    *   `(**(code **)(*unaff_retaddr + 0xc))(unaff_retaddr, auStack_d0);`
    *   Usa o endereço de retorno da função (`unaff_retaddr`) como se fosse um ponteiro para objeto (`this`).
    *   Chama o 4º método virtual (índice 3) desse "objeto chamador".
    *   Passa um buffer local `auStack_d0` (192 bytes) como argumento de saída.
    *   **Inferência Crítica:** O chamador (loop de render) implementa uma interface (ex: `IRenderContext` ou `TCamera`). O método índice 3 provavelmente é `GetViewProjectionMatrix`, `GetRenderParams` ou `FillRenderContext`. O buffer `auStack_d0` recebe matrizes (View/Proj/World) ou parâmetros de shader/FFP.

5.  **Chamada Final `FUN_100f8a28` (Draw Call):**
    *   `FUN_100f8a28(&DAT_10114058, &DAT_10119678, auStack_d0);`
    *   Função de baixo nível de submissão de geometria (DrawIndexedPrimitive / DrawPrimitiveUP wrapper).
    *   **Argumentos:**
        1.  `&DAT_10114058`: Provavelmente **Vertex Buffer** / `TVertexBuffer*` / `IDirect3DVertexBuffer7*`.
        2.  `&DAT_10119678`: Provavelmente **Index Buffer** / `TIndexBuffer*` / `IDirect3DIndexBuffer7*` ou descritor de malha/primitiva.
        3.  `auStack_d0`: Contexto de render preenchido no passo anterior (matrizes WVP, materiais, handles de textura).

---

### 4. Globais e Estruturas (Offsets)

| Endereço / Offset | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- |
| `*param_1 + 0` | `void**` | **VTable** da Entidade (`param_1`). |
| `*param_1 + 8` | `void (*)(Entity*)` | **VTable[2]**: Método `PreRender` / `UpdateTransform`. |
| `*unaff_retaddr + 0` | `void**` | **VTable** do Contexto/Renderer (Chamador). |
| `*unaff_retaddr + 0xC` | `void (*)(Renderer*, void* outBuffer)` | **VTable[3]**: Método `GetRenderContext` / `BuildMatrixPalette`. |
| `auStack_d0` (Stack `-0xD0`) | `BYTE[192]` | **Struct `RenderContext` / `MatrixPalette`** (inferência). Tamanho 192 bytes = 3x `D3DMATRIX` (3x64=192) ou 2x Matrix + extras. Provavelmente: `World`, `View`, `Projection` ou `ViewProj`, `World`, `Lighting`. |
| `DAT_10114058` | `void*` / `VertexBuffer*` | **Global Vertex Buffer** (Geometria estática ou mesh atual). |
| `DAT_10119678` | `void*` / `IndexBuffer*` / `Mesh*` | **Global Index Buffer / Mesh Descriptor** (Topologia). |
| `FUN_100b8000` | `void ()` | Rotina de Setup de Cena/Frame. |
| `FUN_1009e50e` | `void ()` | Rotina de Setup de Estado/Material. |
| `FUN_100f8a28` | `void (VB*, IB*, Context*)` | **Wrapper Draw Call** (Provavelmente `IDirect3DDevice7::DrawIndexedPrimitive` ou similar). |

---

### 5. Chamadas Importantes (Resumo)

| Endereço | Nome Sugerido (inferência) | Tipo | Relevância |
| :--- | :--- | :--- | :--- |
| `VTable[Entity+8]` | `Entity_PreRender` | Virtual | Lógica específica da entidade (animação, culling local). |
| `FUN_100b8000` | `Renderer_BeginEntityPass` | Global | Estado global por entidade. |
| `FUN_1009e50e` | `Renderer_ApplyDefaultMaterial` | Global | Reset/Set de material/textura base. |
| `VTable[Renderer+0xC]` | `Renderer_GetRenderContext` | Virtual (Caller) | **Ponte crítico:** Passa matrizes/parâmetros do motor para o draw call. |
| `FUN_100f8a28` | `Video_DrawIndexedPrimitive` | Global (Low-level) | Submissão real à API gráfica (D3D7/8). |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Tamanho inferido do buffer de contexto (matrizes WVP, etc.)
#define RENDER_CONTEXT_SIZE 192 

// Forward declarations das globais/chamadas
extern void Renderer_SetupEntityPass(void);          // FUN_100b8000
extern void Renderer_ApplyBaseState(void);           // FUN_1009e50e
extern void Video_SubmitDrawCall(void* pVB, void* pIB, void* pContext); // FUN_100f8a28

// Globais de geometria (provavelmente setados pelo loader da mesh/entidade)
extern void* g_pCurrentVertexBuffer;   // DAT_10114058
extern void* g_pCurrentIndexBuffer;    // DAT_10119678

// Estrutura inferida para o buffer de stack
typedef struct _RenderContext { // Size 0xC0 (192)
    // Exemplo layout provável (D3DMATRIX = 4x4 float = 64 bytes)
    D3DMATRIX matWorld;      // +0x00
    D3DMATRIX matView;       // +0x40
    D3DMATRIX matProjection; // +0x80
    // ou ViewProj combinada + World + Lighting...
} RenderContext;

// VTable Offsets (Inferidos)
#define VTABLE_ENTITY_PRERENDER   2  // Offset 8
#define VTABLE_RENDERER_GETCTX    3  // Offset 0xC

void Entity_RenderHook(Entity* pEntity, void* pCallerRendererContext)
{
    // 1. Pre-Render da Entidade (Virtual Call: pEntity->vtable[2]())
    // Atualiza transformação local, bounding box, animação, etc.
    typedef void (__thiscall *fnPreRender)(Entity*);
    ((fnPreRender)pEntity->vtable[VTABLE_ENTITY_PRERENDER])(pEntity);

    // 2. Setup Global do Renderer para esta entidade
    Renderer_SetupEntityPass();      // FUN_100b8000

    // 3. Aplica estado base (material default, Z-buffer, etc)
    Renderer_ApplyBaseState();       // FUN_1009e50e

    // 4. Obtém Contexto de Render (Matrizes View/Proj/World combinadas) do Caller
    // O 'caller' (loop de render/câmera) expõe interface via vtable no endereço de retorno.
    // Virtual Call: pCallerRendererContext->vtable[3](pCallerRendererContext, &localContext)
    RenderContext localContext; // auStack_d0
    typedef void (__thiscall *fnGetContext)(void* pRenderer, RenderContext* pOut);
    ((fnGetContext)*(void**)pCallerRendererContext)[VTABLE_RENDERER_GETCTX])(
        pCallerRendererContext, 
        &localContext
    );

    // 5. Draw Call Final
    // Submete VB/IB ativos com o contexto calculado (matrizes, handles de textura)
    Video_SubmitDrawCall(
        g_pCurrentVertexBuffer,   // &DAT_10114058
        g_pCurrentIndexBuffer,    // &DAT_10119678
        &localContext
    );
}
```

---

### 7. Observações Finais & Inferências Críticas

1.  **Arquitetura "Caller as Interface":** O uso de `unaff_retaddr` (endereço de retorno) como `this` para uma chamada virtual é **altamente atípico** para C++ padrão, mas comum em **Blitz3D (BBB3D)** / engines scriptadas onde a VM ou o loop principal expõe uma "Interface de Contexto" no frame de stack do chamador para evitar passar ponteiros extras. Confirma que o motor usa uma convenção de chamada customizada ou assembly glue.
2.  **Buffers Globais (`DAT_...`):** O uso de VBs/IBs globais sugere que a entidade (`param_1`) **não** carrega sua própria geometria diretamente, ou que a geometria ativa é setada globalmente *antes* desta chamada (ex: `SetMesh(mesh)` chama esta função depois).
3.  **Tamanho do Buffer (192 bytes):** Fortemente sugestivo de **3 Matrizes 4x4 (float)**. Candidatos: `World`, `View`, `Projection` OU `WorldViewProj`, `World`, `View` OU `BoneMatrices[3]` (skinning simples).
4.  **Ausência de `this` em `FUN_100b8000`/`FUN_1009e50e`:** Indica que estas rotinas operam em **estado global singleton** (o "Renderer" global do Blitz3D), não no objeto entidade.