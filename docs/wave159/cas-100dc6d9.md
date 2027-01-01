# Relatório de Análise: `FUN_100dc6d9`

## 1. Informações Gerais
*   **Endereço:** `0x100dc6d9`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D).
*   **Nome Provável:** `GetMeshVertexBufferPtr` / `GetVertexDataOffset` / `CalculateVertexStrideOffset` (inferência)
*   **Retorno:** `int` (Endereço de memória / Offset do buffer de vértices).

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pMesh` / `this` | `int*` / `struct Mesh*` | Ponteiro para a estrutura do objeto Mesh/Entidade. |
| `param_2` | `index` / `frameIndex` / `subMeshIndex` | `int` | Índice de acesso (frame de animação, sub-mesh, ou índice de vértice). |

## 3. Estrutura de Dados Inferida (Offsets em `param_1`)
Baseado nos acessos `*(int *)(param_1 + offset)`:

| Offset | Tamanho | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x04` | 4 bytes | `flags` / `vertexBufferPtr` / `isValid` | Verificação de validade/inicialização (`!= 0`). |
| `+0x34` | 4 bytes | `maxIndex` / `frameCount` / `subMeshCount` | Limite superior para `param_2` (`<= param_2` retorna 0). |
| `+0x4c` | 4 bytes | `baseVertexBuffer` / `vertexDataPtr` | Endereço base do buffer de vértices (retorno padrão). |
| `+0x58` | 4 bytes | `animState` / `currentFrame` / `lodLevel` | Verificado se `> 2` no branch `param_2 < 0`. |
| `+0x60` | 4 bytes | `activeFrameIndex` / `selectedSubMesh` | Usado para calcular offset se `param_2 < 0` e `+0x58 > 2`. |
| **Stride** | **Constante** | `0x10` (16 bytes) | Multiplicador fixo para cálculo de offset por índice. |

> **Nota:** A estrutura aparenta gerenciar buffers de vértices com suporte a múltiplos frames (animação vertex morphing) ou sub-meshes (LOD/Partes).

## 4. Lógica Passo a Passo
1.  **Validação Inicial:** Verifica se `param_1 + 0x4` é não-nulo. Se nulo, pula para retorno padrão (offset base).
2.  **Branch `param_2 >= 0` (Índice Positivo/Explícito):**
    2.1. Verifica limite superior: `if (param_2 >= *(param_1 + 0x34)) return 0;` (Índice fora dos limites -> Retorna NULL/0).
    2.2. Calcula offset linear: `base + index * 16`. Retorna ponteiro para o bloco de vértices específico.
3.  **Branch `param_2 < 0` (Índice Negativo/Especial):**
    3.1. Verifica estado em `+0x58`: `if (*(param_1 + 0x58) <= 2) goto Default;`.
    3.2. Se estado `> 2`: Calcula offset usando `*(param_1 + 0x60)` (índice ativo/selecionado): `base + activeIndex * 16`.
4.  **Retorno Padrão (Default):** Retorna `*(param_1 + 0x4c)` (Ponteiro base do buffer de vértices).

## 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`)** identificada no snippet. Função puramente aritmética/lógica de acesso a memória (getter).

## 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: Estrutura do Mesh/VertexBuffer
typedef struct Mesh_s {
    // ... outros campos ...
    int field_0x04;       // +0x04: Flag de validade / Ponteiro para dados principais
    int field_0x34;       // +0x34: Contagem máxima de frames/sub-meshes (limite)
    int baseVertexPtr;    // +0x4c: Ponteiro base do buffer de vértices (Vertex Buffer)
    int field_0x58;       // +0x58: Estado de animação / LOD / Flag especial
    int activeIndex;      // +0x60: Índice ativo (frame atual, submesh selecionado)
    // ... outros campos ...
} Mesh_t;

// VERTEX_STRIDE = 0x10 (16 bytes) - Tamanho de um vértice (ex: x,y,z,nx,ny,nz ou x,y,z,uv)

int GetMeshVertexBufferPtr(Mesh_t* pMesh, int index)
{
    // 1. Verifica se mesh está inicializado/válido
    if (pMesh->field_0x04 == 0) {
        return pMesh->baseVertexPtr; // Retorna base se inválido
    }

    // 2. Acesso por índice explícito (positivo)
    if (index >= 0) {
        // 2.1. Boundary check
        if (index >= pMesh->field_0x34) {
            return 0; // NULL / Erro: Índice fora do range [0, count-1]
        }
        // 2.2. Retorna offset calculado: Base + Index * Stride
        return pMesh->baseVertexPtr + index * 0x10;
    }

    // 3. Acesso especial (índice negativo = "use current/active")
    //    Condição: field_0x58 > 2 (ex: Animação ativa, LOD alto, Morphing habilitado)
    if (pMesh->field_0x58 > 2) {
        // Usa o índice ativo armazenado na estrutura (frame atual, etc)
        return pMesh->baseVertexPtr + pMesh->activeIndex * 0x10;
    }

    // 4. Fallback: Retorna ponteiro base do buffer
    return pMesh->baseVertexPtr;
}
```

## 7. Observações Finais
*   **Stride Fixo (0x10):** Indica formato de vértice compacto (provavelmente 3 floats pos + 1 float padding/uv ou 4 shorts). Comum em engines da época (Blitz3D) para buffers de software ou formatos específicos de hardware (PS2/GC/DC era).
*   **Semântica do `index < 0`:** Padrão comum para "GetCurrentFrameBuffer" ou "GetActiveLODBuffer" sem passar o índice explicitamente.
*   **Retorno `0` no bounds check:** Indica falha/erro, o chamador deve verificar nulo antes de dereferenciar.