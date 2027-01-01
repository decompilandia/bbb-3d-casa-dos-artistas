# Relatório de Análise: `FUN_100f7fee` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Nome Provável
**`RenderMesh_ProcessVertices`** ou **`Mesh_TransformAndCopyVertices`** (inferência)
*   **Justificativa:** A função recebe um contexto de mesh/objeto (`param_1`), dados de vértices/índices (`param_2`), um buffer de destino opcional (`param_3`) e um buffer de saída (`param_4`). Ela zera o buffer de saída se `param_3` for nulo, caso contrário chama uma rotina de transformação/cópia (`FUN_100f82db`) passando matrizes, contagens de vértices, strides e um valor float derivado de `iVar1 + 0x10` (possivelmente *scale*, *distance* ou *time*).

---

## 2. Parâmetros

| Reg/Stack | Nome Original | Tipo | Nome Sugerido | Significado (inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `ECX`/`p1` | `param_1` | `int` | `pRenderContext` / `pMeshContext` | Ponteiro para estrutura de contexto de renderização ou mesh (contém offsets para arrays de vértices/índices em `+0x1c`). |
| `EDX`/`p2` | `param_2` | `undefined4 *` | `pVertexData` / `pMeshBuffers` | Array de ponteiros/inteiros descrevendo buffers de geometria (vértices, índices, strides, contagens, matrizes). |
| `EBX`/`p3` | `param_3` | `int` | `pSrcVertexBuffer` | Ponteiro opcional para buffer de vértices de origem (se 0, apenas zera o destino). |
| `ESP+4`/`p4` | `param_4` | `void *` | `pDestBuffer` | Buffer de destino para vértices transformados/processados. |

**Convenção de Chamada:** `__fastcall` (3 primeiros args em registradores `ECX, EDX, EBX`, resto na stack) — típico de Blitz3D compilado.

---

## 3. Passo a Passo (Lógica Interna)

1.  **Recupera Contexto Adicional** (`iVar1 = param_2[5]`):
    *   Lê o 6º elemento (índice 5) do array `param_2`. Provavelmente um ponteiro para estrutura de *Material*, *Shader Constants* ou *Bone Matrices* (inferência). Usado no final para ler um `float` no offset `+0x10`.

2.  **Chama Setup/Validação** (`FUN_100f8060(param_1, iVar1, param_2)`):
    *   Prepara estado de renderização, valida buffers ou atualiza constantes de shader/matrizes de ossos antes do processamento dos vértices.

3.  **Branch: Buffer de Origem Nulo (`param_3 == 0`)**:
    *   **Ação:** Zera o buffer de destino (`param_4`).
    *   **Cálculo do Tamanho:** `param_2[ *(int*)(param_1 + 0x1c) + 3 ] << 2`.
        *   `param_1 + 0x1c`: Índice do *stream* de vértices ativo / LOD atual (inferência).
        *   `param_2[index + 3]`: Contagem de vértices (*vertex count*) ou tamanho em *dwords*.
        *   `<< 2`: Multiplica por 4 (bytes por *dword* / componente float).
    *   **Retorno:** `false` (0).

4.  **Branch: Buffer de Origem Válido (`param_3 != 0`)**:
    *   **Chama Processamento Pesado** (`FUN_100f82db`):
        *   `param_4`: Destino.
        *   `*(undefined4*)(param_2[2] + *(int*)(param_1 + 0x1c) * 4)`: **Matriz de Transformação** (World/View/Proj ou Bone Matrix). `param_2[2]` é array de matrizes; indexado pelo stream ativo.
        *   `param_2[ *(int*)(param_1 + 0x1c) + 3 ]`: **Contagem de Vértices** (mesmo valor do `memset`).
        *   `*param_2`: **Stride do Destino** (bytes por vértice no buffer `param_4`).
        *   `param_3`: **Ponteiro Origem** (buffer de vértices de entrada).
        *   `param_2[1]`: **Stride da Origem** (bytes por vértice no buffer `param_3`).
        *   `*(undefined4*)(param_3 + param_2[1] * 4)`: **Dado Extra no Final do Buffer Origem**. Lê um `dword` no offset `vertexCount * srcStride` (inferência: *bounding sphere radius*, *vertex weights*, ou *morph target delta*).
        *   `(float)*(int*)(iVar1 + 0x10)`: **Parâmetro Float Escalar**. Valor inteiro lido de `iVar1 + 0x10` convertido para float (inferência: *alpha*, *time*, *fog density*, *scale factor*).
    *   **Retorno:** `true` (1).

---

## 4. Globais, Estruturas e Offsets (Mapeamento de Memória)

### Estrutura Principal: `param_1` (Contexto Mesh/Render) — Tamanho mínimo `0x20`
| Offset | Tipo | Descrição (inferência) |
| :--- | :--- | :--- |
| `+0x1C` | `int` | **`activeStreamIndex`** / `currentLOD` — Índice usado para selecionar sub-mesh, stream de vértices ou LOD ativo. |

### Estrutura: `param_2` (Array de Descritores / `MeshBuffers`) — Array de `int`/`ptr` [mínimo 6+ elementos]
| Índice | Offset Relativo | Tipo | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `[0]` | `+0x00` | `int` | **`destStride`** — Stride (bytes) do vértice no buffer de saída (`param_4`). |
| `[1]` | `+0x04` | `int` | **`srcStride`** — Stride (bytes) do vértice no buffer de entrada (`param_3`). |
| `[2]` | `+0x08` | `int*` | **`pMatrixArray`** — Ponteiro para array de matrizes (4x4 floats = 64 bytes cada). Indexado por `activeStreamIndex`. |
| `[3]` | `+0x0C` | `int` | **`baseVertexCount`**? / `flags`? — Usado como base para cálculo de contagem. |
| `[4]` | `+0x10` | `int` | **`vertexCount_1`**? — Contagem para stream 0? |
| `[5]` | `+0x14` | `int` | **`pExtraContext`** (`iVar1`) — Ponteiro para struct auxiliar (Material/Bones/ShaderConsts). |
| `[index + 3]` | Dinâmico | `int` | **`vertexCount`** — Contagem de vértices para o stream `index` (lido em `param_1+0x1C`). |

### Estrutura: `iVar1` (`param_2[5]`) — Contexto Auxiliar
| Offset | Tipo | Descrição (inferência) |
| :--- | :--- | :--- |
| `+0x10` | `int` | **`scalarParamInt`** — Inteiro convertido para `float` passado para `FUN_100f82db`. Possível: *frame counter*, *fixed-point alpha*, *bone count*. |

### Acesso ao Buffer de Origem (`param_3`)
*   **Offset `param_2[1] * 4` a partir de `param_3`**: Lê um `dword` localizado **após o último vértice** do buffer de entrada (tamanho total = `vertexCount * srcStride`).
    *   *Hipótese:* Dados de *skinning* (índices/pesos ósseos), *morph targets*, *bounding volume* ou *padding* alinhado.

---

## 5. Chamadas Importantes (Callees)

| Endereço | Nome Atribuído | Assinatura Inferida | Propósito |
| :--- | :--- | :--- | :--- |
| `FUN_100f8060` | `Render_PrepareVertexProcessing` | `void (int pCtx, int pExtraCtx, int* pBuffers)` | Setup de estado: define matrizes ativas, vincula shaders, valida contadores. |
| `FUN_100f82db` | `Vertex_TransformAndCopyBuffer` | `void (void* pDest, void* pMatrix, int vCount, int destStride, void* pSrc, int srcStride, void* pExtraSrcData, float scalarParam)` | **Kernel principal:** Transforma vértices (skinning, world/view/proj), aplica stride conversion, copia para `pDest`. Provavelmente loop em Assembly/SSE. |
| `_memset` | `memset` | `void* (void* dst, int val, size_t size)` | Limpeza rápida do buffer de saída quando não há fonte. |

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Tipos inferidos para clareza
typedef struct {
    int activeStreamIndex;  // +0x1C
    // ... outros campos ...
} RenderContext;

typedef struct {
    int destStride;         // [0]
    int srcStride;          // [1]
    Matrix4x4* matrixArray; // [2] - Array de matrizes por stream/LOD
    int baseData[3];        // [3], [4], [5]...
    // Índices dinâmicos [index + 3] guardam vertexCount por stream
} MeshBufferDesc;

typedef struct {
    // ... campos de material/ossos/shader ...
    int scalarParamInt;     // +0x10
} ExtraContext;

/**
 * Processa vértices de um mesh: transforma (skinning/mvp) e copia para buffer de destino,
 * ou apenas zera o destino se não houver buffer de origem.
 *
 * @param pCtx        Contexto de renderização (contém índice de stream ativo em +0x1C)
 * @param pBuffers    Descritores de buffers (strides, matrizes, contagens, contexto extra)
 * @param pSrcVertices Ponteiro para buffer de vértices de entrada (pode ser NULL)
 * @param pDestVertices Ponteiro para buffer de vértices de saída (já alocado)
 * @return true se processou vértices (pSrcVertices != NULL), false se apenas zerou.
 */
bool RenderMesh_ProcessVertices(
    RenderContext*      pCtx,           // param_1 (ECX)
    MeshBufferDesc*     pBuffers,       // param_2 (EDX) - array de ints/ptrs
    const void*         pSrcVertices,   // param_3 (EBX)
    void*               pDestVertices   // param_4 (stack)
) {
    // 1. Recupera contexto extra (material/ossos/constantes)
    ExtraContext* pExtraCtx = (ExtraContext*)pBuffers[5]; // param_2[5]

    // 2. Setup prévio (vincula shaders, atualiza matrizes constantes, etc.)
    Render_PrepareVertexProcessing(pCtx, pExtraCtx, pBuffers);

    // Índice do stream/LOD ativo vem do contexto de renderização
    int streamIndex = pCtx->activeStreamIndex; // *(int*)(param_1 + 0x1C)

    // Contagem de vértices para este stream está em pBuffers[streamIndex + 3]
    int vertexCount = pBuffers[streamIndex + 3];

    if (pSrcVertices == NULL) {
        // --- PATH: Apenas limpa buffer de destino (inicialização / LOD invisível) ---
        // Tamanho em bytes = vertexCount * 4 (assumindo 1 float/dword por vértice? 
        // OU vertexCount * destStride? O código faz: count << 2).
        // NOTA: O código original usa 'vertexCount << 2' (bytes = count * 4).
        // Isso implica que o destino é um array de float (posição x?) ou 
        // que vertexCount já representa tamanho em dwords.
        size_t destSizeBytes = (size_t)vertexCount << 2; 
        memset(pDestVertices, 0, destSizeBytes);
        return false;
    }
    else {
        // --- PATH: Transformação e Cópia de Vértices ---

        // Matriz de transformação para este stream: pBuffers[2] é array de Matrix4x4
        Matrix4x4* pMatrix = &pBuffers->matrixArray[streamIndex]; 
        // *(undefined4*)(param_2[2] + streamIndex * 4) -> pega o ponteiro da matriz no array
        // Como Matrix4x4 é 64 bytes, o índice *4 no array de ponteiros (4 bytes cada) está correto.

        // Stride de destino (bytes por vértice)
        int destStride = pBuffers->destStride; // *param_2 (pBuffers[0])

        // Stride de origem (bytes por vértice)
        int srcStride = pBuffers->srcStride;   // param_2[1]

        // Dado extra localizado no final do buffer de origem:
        // Offset = vertexCount * srcStride
        // Provavelmente: pesos/índices de bones, dados de morph, ou bounding sphere.
        void* pSrcExtraData = (void*)((char*)pSrcVertices + vertexCount * srcStride);
        // *(undefined4*)(param_3 + param_2[1] * 4) -> lê o DWORD nesse endereço
        // A função chamada recebe o PONTEIRO (undefined4*), não o valor.
        // Correção: FUN_100f82db recebe *(undefined4*)(...), ou seja, o VALOR do dword.
        // Mas a assinatura inferida acima usa void*. Ajustando para valor DWORD:
        DWORD srcExtraValue = *(DWORD*)((char*)pSrcVertices + vertexCount * srcStride);

        // Parâmetro escalar float vindo do contexto extra (+0x10)
        float scalarParam = (float)pExtraCtx->scalarParamInt; // (float)*(int*)(iVar1 + 0x10)

        // Chamada principal de transformação (Skinning / MVP / Deformação)
        Vertex_TransformAndCopyBuffer(
            pDestVertices,           // Destino
            pMatrix,                 // Matriz World/View/Proj ou Bone Matrix
            vertexCount,             // Quantidade de vértices
            destStride,              // Stride destino
            pSrcVertices,            // Origem
            srcStride,               // Stride origem
            srcExtraValue,           // Dado extra (DWORD lido no final do buffer src)
            scalarParam              // Float param (tempo, alpha, etc.)
        );

        return true;
    }
}
```

---

## 7. Observações Finais & Pontos de Atenção

1.  **Tamanho do `memset`**: O cálculo `vertexCount << 2` (bytes = `vertexCount * 4`) sugere que `vertexCount` pode não ser a contagem de vértices completa, mas a contagem de *componentes float* (ex: apenas coordenada X, ou vértices comprimidos), **OU** o buffer de destino `param_4` é um buffer temporário de `float*` (ex: *Z-buffer*, *Shadow map depth*, *Vertex X positions only*). Se fosse vértices completos (XYZ + UV + Normal), o tamanho seria `vertexCount * destStride`. **(Inferência forte: buffer de saída específico, não vértice completo).**
2.  **`FUN_100f82db`**: É o *vertex shader* em software (Blitz3D faz *software T&L* ou *mixed mode*). Espera-se que faça: `Dest = Src * Matrix` + *Skinning* (se `srcExtraValue` forem índices de bone) + *Morph* + *Clipping/Fog* usando `scalarParam`.
3.  **`param_2[5]` (ExtraContext)**: Em jogos BBB3D, frequentemente aponta para `TEntity` ou `TMesh` interno do motor, onde `+0x10` pode ser `scale`, `alpha`, ou `frame`.
4.  **Convenção `__fastcall`**: Confirmada pelo uso de `ECX`, `EDX`, `EBX` para os 3 primeiros argumentos.