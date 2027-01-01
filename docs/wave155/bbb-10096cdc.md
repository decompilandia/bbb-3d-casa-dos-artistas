# Relatório de Análise: `FUN_10096cdc`

## 1. Informações Gerais
*   **Endereço:** `0x10096CDC`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86 32-bit).
*   **Nome Provável:** `GetMeshVertexBufferPointer` / `GetVertexDataOffset` / `CalculateVertexStrideOffset` (inferência).
*   **Propósito Geral:** Calcula e retorna o endereço de memória (offset) para um buffer de vértices específico dentro de uma estrutura de malha (mesh) ou superfície, com base em um índice (`param_2`) e flags de estado.

---

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pMesh` / `pSurface` | `int*` (ptr para struct) | Ponteiro para a estrutura principal do objeto (Mesh/Surface/VertexBuffer). |
| `param_2` | `index` / `vertexIndex` / `subMeshIndex` | `int` | Índice solicitado (pode ser índice de vértice, sub-malha ou frame). |

**Retorno:** `int` (Endereço de memória absoluto/offset do buffer de vértices alvo).

---

## 3. Estrutura de Dados Inferida (Offsets)
Baseado nos acessos a `param_1` (base `this`):

| Offset | Tipo | Nome Sugerido | Contexto de Uso |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int*` / `bool` | `pVertexBuffer` / `hasVertexData` | Verificação de existência de dados de vértice (null check). |
| `+0x34` | `int` | `vertexCount` / `maxIndex` / `subMeshCount` | Limite superior para validação do `param_2` (ramo `param_2 >= 0`). |
| `+0x48` | `int` | `baseVertexBufferAddr` / `pVertices` | Endereço base do buffer de vértices (retorno padrão/fallback). |
| `+0x58` | `int` | `frameCount` / `animFrameCount` / `lodCount` | Verificado se `> 2` no ramo `param_2 < 0`. |
| `+0x60` | `int` | `currentFrame` / `activeLodIndex` / `selectedSubMesh` | Multiplicado pelo stride (`0x20`) e somado à base no ramo `param_2 < 0`. |

> **Nota:** `0x20` (32 bytes) corresponde ao **stride do vértice** (tamanho de uma estrutura de vértice), típico para vértices com Posição (12), Normal (12), UV (8) = 32 bytes em Blitz3D.

---

## 4. Análise Passo a Passo

1.  **Validação Inicial (Offset `+0x04`):**
    *   Verifica se `*(int*)(pMesh + 0x4) != 0`.
    *   Se **falso (zero)**: Pula toda a lógica complexa e retorna o endereço base `*(int*)(pMesh + 0x48)`.
    *   *Significado:* Se não há buffer de vértices válido ou flag de dados ativa, retorna o ponteiro base (provavelmente nulo ou buffer default).

2.  **Ramo A: Índice Positivo ou Zero (`param_2 >= 0`):**
    *   Verifica limite superior: `if (param_2 >= *(int*)(pMesh + 0x34)) return 0;`
    *   *Proteção:* Retorna `0` (NULL) se índice fora dos limites (`vertexCount` ou `subMeshCount`).
    *   Calcula offset: `return *(int*)(pMesh + 0x48) + param_2 * 0x20;`
    *   *Lógica:* Acesso direto ao array de vértices (ou sub-meshes) usando stride fixo de 32 bytes.

3.  **Ramo B: Índice Negativo (`param_2 < 0`):**
    *   Verifica condição especial: `if (*(int*)(pMesh + 0x58) > 2)`
    *   Se verdadeiro: Retorna `*(int*)(pMesh + 0x48) + *(int*)(pMesh + 0x60) * 0x20`.
    *   *Interpretação:* Modo "animado" ou "LOD". Usa um índice interno (`currentFrame`/`activeIndex` no offset `0x60`) em vez do parâmetro passado. A checagem `> 2` sugere que precisa de pelo menos 3 frames/estados para ativar esta lógica (ex: interpolação entre frames anterior/atual/proximo).
    *   Se falso (`<= 2`): Cai no retorno padrão (final da função).

4.  **Retorno Padrão (Fallthrough):**
    *   `return *(int*)(pMesh + 0x48);`
    *   Retorna o ponteiro base do buffer de vértices (índice 0 ou estado estático).

---

## 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`) identificada no snippet.**
*   Acesso direto à memória (offsets de estrutura).
*   Aritmética de ponteiros simples.

---

## 6. Pseudocódigo Limpo (C-style)

```c
// Estrutura inferida para contexto (inferência)
typedef struct Mesh_s {
    char        pad_0x00[0x04];
    void*       pVertexDataFlag;      // +0x04: Ponteiro/Flag de validação do buffer
    char        pad_0x08[0x2C];
    int         maxIndexCount;        // +0x34: Limite máximo (contagem de vértices/sub-meshes)
    char        pad_0x38[0x10];
    void*       pBaseVertexBuffer;    // +0x48: Endereço base do buffer de vértices (stride 32)
    char        pad_0x4C[0x0C];
    int         animStateCount;       // +0x58: Contagem de frames/estados de animação/LOD
    int         currentAnimIndex;     // +0x60: Índice ativo atual (frame/LOD/submesh)
    // ... resto da struct
} Mesh_t;

/**
 * Retorna o ponteiro para o buffer de vértices correspondente ao índice ou estado atual.
 * 
 * @param pMesh      Ponteiro para a estrutura da Mesh/Surface.
 * @param index      Índice do vértice/sub-mesh solicitado. 
 *                   Se >= 0: Acesso direto ao array (bounds checked).
 *                   Se < 0:  Solicita buffer do estado de animação/LOD ativo (se houver > 2 estados).
 * @return           Endereço do buffer de vértices (base + index * 32) ou NULL se inválido.
 */
void* GetMeshVertexBufferPointer(Mesh_t* pMesh, int index)
{
    // 1. Verifica se a mesh possui dados de vértice válidos
    if (pMesh->pVertexDataFlag == NULL) {
        return pMesh->pBaseVertexBuffer; // Retorna base (provavelmente NULL ou default)
    }

    // 2. Ramo: Índice explícito fornecido (>= 0)
    if (index >= 0) {
        // Verificação de limites (Bounds Check)
        if (index >= pMesh->maxIndexCount) {
            return NULL; // Índice fora do range
        }
        // Cálculo de offset linear: Base + Index * Stride(32)
        return (char*)pMesh->pBaseVertexBuffer + (index * 0x20);
    }

    // 3. Ramo: Índice especial/negativo (< 0) -> Usa estado interno de animação
    // Verifica se há animação complexa (ex: 3+ frames para interpolação)
    if (pMesh->animStateCount > 2) {
        // Retorna buffer do frame/estado atual: Base + CurrentIndex * Stride(32)
        return (char*)pMesh->pBaseVertexBuffer + (pMesh->currentAnimIndex * 0x20);
    }

    // 4. Fallback: Mesh estática ou animação simples (<= 2 estados)
    return pMesh->pBaseVertexBuffer;
}
```

---

## 7. Observações Finais (Inferências)
*   **Stride Fixo (0x20):** Fortemente indicativo de formato de vértice Blitz3D padrão (`TVertex`: x,y,z, nx,ny,nz, u,v).
*   **Semântica do `param_2 < 0`:** Padrão comum em engines para "usar estado atual" (ex: `GetVertexBuffer(-1)` pega o frame da animação atual). A checagem `animStateCount > 2` sugere suporte a **interpolação de vértices (Vertex Morphing/MD2 style)** onde se acessa `frame[n]`, `frame[n+1]` e talvez `frame[n-1]`.
*   **Retorno `0` (NULL):** Apenas no caso de índice positivo fora dos limites. Índice negativo nunca retorna NULL, faz fallback para base ou frame atual.
*   **Offset `+0x04`:** Funciona como um "gatekeeper". Se nulo, a mesh não tem geometria processada/uploadada.