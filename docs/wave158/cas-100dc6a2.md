# Relatório de Análise: `FUN_100dc6a2`

## 1. Informações Gerais
*   **Endereço:** `0x100dc6a2`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86 32-bit).
*   **Nome Provável:** `GetMeshVertexBufferPointer` / `GetVertexDataOffset` / `CalculateVertexStrideOffset` (inferência)
*   **Retorno:** `int` (Endereço de memória / Offset do buffer de vértices).

## 2. Parâmetros
| Registro/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pMesh` / `this` | `int*` / `struct Mesh*` | Ponteiro para a estrutura do objeto Mesh/Entidade gráfica. |
| `param_2` | `index` / `subMeshIndex` | `int` | Índice do sub-mesh, frame de animação ou camada de vértice solicitada. |

## 3. Estrutura de Dados Inferida (Offsets baseados em `param_1`)
> **Nota:** A estrutura exata é desconhecida; os campos abaixo são baseados exclusivamente nos offsets acessados na função.

| Offset | Tipo Provável | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int` / `bool` | `flags` / `isValid` / `vertexBufferExists` | Verificação inicial de validade/existência de buffer. |
| `+0x34` | `int` | `subMeshCount` / `maxIndex` / `frameCount` | Limite superior para validação do `param_2` (índice). |
| `+0x48` | `int` (ptr) | `pVertexBufferBase` / `vertexDataPtr` | Ponteiro base para os dados de vértice (retorno padrão). |
| `+0x58` | `int` | `activeSubMeshIndex` / `currentFrame` / `lodLevel` | Índice ativo atual (usado quando `param_2 == -1`). |
| `+0x60` | `int` | `vertexStride` / `vertexSize` / `verticesPerSubMesh` | Multiplicador para calcular offset (tamanho do stride em unidades de 0x20). |

**Constante Mágica:** `0x20` (32 bytes) — Tamanho provável do **Vertex Stride** (tamanho de cada vértice em bytes) ou tamanho do bloco por sub-mesh.

## 4. Lógica Passo a Passo
1.  **Validação Inicial:** Verifica se `pMesh->flags` (offset `+0x4`) é não-zero. Se zero, pula para retorno padrão (base pointer).
2.  **Caminho Índice Explícito (`param_2 >= 0`):**
    *   Verifica se `param_2` está dentro dos limites (`param_2 < pMesh->maxIndex` @ `+0x34`).
    *   Se fora dos limites (`>=`), retorna `0` (NULL/Erro).
    *   Se válido, calcula offset: `pMesh->vertexBufferBase + (param_2 * 32)`.
3.  **Caminho Índice Padrão/Atual (`param_2 < 0`, geralmente `-1`):**
    *   Verifica se `pMesh->activeIndex` (offset `+0x58`) é maior que `2`.
    *   Se verdadeiro: Calcula offset usando o índice ativo: `pMesh->vertexBufferBase + (pMesh->activeIndex * pMesh->vertexStride * 32)`.
    *   *Observação:* A multiplicação `* 0x20` aparece duas vezes (uma em `activeIndex * stride` e outra no resultado final), sugerindo que `vertexStride` pode ser uma contagem de "blocos de 32 bytes" ou há uma redundância/estrutura aninhada.
4.  **Retorno Padrão (Fallback):** Retorna `pMesh->vertexBufferBase` (offset `+0x48`) se a validação inicial falhar ou a condição `activeIndex > 2` falhar.

## 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`) detectada.** Função puramente aritmética e de acesso a memória (leaf function).

## 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: Vertex Stride constante de 32 bytes (0x20)
#define VERTEX_STRIDE_BYTES 0x20 

// Estrutura inferida baseada nos offsets
typedef struct Mesh_s {
    // +0x00: Desconhecido
    int flags_or_valid;          // +0x04
    // +0x08 .. +0x30: Desconhecido
    int max_submesh_index;       // +0x34 (Limite superior para param_2)
    // +0x38 .. +0x44: Desconhecido
    void* p_vertex_buffer_base;  // +0x48 (Ponteiro base do buffer de vértices)
    // +0x4C .. +0x54: Desconhecido
    int active_submesh_index;    // +0x58 (Índice ativo atual, ex: frame de animação)
    int vertex_stride_blocks;    // +0x5C/+0x60 (Stride em 'blocos de 32 bytes' ou contagem de vértices por submesh)
    // ...
} Mesh_t;

/**
 * Obtém o ponteiro para o buffer de vértices de um sub-mesh/frame específico.
 * 
 * @param pMesh Ponteiro para a estrutura do Mesh.
 * @param index Índice do sub-mesh/frame. Se < 0, usa o índice ativo interno (se > 2).
 * @return Ponteiro para o início dos dados de vértice do índice solicitado, 
 *         base do buffer se inválido/fallback, ou NULL (0) se índice explícito fora dos limites.
 */
void* GetMeshVertexBufferPointer(Mesh_t* pMesh, int index)
{
    // 1. Verifica se o mesh possui buffer válido/inicializado
    if (pMesh->flags_or_valid == 0) {
        return pMesh->p_vertex_buffer_base; // Fallback para base
    }

    // 2. Índice explícito fornecido (>= 0)
    if (index >= 0) {
        // Validação de limites (inferência: max_submesh_index é o count)
        if (index >= pMesh->max_submesh_index) {
            return NULL; // Índice inválido
        }
        // Cálculo linear: Base + (index * 32 bytes)
        return (char*)pMesh->p_vertex_buffer_base + (index * VERTEX_STRIDE_BYTES);
    }

    // 3. Índice implícito/atual (index < 0, ex: -1)
    // Usa o índice ativo interno apenas se ele for > 2 (inferência: estados 0,1,2 são especiais/inválidos?)
    if (pMesh->active_submesh_index > 2) {
        // Cálculo: Base + (active_index * stride_blocks * 32 bytes)
        // Nota: vertex_stride_blocks (@+0x60) multiplicado por 0x20 novamente.
        // Isso sugere que stride_blocks é o número de vértices por submesh, 
        // ou que a estrutura tem hierarquia (ex: LODs).
        size_t offset = (size_t)pMesh->active_submesh_index * pMesh->vertex_stride_blocks * VERTEX_STRIDE_BYTES;
        return (char*)pMesh->p_vertex_buffer_base + offset;
    }

    // 4. Fallback padrão: Retorna ponteiro base do buffer
    return pMesh->p_vertex_buffer_base;
}
```

## 7. Observações Finais
*   A lógica em `+0x58 > 2` e o cálculo `* 0x60 * 0x20` sugere uma estrutura de dados onde o buffer base contém múltiplos "chunks" grandes (talvez um por LOD ou por frame de animação complexa), cada um com `vertex_stride_blocks` vértices de 32 bytes.
*   O retorno `0` (NULL) ocorre **apenas** quando `param_2 >= 0` e `param_2 >= max_submesh_index`. Nos demais casos de erro/fallback, retorna o ponteiro base (`+0x48`).
*   A constante `0x20` (32) é compatível com um formato de vértice Blitz3D típico: `float x,y,z` (12) + `float nx,ny,nz` (12) + `float u,v` (8) = 32 bytes.