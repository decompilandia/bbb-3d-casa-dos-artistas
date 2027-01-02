## Relatório de Análise: `FUN_1001ef2c`

### 1. Nome Provável
**`CarregarRecursosFase`** ou **`InicializarCenaJogo`** (inferência)
*Base: A função cria um dispositivo/recurso gráfico (`IDirect3DDevice9`), carrega texturas/malhas via `D3DXLoadMeshFromX` (provavelmente `FUN_10087150`), configura parâmetros de renderização (matrizes, materiais) e itera sobre um array global de objetos (`DAT_100fad1c`/`DAT_100fad20`) para submissão de geometria (DrawIndexedPrimitive via offset `0x60`).*

---

### 2. Parâmetros
A função não possui parâmetros formais na assinatura (`void`), mas acessa argumentos da pilha do chamador via `unaff_EBP` (convenção `stdcall`/`cdecl`):
*   **`arg_0`** (`[EBP+0x8]`): Ponteiro para estrutura de contexto do jogo/engine (passado para `FUN_100031fb`).
*   **`arg_1`** (`[EBP+0xC]`): Inteiro/Flags (inicializado com `0x100` antes da chamada de criação de malha, sugerindo flags de processamento de malha como `D3DXMESH_MANAGED` ou similar).

---

### 3. Passo a Passo (Fluxo Lógico)

1.  **Inicialização de Sistema/Erro**
    *   Chama `FUN_1007622c` (provavelmente setup de SEH/Error Handling).
    *   Zera variável local de resultado (`local_10 = 0` -> `EBP-0x10`).

2.  **Criação do Dispositivo Gráfico (Direct3D9)**
    *   Chama `(*DAT_100d140c)(...)` -> **`Direct3DCreate9`** (inferência) usando GUID `DAT_100d3490` (provavelmente `IID_IDirect3D9`).
    *   Se falhar (`iVar3 < 0`), pula para limpeza final (`LAB_1001f0d0`).

3.  **Criação do Device (`IDirect3DDevice9`)**
    *   Chama `FUN_10087150(0, &local_14, ...)` -> **`IDirect3D9::CreateDevice`** (inferência).
    *   Armazena ponteiro do device em `local_14` (`EBP-0x14`).
    *   Se falhar, libera interface `IDirect3D9` e sai.

4.  **Obtenção de BackBuffer / SwapChain**
    *   Chama vtable `[Device + 0x10]` (`IDirect3DDevice9::GetBackBuffer` ou `GetSwapChain`) para preencher `local_18` (`EBP-0x18`).

5.  **Setup de Estrutura de Malha/Recurso Local**
    *   Chama `FUN_100063b4(&local_28, arg_1, 0)` -> Prepara descritor de carga (inferência).
    *   Define ponteiro de nome/arquivo (`local_24`): se nulo, usa default `DAT_100d1424`.
    *   Define `arg_1` (stack) = `0x100` (Flags de carga).

6.  **Carregamento de Malha (Mesh) via D3DX**
    *   Chama vtable `[MeshLoader + 0x10]` (provavelmente **`D3DXLoadMeshFromX`** ou similar) passando:
        *   Arquivo (`puVar4`), Flags (`0x100`), Device (`local_18`), Adjacência (`local_178`), Output Mesh (`local_18` sobrescrito?).
    *   Chama vtable `[DAT_100fad3c + 0x98]` -> **`IDirect3DDevice9::SetStreamSource`** ou **`SetIndices`** / Config de Vertex Declaration (inferência, offset `0x98` = 152 bytes = 38º método vtable).

7.  **Configuração de Estado de Renderização (Matrizes/Material)**
    *   `memset(&local_78, 0, 0x50)` -> Zera estrutura `D3DMATERIAL9` / `D3DXMATRIX` stack frame (80 bytes).
    *   `local_78 = 0x50` -> `dwSize` da estrutura.
    *   Copia 4 `D3DXMATRIX` (provavelmente World, View, Proj, Texture) de globais `DAT_100d3728`..`DAT_100d3734` para `local_60`..`local_54`.
    *   Chama vtable `[Device + 0x34]` -> **`IDirect3DDevice9::SetTransform`** (loop via callback `LAB_1001eb4e` para setar as 4 matrizes).

8.  **Loop de Renderização / Submissão de Objetos (Draw Call)**
    *   Itera array global `DAT_100fad1c` até `DAT_100fad20` (array de ponteiros para objetos/entidades).
    *   Para cada índice `uVar5`:
        *   Chama `FUN_100031fb(arg_0)` -> **Verifica se jogo deve continuar / Input / Frame Loop** (inferência). Se retorna 0, **break** (sai do loop).
        *   Pega ponteiro do objeto `puVar1 = array[uVar5]`.
        *   Copia 4 `D3DXVECTOR4` / `D3DMATRIX` (offsets 0, 4, 8, C do objeto) para `local_70`..`local_64` (provavelmente World Matrix do objeto).
        *   Chama vtable `[Device + 0x60]` -> **`IDirect3DDevice9::DrawIndexedPrimitive`** (offset `0x60` = 96 bytes = 24º método) com `local_78` (estado) e flag `1`.
        *   Se sucesso, seta `local_10 = 1` (sucesso parcial/total).

9.  **Limpeza e Finalização**
    *   Chama `FUN_1001e270` -> Libera malha/recursos temporários (inferência).
    *   Libera interfaces COM: `MeshLoader` (`local_18`), `Device` (`local_14`), `D3D9` (`DAT_100fad3c`).
    *   Retorna `local_10` (status de sucesso).

---

### 4. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- |
| **`DAT_100d140c`** | `PFN_Direct3DCreate9` | Ponteiro para função `Direct3DCreate9` (importada). |
| **`DAT_100d3490`** | `GUID` | `IID_IDirect3D9` (parâmetro 1 da criação). |
| **`DAT_100d34a0`** | `D3DPRESENT_PARAMETERS*` | Parâmetros de apresentação (janela, backbuffer, swap effect). |
| **`DAT_100fad3c`** | `IDirect3DDevice9**` | **Global: Ponteiro para o Device D3D9 ativo.** (Inicializado aqui, usado em todo engine). |
| **`DAT_100d3470`** | `GUID` | `IID_IDirect3DDevice9` (usado no `QueryInterface` implícito em `FUN_10087150`). |
| **`DAT_100d1424`** | `char*` | String default: Nome do arquivo de malha/cena (ex: `"scene.x"` ou `"level.b3d"`). |
| **`DAT_100d3480`** | `GUID` | `IID_ID3DXMesh` / `IID_ID3DXBuffer` (interface de saída da carga). |
| **`DAT_100d3460`** | `DWORD` | Flags adicionais ou ponteiro para adjacência buffer. |
| **`DAT_100d3728` .. `DAT_100d3734`** | `D3DXMATRIX[4]` | **Matrizes Globais Padrão:** World, View, Projection, Texture (copiadas para stack `EBP-0x60`). |
| **`DAT_100fad1c`** | `void**` | **Início do Array de Entidades/Objetos Renderizáveis.** |
| **`DAT_100fad20`** | `void**` | **Fim do Array de Entidades** (limite superior). |
| **`LAB_1001eb4e`** | `CALLBACK` | Callback para `IDirect3DDevice9::SetTransform` (enumera matrizes). |
| **`FUN_100031fb`** | `int (void*)` | **Game Loop Tick / ProcessMessage / CheckExit.** Recebe `arg_0` (contexto). Retorna 0 para sair. |
| **`FUN_10087150`** | `HRESULT (..., IDirect3DDevice9**)` | Wrapper `IDirect3D9::CreateDevice`. |
| **`FUN_100063b4`** | `void (struct*, int, int)` | Prepara estrutura `D3DXLOADINFO` ou similar. |
| **`FUN_1001e270`** | `void` | Cleanup de malha temporária (`ID3DXMesh::Release`). |
| **`FUN_10001fd7`** | `void (int)` | Libera referência COM genérica (provavelmente `IUnknown::Release`). |

**Estrutura de Objeto no Array (`DAT_100fad1c[i]`):**
*   Offset `+0x00`: `D3DXVECTOR4` / Linha 0 Matriz Mundo
*   Offset `+0x04`: `D3DXVECTOR4` / Linha 1 Matriz Mundo
*   Offset `+0x08`: `D3DXVECTOR4` / Linha 2 Matriz Mundo
*   Offset `+0x0C`: `D3DXVECTOR4` / Linha 3 Matriz Mundo (Posição)
*   *Tamanho mínimo: 0x10 (16 bytes) ou 0x40 (Matriz 4x4 completa).*

**Estrutura Stack Frame `EBP-0x78` (0x50 bytes):**
*   `+0x00`: `DWORD dwSize` (0x50)
*   `+0x04`..`+0x43`: `D3DMATERIAL9` ou `D3DXMATRIX` + extras (Material + Matrizes concatenadas).
*   `+0x60` (`EBP-0x18`): `D3DXMATRIX` World (Obj)
*   `+0x5C` (`EBP-0x1C`): `D3DXMATRIX` View
*   `+0x58` (`EBP-0x20`): `D3DXMATRIX` Proj
*   `+0x54` (`EBP-0x24`): `D3DXMATRIX` Tex

---

### 5. Chamadas Importantes (VTable Offsets)

| Objeto | Offset VTable | Método Provável (DirectX 9) | Contexto |
| :--- | :--- | :--- | :--- |
| `IDirect3D9` | `+0x00` | `QueryInterface` | Implícito em `FUN_10087150`. |
| `IDirect3D9` | `+0x14` | **`CreateDevice`** | Chamado via `FUN_10087150`. |
| `IDirect3DDevice9` | `+0x10` | **`GetBackBuffer`** / `GetSwapChain` | Obtém surface alvo (`local_18`). |
| `ID3DXMeshLoader` / `D3DX` | `+0x10` | **`D3DXLoadMeshFromX`** | Carrega `.x` file para `ID3DXMesh`. |
| `IDirect3DDevice9` | `+0x98` | **`SetStreamSource`** (idx 38) | Configura Vertex Buffer da malha carregada. |
| `IDirect3DDevice9` | `+0x34` | **`SetTransform`** (idx 13) | Seta World/View/Proj via callback. |
| `IDirect3DDevice9` | `+0x60` | **`DrawIndexedPrimitive`** (idx 24) | **Draw Call principal** dentro do loop. |
| `IUnknown` (Mesh/Device/D3D) | `+0x08` | **`Release`** | Limpeza de todos os objetos COM. |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Inferências marcadas com (inferência)
// Tipos baseados em Direct3D9 SDK

// Globals (inferência)
extern IDirect3DDevice9** g_ppDevice;          // DAT_100fad3c
extern void** g_pEntityArrayStart;             // DAT_100fad1c
extern void** g_pEntityArrayEnd;               // DAT_100fad20
extern D3DXMATRIX g_matWorldDefault;           // DAT_100d3728
extern D3DXMATRIX g_matViewDefault;            // DAT_100d372c
extern D3DXMATRIX g_matProjDefault;            // DAT_100d3730
extern D3DXMATRIX g_matTexDefault;             // DAT_100d3734
extern char* g_szDefaultMeshPath;              // DAT_100d1424

// Forward declarations
HRESULT WINAPI Direct3DCreate9(UINT SDKVersion); // DAT_100d140c
int __stdcall GameLoopTick(void* pContext);      // FUN_100031fb
void __stdcall CleanupTempMesh();                // FUN_1001e270
void __stdcall ComRelease(IUnknown* p);          // FUN_10001fd7

// Callback para SetTransform (inferência)
void __stdcall SetTransformCallback(D3DTRANSFORMSTATETYPE state, D3DXMATRIX* pMatrix, void* pContext);

int __stdcall CarregarRecursosFase(void* pGameContext, int dwLoadFlags)
{
    HRESULT hr;
    IDirect3D9* pD3D = NULL;
    IDirect3DDevice9* pDevice = NULL;
    IDirect3DSurface9* pBackBuffer = NULL; // ou ID3DXMesh* pMesh (inferência: local_18 serve para ambos)
    int bSuccess = FALSE;                  // EBP-0x10
    D3DMATERIAL9 material;                 // EBP-0x78 (size 0x50)
    D3DXMATRIX matObjectWorld;             // EBP-0x70 (4x D3DXVECTOR4)
    void* pMeshLoader = NULL;              // EBP-0x14 (interface temporária carga)
    char* pMeshFile = NULL;                // EBP-0x24

    // 1. Init D3D
    Sys_InitErrorHandling(); // FUN_1007622c

    hr = Direct3DCreate9(D3D_SDK_VERSION, &pD3D); // via DAT_100d140c
    if (FAILED(hr)) goto Cleanup_D3D;

    g_ppDevice = &pDevice; // Armazena globalmente (inferência: DAT_100fad3c = &pDevice)

    // 2. Create Device
    hr = CreateDeviceWrapper(pD3D, 0, &pMeshLoader, 0, 0); // FUN_10087150 -> IDirect3D9::CreateDevice
    if (FAILED(hr)) goto Release_D3D;

    // 3. Get BackBuffer / SwapChain (para passar para D3DXLoadMesh)
    hr = pDevice->GetBackBuffer(0, 0, D3DBACKBUFFER_TYPE_MONO, &pBackBuffer); // vtable +0x10
    if (FAILED(hr)) goto Release_Device;

    // 4. Prepara Load Info
    D3DXLOADUSERDATA loadInfo; // struct local EBP-0x28
    PrepareLoadInfo(&loadInfo, dwLoadFlags, 0); // FUN_100063b4

    pMeshFile = loadInfo.pSrcFile; // EBP-0x24
    if (!pMeshFile) pMeshFile = g_szDefaultMeshPath;
    dwLoadFlags = 0x100; // Override flags (D3DXMESH_MANAGED | D3DXMESH_32BIT ?)

    // 5. Carrega Malha (D3DXLoadMeshFromX via vtable +0x10 do loader)
    // Nota: pMeshLoader aqui é provavelmente uma interface ID3DXBuffer/ID3DXMesh temporária ou o próprio Device
    hr = LoadMeshFromXWrapper(pMeshLoader, 
                              &IID_ID3DXMesh,       // DAT_100d3470
                              &loadInfo, 
                              pMeshFile, 
                              dwLoadFlags, 
                              pBackBuffer,          // Device/Surface
                              &pMeshLoader,         // Output: ppAdjacency / ppMesh (reuso var)
                              &dwLoadFlags);        // Output: pNumMaterials
    if (FAILED(hr)) goto Release_BackBuffer;

    // 6. Config Vertex Stream / Indices (vtable +0x98 = SetStreamSource)
    hr = pDevice->SetStreamSource(0, pMeshLoader, 0, sizeof(VERTEX)); // Inferência args
    if (FAILED(hr)) goto Release_BackBuffer;

    // 7. Setup Render States (Matrizes + Material)
    memset(&material, 0, sizeof(material));
    material.dwSize = sizeof(material); // 0x50 (D3DMATERIAL9 size em DX9? Não, Material é menor. Provavelmente struct custom c/ matrizes)
    
    // Copia matrizes globais para stack local (EBP-0x60 .. EBP-0x54)
    D3DXMATRIX* pStackMats = (D3DXMATRIX*)(EBP - 0x60); // Inferência layout
    pStackMats[0] = g_matWorldDefault;
    pStackMats[1] = g_matViewDefault;
    pStackMats[2] = g_matProjDefault;
    pStackMats[3] = g_matTexDefault;

    // Seta transformações (World, View, Proj, Texture) via Callback
    hr = pDevice->SetTransform(D3DTS_WORLD, &pStackMats[0]); // Loop interno via LAB_1001eb4e
    // ... repete para View, Proj, Texture ...
    if (FAILED(hr)) goto Release_BackBuffer;

    // 8. Loop Principal de Renderização / Submissão
    CleanupTempMesh(); // FUN_1001e270 (Libera malha anterior se houver)

    uint entityCount = (uint)(g_pEntityArrayEnd - g_pEntityArrayStart) / 4;
    for (uint i = 0; i < entityCount; i++)
    {
        // Verifica se jogo continua (Processa mensagens, input, etc)
        if (GameLoopTick(pGameContext) == 0) // FUN_100031fb
            break;

        // Pega matriz mundo do objeto (4x D3DXVECTOR4 = Matriz 4x4 transposta ou vetores)
        Entity* pEnt = (Entity*)g_pEntityArrayStart[i];
        matObjectWorld.m[0] = pEnt->m0; // Offsets 0, 4, 8, C
        matObjectWorld.m[1] = pEnt->m1;
        matObjectWorld.m[2] = pEnt->m2;
        matObjectWorld.m[3] = pEnt->m3;

        // Atualiza World Matrix no Device (implícito no DrawIndexedPrimitive params ou SetTransform anterior)
        // A struct 'material' (EBP-0x78) parece conter a matriz final concatenada ou estado completo.

        // Draw Call: DrawIndexedPrimitive (vtable +0x60)
        hr = pDevice->DrawIndexedPrimitive(
                    D3DPT_TRIANGLELIST, 
                    0, 0, 
                    pEnt->vertexCount, // Inferência
                    0, 
                    pEnt->primCount,   // Inferência
                    &material,         // Estado/Matrizes (EBP-0x78)
                    1                  // Flag (Indexed?)
                );
        
        if (SUCCEEDED(hr))
            bSuccess = TRUE;
    }

Release_BackBuffer:
    if (pBackBuffer) pBackBuffer->Release(); // Via FUN_1001e270 / FUN_10001fd7

Release_Device:
    if (pMeshLoader) pMeshLoader->Release(); // Interface temporária carga
    if (pDevice) pDevice->Release();

Release_D3D:
    if (pD3D) pD3D->Release();
    g_ppDevice = NULL;

Cleanup_D3D:
    return bSuccess;
}
```