# Relatório de Análise: `FUN_100e83fa`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100e83fa`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador).
*   **Nome Provável:** `RenderPrimitive_Execute` ou `DrawIndexedPrimitive_Wrapper` (inferência).
*   **Retorno:** `int` (código de erro `HRESULT` estilo DirectX).

```c
int FUN_100e83fa(int param_1, int param_2, undefined4 param_3, undefined4 param_4);
```

## 2. Parâmetros
| Reg/Pilha | Nome | Tipo | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `pDeviceContext` / `pVertexBuffer` | `int*` | Ponteiro para estrutura de contexto do dispositivo ou buffer de vértices (acessado em `+8`). |
| `param_2` | `primCount` / `vertexCount` | `int` | Contagem de primitivas ou vértices a processar. Usado como contador de loop. |
| `param_3` | `pIndexData` / `flags` | `undefined4` | Passado diretamente para a chamada virtual (offset `0x4c`). |
| `param_4` | `vertexStride` / `pUserData` | `undefined4` | Passado diretamente para a chamada virtual (offset `0x4c`). |

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_1013dc9c`
*   **Tipo:** `int**` (Ponteiro para ponteiro de vtable / Interface COM).
*   **Uso:** Verificado se nulo (`== 0`). Se válido, desreferenciado para chamar método virtual no offset `0x4c`.
*   **Contexto:** Provavelmente representa a interface **`IDirect3DDevice9`** (ou `IDirect3DDevice8`) do DirectX, armazenada globalmente pelo motor Blitz3D. O offset `0x4c` (76 decimal) corresponde ao 19º método da vtable (índice 18).

### Estrutura Acessada via `param_1` (Quando Global é Nulo)
*   **Base:** `param_1`
*   **Offset `+8` (0x8):** Início de um array de estruturas de **16 bytes** (4 `undefined4` / 4 `int`).
*   **Loop:** Itera `param_2` vezes, avançando `puVar1 += 4` (16 bytes) a cada iteração.
*   **Campos Zerados (por iteração):**
    *   `*(param_1 + 8 + i*16)     = 0` (Campo 0)
    *   `*(param_1 + 8 + i*16 + 4) = 0` (Campo 1)
    *   `*(param_1 + 8 + i*16 + 8) = 0` (Campo 2 - inferido, pois `puVar1[1]` zera o segundo dword, `*puVar1` zera o primeiro; o loop avança 4 dwords, zerando implicitamente 4 dwords por iteração? **Correção**: O código zera `*puVar1` e `puVar1[1]` (2 dwords), depois avança `puVar1 + 4` (4 dwords). **Há um gap de 2 dwords não zerados explicitamente por iteração**, ou o código zerou 2 de 4 dwords da struct).
    *   *Análise do Assembly/Decompilação:*
        ```c
        puVar1[1] = 0; // Zera offset +4 relativo ao puVar1 atual
        *puVar1 = 0;   // Zera offset +0 relativo ao puVar1 atual
        puVar1 = puVar1 + 4; // Avança 16 bytes (4 ints)
        ```
        **Estrutura Inferida (16 bytes):**
        ```c
        struct VertexElement / PrimitiveDesc { // Tamanho 0x10 (inferência)
            int field_0x0; // Zerado
            int field_0x4; // Zerado
            int field_0x8; // NÃO zerado explicitamente (gap)
            int field_0xC; // NÃO zerado explicitamente (gap)
        };
        ```

## 4. Chamadas Importantes
1.  **Chamada Virtual (Offset `0x4c` na VTable de `DAT_1013dc9c`):**
    *   `(**(code **)(*DAT_1013dc9c + 0x4c))(param_1, param_2, param_3, param_4);`
    *   **Mapeamento DirectX 9 (inferência forte):**
        *   `IDirect3DDevice9` VTable Offset `0x4C` (76) -> **`DrawIndexedPrimitive`** (Índice 18).
        *   Assinatura: `HRESULT DrawIndexedPrimitive(D3DPRIMITIVETYPE Type, INT BaseVertexIndex, UINT MinVertexIndex, UINT NumVertices, UINT StartIndex, UINT PrimCount);`
        *   *Nota:* A assinatura da função analisada tem 4 parâmetros + `this`. `DrawIndexedPrimitive` tem 6 parâmetros + `this`. Pode ser um wrapper interno do Blitz3D que empacota argumentos, ou `DrawPrimitive` (Offset `0x44` / 68) / `DrawPrimitiveUP` (Offset `0x54` / 84). No entanto, `0x4C` é exatamente `DrawIndexedPrimitive` no DX9 SDK padrão.
    *   **Mapeamento DirectX 8 (inferência):**
        *   Offset `0x4C` -> **`DrawIndexedPrimitive`** (Índice 18 também no DX8).

## 5. Passo a Passo (Lógica de Fluxo)

1.  **Verificação de Dispositivo:** Checa se o ponteiro global do dispositivo gráfico `DAT_1013dc9c` está inicializado (não nulo).
2.  **Caminho de Fallback (Device Nulo):**
    *   Se `param_2` (contagem) > 0:
        *   Aponta `puVar1` para `param_1 + 8` (offset 0x8 da estrutura de entrada).
        *   Loop `param_2` vezes:
            *   Zera os dois primeiros `DWORDs` (8 bytes) da estrutura atual apontada por `puVar1`.
            *   Avança `puVar1` em 16 bytes (tamanho da estrutura).
    *   Retorna **`0xFFFFFC18`** (Valor inteiro signed: **-1000** decimal). Provavelmente código de erro customizado: `ERR_DEVICE_LOST` ou `ERR_NOT_INITIALIZED` (inferência).
3.  **Caminho Normal (Device Válido):**
    *   Recupera a VTable do dispositivo (`*DAT_1013dc9c`).
    *   Chama o método virtual no offset `0x4C` (19º método), passando os 4 parâmetros originais.
    *   Retorna o `HRESULT` da chamada do DirectX.

## 6. Pseudocódigo Limpo

```c
// Definições de Tipos (Inferidos)
typedef struct _D3DDevice_VTable {
    // ... 18 métodos anteriores ...
    HRESULT (__stdcall *DrawIndexedPrimitive)(void* pDevice, int param_1, int param_2, undefined4 param_3, undefined4 param_4); // Offset 0x4C
    // ...
} D3DDevice_VTable;

typedef struct _PrimitiveDesc { // Tamanho 0x10 bytes (Inferido)
    int field_0;  // Zerado no fallback
    int field_4;  // Zerado no fallback
    int field_8;  // Não tocado no fallback
    int field_C;  // Não tocado no fallback
} PrimitiveDesc;

typedef struct _RenderContext { // Estrutura apontada por param_1 (Inferido)
    // ... campos 0x0 a 0x7 ...
    PrimitiveDesc primitives[1]; // Array flexível começando em offset 0x8
} RenderContext;

// Global
extern D3DDevice_VTable** g_ppD3DDevice; // DAT_1013dc9c

// Códigos de Erro (Inferidos)
#define BB3D_ERR_DEVICE_NULL 0xFFFFFC18 // -1000

// Função Principal
int RenderPrimitive_Execute(RenderContext* pContext, int primCount, undefined4 arg3, undefined4 arg4)
{
    // 1. Verifica se o device Direct3D foi criado
    if (g_ppD3DDevice == NULL) 
    {
        // 2. Fallback: Limpa dados locais da primitiva se contador > 0
        if (primCount > 0) 
        {
            PrimitiveDesc* pDesc = &pContext->primitives[0]; // param_1 + 8
            
            do 
            {
                pDesc->field_0 = 0;
                pDesc->field_4 = 0;
                // field_8 e field_C não são zerados (comportamento original)
                
                pDesc++; // Avança sizeof(PrimitiveDesc) == 16 bytes (puVar1 + 4)
                primCount--;
            } while (primCount != 0);
        }
        
        // Retorna erro de device não inicializado
        return BB3D_ERR_DEVICE_NULL; 
    }

    // 3. Device válido: Delega para DrawIndexedPrimitive (Offset 0x4C na VTable)
    //    Assinatura real do DX9: DrawIndexedPrimitive(Type, BaseIdx, MinVert, NumVert, StartIdx, PrimCount)
    //    Aqui passa 4 args + this. Provavelmente wrapper interno do Blitz.
    return (*g_ppD3DDevice)->DrawIndexedPrimitive(pContext, primCount, arg3, arg4);
}
```