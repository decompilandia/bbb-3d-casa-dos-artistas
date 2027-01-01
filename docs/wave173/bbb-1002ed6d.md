# Relatório de Análise: `FUN_1002ed6d`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1002ED6D`
*   **Convenção de Chamada:** `__thiscall` (Método de instância C++)
*   **Nome Sugerido:** `RenderEntity_IndexedPrimitive` ou `DrawMeshSection` (inferência)
*   **Retorno:** `void`

### Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `int *` | `this` / `pEntity` | Ponteiro para a estrutura da entidade/objeto renderizável (provavelmente `TMesh` ou `TEntity`). |
| `Stack[+4]` | `undefined4` | `argTexture` / `param_2` | Handle/ID de textura ou estado de renderização (passado direto para API gráfica). |
| `Stack[+8]` | `undefined4` | `argFlags` / `param_3` | Flags de renderização (ex: transparência, culling) (passado direto para API gráfica). |
| `Stack[+C]` | `int` | `startIndex` / `param_4` | Índice inicial do buffer de índices (vértices) para desenhar. |
| `Stack[+10]` | `int` | `primCount` / `param_5` | Quantidade de primitivas (triângulos) a renderizar. |

---

## 2. Análise Passo a Passo

1.  **Chama `FUN_1002eca4`**:
    *   Provavelmente configura o estado do pipeline gráfico (SetRenderState, SetTexture, SetStreamSource, SetIndices) ou valida/atualiza buffers dinâmicos antes do *Draw Call* (inferência).

2.  **Acesso à Interface Gráfica (vtable)**:
    *   `*param_1`: Ponteiro para a vtable da classe base da entidade.
    *   `(*param_1 + 0xC)`: Offset `0xC` na vtable. Aponta para um sub-objeto gerenciador de dispositivo/renderizador (ex: `TGraphics`, `IDirect3DDevice9*` wrapper) (inferência).
    *   `**(int **)(*param_1 + 0xC)`: Dereferencia o ponteiro para obter a vtable do **Dispositivo Gráfico**.
    *   `+ 0x80`: Offset `0x80` (128 decimal) na vtable do dispositivo.
        *   **Contexto DirectX 9:** Offset `0x80` corresponde a **`DrawIndexedPrimitive`** (inferência forte baseada em `IDirect3DDevice9` vtable layout).
    *   Chama a função virtual com 8 argumentos (convenção `stdcall`/`thiscall` para COM).

3.  **Preparação dos Argumentos para `DrawIndexedPrimitive`**:
    *   `Arg1 (this)`: `*(int **)(*param_1 + 0xC)` -> Ponteiro para a interface do Device.
    *   `Arg2 (Type)`: `4` -> **`D3DPT_TRIANGLELIST`** (Valor 4 no enum `D3DPRIMITIVETYPE`).
    *   `Arg3 (BaseVertexIndex)`: `param_1[1]` -> Offset base de vértice (provavelmente `m_nBaseVertex` ou `VertexBufferOffset`).
    *   `Arg4 (MinVertexIndex)`: `param_2` -> Passado como recebido (geralmente 0).
    *   `Arg5 (NumVertices)`: `param_3` -> Passado como recebido (geralmente contagem total de vértices no buffer).
    *   `Arg6 (StartIndex)`: `param_1[2] + param_4 * 6`
        *   `param_1[2]`: Offset base do Index Buffer (inferência: `m_nBaseIndex`).
        *   `param_4 * 6`: `startIndex * 6`. **Indica que cada "unidade" de `param_4` salta 6 índices (2 triângulos / 1 Quad)** (inferência).
    *   `Arg7 (PrimitiveCount)`: `param_5 * 3`
        *   `param_5 * 3`: `primCount * 3`. **Confirma que `param_5` é contagem de "Quads" (2 tris) ou grupos de 3 vértices, convertendo para contagem de Triângulos** (inferência).
    *   `Arg8 (Flags)`: `0` -> Nenhuma flag especial (`D3DDRAWINDEXED` flags).

---

## 3. Globais e Estruturas (Offsets Inferidos)

### Estrutura: `RenderEntity` (Tamanho mínimo: `0x10` bytes) - `param_1`
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void **` | `vfptr` | Ponteiro para tabela virtual da Entidade. |
| `+0x04` | `int` | `m_nBaseVertexIndex` | Argumento `BaseVertexIndex` para Draw Call. |
| `+0x08` | `int` | `m_nBaseIndexOffset` | Offset base no Index Buffer (em índices). |
| `+0x0C` | `RenderDevice *` | `m_pRenderDevice` | Ponteiro para o objeto gerenciador do Device Gráfico. |

### Estrutura: `RenderDevice` (vtable em `m_pRenderDevice`)
| Offset VTable | Função Padrão DX9 | Descrição |
| :--- | :--- | :--- |
| `+0x80` | `DrawIndexedPrimitive` | Desenha primitivas indexadas. |

### Função Externa
*   **`FUN_1002eca4`**: `SetupRenderState` / `PrepareDraw` (inferência). Chamada antes do Draw Call.

---

## 4. Chamadas Importantes
1.  **`FUN_1002eca4()`**: Setup de estado (Texturas, Shaders, Vertex Declaration, Stream Source).
2.  **`IDirect3DDevice9::DrawIndexedPrimitive` (vtable +0x80)**: Chamada real de desenho na GPU.
    *   **Tipo Primitiva:** `TRIANGLELIST` (4).
    *   **Index Buffer:** Offset calculado dinamicamente (`Base + StartIndex * 6`).
    *   **Contagem:** `PrimCount * 3` (Triângulos).

---

## 5. Pseudocódigo Limpo (C++)

```cpp
// Estruturas inferidas (inferência)
struct RenderDevice; // Wrapper IDirect3DDevice9

struct RenderEntity {
    void** vfptr;                 // 0x00
    int m_nBaseVertexIndex;       // 0x04 -> BaseVertexIndex (Arg3)
    int m_nBaseIndexOffset;       // 0x08 -> StartIndex Base (Arg6 base)
    RenderDevice* m_pDevice;      // 0x0C -> Device pointer
    // ... outros membros
};

// Offset 0x80 na vtable do RenderDevice == DrawIndexedPrimitive
typedef void (__stdcall *DrawIndexedPrimitive_t)(
    RenderDevice* pDevice,
    int PrimitiveType,      // D3DPRIMITIVETYPE
    int BaseVertexIndex,
    int MinVertexIndex,
    int NumVertices,
    int StartIndex,
    int PrimitiveCount,
    int Flags
);

// Função de setup de estado (inferência)
void __cdecl SetupRenderState(); // FUN_1002eca4

// ---------------------------------------------------------
// FUN_1002ed6d -> RenderEntity::DrawSection
// ---------------------------------------------------------
void __thiscall RenderEntity::DrawSection(
    void* argTextureState,   // param_2: Passado para MinVertexIndex (geralmente 0)
    void* argVertexCount,    // param_3: Passado para NumVertices
    int startQuadIndex,      // param_4: Índice inicial do "Quad" (unidade de 6 índices)
    int quadCount            // param_5: Quantidade de "Quads" (unidade de 2 triângulos)
) {
    // 1. Prepara estado (Texturas, Vertex Buffers, Shaders)
    SetupRenderState(); 

    // 2. Recupera ponteiro do Device via vtable da Entidade (+0xC)
    RenderDevice* pDevice = this->m_pDevice; 
    
    // 3. Recupera função DrawIndexedPrimitive da vtable do Device (+0x80)
    //    *(void***)pDevice -> vtable do Device
    //    (*(void***)pDevice)[0x80/4] -> DrawIndexedPrimitive
    DrawIndexedPrimitive_t pfnDrawIndexedPrimitive = 
        (DrawIndexedPrimitive_t)(*(void***)pDevice)[32]; // 0x80 / 4 = 32

    // 4. Executa Draw Call
    //    Tipo: 4 = D3DPT_TRIANGLELIST
    //    StartIndex: m_nBaseIndexOffset + (startQuadIndex * 6) 
    //       -> Cada "Quad" = 2 Triângulos = 6 Índices.
    //    PrimitiveCount: quadCount * 3 
    //       -> Cada "Quad" = 2 Triângulos. 
    //       -> NOTA: Multiplicação por 3 sugere que 'quadCount' pode ser contagem de vértices/3 
    //          ou a unidade de entrada é diferente. Assumindo que param_5 é "Grupos de 3 índices".
    pfnDrawIndexedPrimitive(
        pDevice,
        4,                              // D3DPT_TRIANGLELIST
        this->m_nBaseVertexIndex,       // BaseVertexIndex
        (int)argTextureState,           // MinVertexIndex (geralmente 0)
        (int)argVertexCount,            // NumVertices
        this->m_nBaseIndexOffset + startQuadIndex * 6, // StartIndex
        quadCount * 3,                  // PrimitiveCount (Triângulos)
        0                               // Flags
    );
}
```

## 6. Observações Finais
*   A multiplicação por **6** no `StartIndex` e por **3** no `PrimitiveCount` sugere fortemente que a API de alto nível (Blitz3D/BBB3D) trabalha com **"Quads" (2 Triângulos / 6 Índices)** como unidade básica, convertendo para a API nativa (DirectX 9) que espera **Triângulos** (inferência).
*   `param_2` e `param_3` são passados diretamente para `MinVertexIndex` e `NumVertices`. Em cenários típicos, `MinVertexIndex=0` e `NumVertices` é o total de vértices no Vertex Buffer ativo.
*   A chamada `FUN_1002eca4` sem argumentos sugere uso de estado global ou `this` implícito (registrador `ECX` preservado ou global `g_pRenderer`).