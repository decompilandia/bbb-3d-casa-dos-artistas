## Relatório de Análise: `FUN_100abb5b`

### 1. Informações Gerais
*   **Endereço:** `0x100ABB5B`
*   **Nome Provável:** `CalcularTamanhoEstruturaObjeto` / `GetObjectStructSize` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, registrador `ECX` ou pilha para `param_1`)
*   **Retorno:** `int` (Tamanho total em bytes)

---

### 2. Parâmetros
| Nome (Original) | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` / `void*` / `TObject*` | Ponteiro/Handle para um objeto/entidade do jogo. Se nulo (0), retorna 0. |

---

### 3. Chamadas Importantes (Sub-rotinas)
| Endereço | Nome Original | Nome Provável (inferência) | Uso no Contexto |
| :--- | :--- | :--- | :--- |
| `0x100ABA82` | `FUN_100aba82` | `GetContagemVertices` / `GetVertexCount` | Retorna `iVar1` (contagem primária). |
| `0x100ABA29` | `FUN_100aba29` | `GetTamanhoVertice` / `GetStrideVertice` | Retorna `iVar2` (tamanho em bytes por vértice/elemento). |
| `0x100ABA9B` | `FUN_100aba9b` | `GetContagemIndices` / `GetIndexCount` | Retorna `iVar3` (contagem secundária, ex: índices). |

---

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso direto a globais ou offsets de estrutura identificado no corpo desta função específica. A lógica é delegada às funções chamadas.*

---

### 5. Passo a Passo (Análise Lógica)
1.  **Verificação de Nulo:** Verifica se `param_1` é zero (ponteiro inválido/objeto inexistente).
2.  **Retorno Antecipado:** Se nulo, retorna `0` imediatamente.
3.  **Coleta de Métricas:**
    *   Chama `FUN_100aba82(param_1)` → Obtém **Contagem A** (`iVar1`).
    *   Chama `FUN_100aba29(param_1)` → Obtém **Tamanho Unitário B** (`iVar2`).
    *   Chama `FUN_100aba9b(param_1)` → Obtém **Contagem C** (`iVar3`).
4.  **Cálculo do Tamanho Total:**
    *   Fórmula: `(Contagem_A * Tamanho_B) + 0x28 + (Contagem_C * 4)`
    *   `Contagem_A * Tamanho_B`: Tamanho do buffer de dados principais (ex: Vertex Buffer).
    *   `0x28` (40 bytes): **Cabeçalho fixo / Overhead da estrutura** (inferência: cabeçalho do mesh, bounding box, ponteiros vtable, contadores).
    *   `Contagem_C * 4`: Tamanho do buffer de índices (assumindo índices de 32-bit / 4 bytes cada).
5.  **Retorno:** Retorna o tamanho total calculado em bytes.

---

### 6. Pseudocódigo Limpo (C Style)

```c
/**
 * Calcula o tamanho total de memória necessário para a estrutura de renderização de um objeto.
 * Provavelmente usado para alocação de Vertex/Index Buffers + Cabeçalho.
 * 
 * @param pObjeto Ponteiro para a estrutura do objeto/entidade (TEntity, TMesh, etc).
 * @return Tamanho total em bytes, ou 0 se ponteiro nulo.
 */
int CalcularTamanhoEstruturaObjeto(void* pObjeto)
{
    // Validação de ponteiro nulo
    if (pObjeto == NULL) {
        return 0;
    }

    // 1. Obtém contagem de vértices (ou elementos principais)
    int numVertices = GetContagemVertices(pObjeto);        // FUN_100aba82

    // 2. Obtém stride/tamanho de cada vértice (ex: 32 bytes para P3N3T2)
    int strideVertice = GetTamanhoVertice(pObjeto);        // FUN_100aba29

    // 3. Obtém contagem de índices
    int numIndices = GetContagemIndices(pObjeto);          // FUN_100aba9b

    // 4. Calcula tamanho total:
    //    (Vertices * Stride) + Cabeçalho_Fixo(40 bytes) + (Indices * 4 bytes)
    int tamanhoBufferVertices = numVertices * strideVertice;
    int tamanhoCabecalho = 0x28; // 40 bytes (inferência: struct header/metadata)
    int tamanhoBufferIndices = numIndices * sizeof(int);   // Assumindo índices 32-bit

    return tamanhoBufferVertices + tamanhoCabecalho + tamanhoBufferIndices;
}
```

---

### 7. Observações Finais
*   A constante `0x28` (40 bytes) sugere fortemente um cabeçalho de estrutura fixo precedendo os dados variáveis (vértices/índices).
*   A multiplicação `iVar3 * 4` indica fortemente um buffer de índices de 32 bits (`uint32_t`/`int`), comum em versões mais antigas do Blitz3D ou formatos personalizados (BBB3D), ao invés de 16 bits (`unsigned short`).
*   As funções auxiliares (`FUN_100aba82`, `FUN_100aba29`, `FUN_100aba9b`) encapsulam a lógica de acesso aos campos da estrutura do objeto, sugerindo que `param_1` é um ponteiro para uma `struct` complexa (ex: `TMesh` ou `TSurface`).