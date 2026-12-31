# Relatório de Análise: `FUN_1007bfe0`

## 1. Nome Provável
**`EntityLinePick`** ou **`RaycastAgainstEntityMesh`** (inferência)
*   **Justificativa:** A função itera sobre uma estrutura de dados global (`DAT_10112b80`) que aparenta ser uma lista de vértices/triângulos de uma malha (mesh), realiza testes de interseção de raio-triângulo (cálculo de plano, distância, coordenadas baricêntricas) e retorna um booleano indicando acerto (`hit`), preenchendo um vetor de saída com a posição do impacto e a normal. O padrão de acesso `puVar11[-1]`, `puVar11[0]`, `puVar11[1]`, `puVar11[2]` sugere índices de vértices (3 índices + flags) por triângulo.

## 2. Assinatura e Parâmetros
```cpp
bool __thiscall EntityLinePick(
    float *outResult,      // param_1: Vetor saída [4] (distância, x, y, z) ou similar
    int entityPtr,         // param_2: Ponteiro para estrutura da entidade (acessa offsets 0xC, 0x10, 0x14)
    float maxDist,         // param_3: Distância máxima do raycast (parâmetro 'param_3')
    float *rayOrigin       // param_4: Origem do raio (vetor 3 floats). 
                           // Nota: O código acessa param_4[3] condicionalmente, sugerindo que 
                           // param_4 pode ser um array de 4 vetores (vértices transformados) 
                           // ou uma matriz 4x3, indexada por flags nos dados do triângulo.
);
```
*   **Convenção:** `__thiscall` (ECX = `this` não usado explicitamente no corpo, mas convenção do compilador).
*   **Retorno:** `byte` (0 = falha, 1 = sucesso/acerto).

## 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- |
| `DAT_10112b80` | `uint[]` / `TriIndex[]` | **Buffer de Índices da Malha (Mesh Index Buffer)**. Início da iteração. Cada triângulo consome 4 `uints` (Flags + 3 Índices). Loop termina em `0x10112bdf`. |
| `_DAT_10100498` | `float` | **Epsilon / Tolerância Global** (ex: `0.001` ou `1e-5`). Usado para testes de paralelismo (denominador próximo de zero) e validação de distância. |
| `param_2 + 0xC` | `float` | **Ray Direction X** (Vetor direção do raio). |
| `param_2 + 0x10` | `float` | **Ray Direction Y**. |
| `param_2 + 0x14` | `float` | **Ray Direction Z**. |
| `param_2 + 0x0` | `float` | **Ray Origin X** (Usado em `FUN_10018ec0(param_2)`). |
| `param_2 + 0x4` | `float` | **Ray Origin Y**. |
| `param_2 + 0x8` | `float` | **Ray Origin Z**. |

**Estrutura do Item do Loop (`puVar11`, stride 16 bytes / 4 uints):**
*   `puVar11[-1]` (Flags/Tipo): Bits 0, 1, 2 controlam seleção de vértice em `param_4` (base vs base+3).
*   `puVar11[0]` (Flags/Índice 1): Mesma lógica de flags para 2º vértice.
*   `puVar11[1]` (Flags/Índice 2): Mesma lógica de flags para 3º vértice.
*   `puVar11[2]` (Flags/Índice 3): Mesma lógica de flags (parece redundante para triângulo, talvez quad ou strip?).

**Estrutura `param_4` (Vertex Buffer Transformado):**
*   Array de `float[4]` (ou `Vector4`).
*   Índice 0: Vértice Base (Object Space?).
*   Índice 3: Vértice Transformado (World Space?).
*   Flags nos índices (`& 1`, `& 2`, `& 4`) decidem qual usar (inferência: flags de "transformado" por eixo ou por vértice).

## 4. Chamadas Importantes (Funções Auxiliares)

| Endereço | Nome Provável (inferência) | Descrição |
| :--- | :--- | :--- |
| `FUN_1000d0e0` | `Vec3Set` / `TempVec3_Set` | Define um vetor temporário global/estático (X, Y, Z). Usado para passar vértices para funções subsequentes. |
| `FUN_1000c180` | `PlaneFromPoints` / `CalcPlane` | Calcula equação do plano (Normal + D) a partir dos 3 pontos definidos anteriormente em `FUN_1000d0e0`. Resultado provável em variável global/estática. |
| `FUN_1000d6d0` | `Vec3Sub` / `Vec3Subtract` | Subtrai dois vetores (`dst = src1 - src2`). Args: `(dest, src1, src2)` ou `(dest, src)`. Código: `FUN_1000d6d0(local_6c, &local_13c)` -> `local_6c = local_6c - local_13c`? Ou `local_6c = v1 - v2`. |
| `FUN_10018ee0` | `Vec3Cross` / `CrossProduct` | Produto vetorial. `FUN_10018ee0(dest, src)` -> `dest = dest x src` (ou similar). Usado para calcular arestas/normal. |
| `FUN_1005c310` | `Vec3Normalize` / `GetNormalized` | Normaliza vetor passado por ponteiro e retorna ponteiro para resultado (estático/local). |
| `FUN_10018ec0` | `Vec3Dot` / `Vec3Length` | **Produto Escalar** (Dot Product). Retorna `float` (em ST0). Usado para `Dist = Dot(Normal, Point)` e `Denom = Dot(Normal, Dir)`. |
| `FUN_1007c570` | `BarycentricCoords` / `PointInTriangle` | Calcula coordenadas baricêntricas / teste de ponto no triângulo. Args: `(out, v1, v2)`? Complexo. |
| `FUN_10010960` | `Vec3Lerp` / `Interpolate` | Interpolação linear ou baricêntrica. `FUN_10010960(dest, src1, src2)`? |
| `FUN_10061eb0` | `Vec3Scale` / `RayAdvance` | Escala vetor ou avança raio. `FUN_10061eb0(dest, t)` -> `dest = RayDir * t`? |
| `FUN_1007b970` | `CheckEdge` / `RecursiveClip` | Função recursiva/auxiliar para clipping de arestas ou teste de colisão contínua (CCD). Chamada 4x nas arestas do quad/tri. |

## 5. Passo a Passo (Lógica Principal)

1.  **Inicialização:** Zera flag de acerto (`local_152 = 0`). Aponta `puVar11` para `DAT_10112b80` (Início do Index Buffer).
2.  **Loop Principal (Triângulos):** Itera enquanto `puVar11 < 0x10112bdf` (fim do buffer), avançando 4 `uints` por iteração (`puVar11 += 4`).
3.  **Carregamento Vértices (V0, V1, V2):**
    *   Para cada um dos 3 índices (`puVar11[-1]`, `[0]`, `[1]`), lê flags (bits 0, 1, 2).
    *   Seleciona vértice de `param_4` (offset 0 ou offset 3/12 bytes) baseado nas flags. **Inferência:** Seleciona entre vértice original (base) e vértice transformado (base+3) por componente (X, Y, Z) ou por vértice inteiro.
    *   Carrega V0 (`local_13c, 138, 134`), V1 (`local_130, 12c, 128`), V2 (via `FUN_1000d0e0` direto).
4.  **Cálculo do Plano do Triângulo:**
    *   Chama `FUN_1000d0e0` 3x (define vértices temporários).
    *   Chama `FUN_1000c180` (calcula Normal `N` e Distância `D` do plano em variáveis globais/estáticas).
5.  **Cálculo da Normal e Distância do Plano (Local):**
    *   Calcula vetores de aresta (`local_6c - local_13c`, etc via `FUN_1000d6d0`).
    *   Produto vetorial das arestas (`FUN_10018ee0`) -> Vetor normal não normalizado.
    *   Normaliza (`FUN_1005c310`) -> `local_150, 14c, 148` (Normal Unitária `N`).
    *   Produto escalar `Dot(N, V0)` -> `local_144` (Distância do plano `D` com sinal invertido? Código: `-fVar12`).
6.  **Teste de Culling / Paralelismo (Backface / Miss):**
    *   `Dot(N, RayDir) < _DAT_10100498` (Epsilon). **Inferência:** Testa se raio é paralelo ou aponta para trás da face (Backface Culling). Se verdadeiro, pula triângulo.
7.  **Cálculo da Distância de Interseção (`t`):**
    *   Ajusta `D` subtraindo `param_3` (maxDist? ou offset?). `local_144 -= param_3`.
    *   `t = -(Dot(N, RayOrigin) + D) / Dot(N, RayDir)`. (Fórmula padrão Ray-Plane).
    *   Se `t > *param_1` (melhor distância atual), pula triângulo.
8.  **Ponto de Interseção (`P = O + t*D`):**
    *   Calcula `P` implicitamente via `FUN_1000d0e0(local_150 + V0.x, ...)` (soma normal * t? Não, soma `local_150` (Normal) + `V0`? **Correção:** `local_150` aqui é a Normal. O código faz `FUN_1000d0e0(local_150 + local_13c, ...)`. Isso parece **errado** para `P` a menos que `local_150` seja `RayDir * t`. **Reanálise:** `local_150` era a Normal. `local_140` é `t`. O código **não multiplica** a direção por `t` antes de somar. **Inferência Crítica:** `FUN_1000d0e0` pode aceitar parâmetros escalados ou `local_150` foi sobrescrito. **Mais provável:** O decompilador confundiu variáveis. `local_150` (Normal) é usada logo após para teste de plano. O cálculo de `P` provavelmente ocorre dentro de `FUN_1007c570` ou `FUN_10010960`.
9.  **Teste Ponto no Triângulo (Coordenadas Baricêntricas / Edge Tests):**
    *   Repete cálculo de plano/arestas para arestas do triângulo (V0-V1, V1-V2, V2-V0) usando variáveis `local_118..`, `local_108..`, `local_fc`, `local_bc`, `local_ac` (distâncias assinadas das arestas).
    *   Chama `FUN_1007c570` e `FUN_10010960` para interpolar/validar.
    *   Verifica se todas as distâncias de aresta (`local_10c`, `local_fc`, `local_bc`, `local_ac`) somadas a `t` (`local_140`) são `> Epsilon` (ponto dentro).
10. **Sucesso (Hit):**
    *   Preenche `param_1`: `[0]=t`, `[1]=Normal.x`, `[2]=Normal.y`, `[3]=Normal.z` (Inferência: `param_1[1..3]` recebe `local_150..` que é a Normal).
    *   Seta `local_152 = 1`.
11. **Fallthrough / Edge Clipping (Se falhou teste interno mas `maxDist > Epsilon`):**
    *   Chama `FUN_1007b970` 4 vezes (para 4 arestas: V3-V0, V0-V1, V1-V2, V2-V3?).
    *   Combina resultados com OR bitwise em `local_152`.
12. **Retorno:** Retorna `local_152` (0 ou 1).

## 6. Pseudocódigo Limpo (C Style)

```c
// Inferências marcadas com (inferência)
// Nomes de variáveis locais baseados no uso observado

typedef struct { float x, y, z; } Vec3;
typedef struct { float x, y, z, w; } Vec4; // param_4 parece array de Vec4 ou float[4]

// Globals (inferência)
extern float g_Epsilon;           // _DAT_10100498
extern uint g_MeshIndexBuffer[];  // DAT_10112b80 (início), fim em 0x10112bdf

// Helpers (assinaturas inferidas do uso)
void TempVec3_Set(float x, float y, float z);          // FUN_1000d0e0
void Plane_CalcFromTempVerts(void);                    // FUN_1000c180 -> Seta g_PlaneNormal, g_PlaneD
void Vec3_Sub(Vec3* dst, Vec3* a, Vec3* b);            // FUN_1000d6d0 (dst = a - b)
void Vec3_Cross(Vec3* dst, Vec3* a);                   // FUN_10018ee0 (dst = dst x a)
Vec3* Vec3_Normalize(Vec3* v);                         // FUN_1005c310 (retorna ptr p/ static)
float Vec3_Dot(Vec3* a, Vec3* b);                      // FUN_10018ec0
void Barycentric_Test(Vec3* out, Vec3* v1, Vec3* v2);  // FUN_1007c570 (complexo)
void Vec3_Lerp(Vec3* dst, Vec3* a, Vec3* b);           // FUN_10010960
void Ray_Advance(Vec3* dst, float t);                  // FUN_10061eb0
bool Edge_Check(Vec3* vStart, Vec3* vEnd, Vec3* normal, Vec3* edgePlane, 
                int entityPtr, float maxDist, float* outResult); // FUN_1007b970

// Estrutura Entidade (inferência offsets)
typedef struct {
    Vec3 rayOrigin;     // +0x0
    Vec3 rayDir;        // +0xC
    // ... outros campos
} Entity;

bool __thiscall EntityLinePick(float* outResult, Entity* ent, float maxDist, Vec4* vertexPool)
{
    bool hit = false;
    uint* idxPtr = g_MeshIndexBuffer;
    const uint* idxEnd = (uint*)0x10112bdf; // Fim do buffer (inferência: tamanho fixo)

    // Buffer temporários para vértices do triângulo atual
    Vec3 v[3]; 
    Vec3 edgeNormals[3]; // Planos das arestas
    float edgeDist[3];   // Distâncias dos planos das arestas
    float triNormal[3];  // Normal do triângulo (inferência: local_150, 14c, 148)
    float t;             // Distância interseção (local_140)
    float planeD;        // Distância plano triângulo (local_144)

    while (idxPtr < idxEnd)
    {
        // --- 1. Ler Índices e Flags (Stride 4 uints: Flag0, Idx1, Idx2, Idx3) ---
        // Inferência: Flags nos bits 0,1,2 selecionam vertexPool[0] vs vertexPool[3] (base vs transformado)
        // O código repete a lógica 3x para v[0], v[1], v[2] usando idxPtr[-1], [0], [1]
        // idxPtr[2] é lido mas não usado para vértice? (Quad strip?)
        
        // Simplificação: GetVertex(idxPtr[i], &v[i])
        // Lógica real do decompilado para v[0]:
        uint flags = idxPtr[-1];
        v[0].x = (flags & 1) ? vertexPool[3].x : vertexPool[0].x;
        v[0].y = (flags & 2) ? vertexPool[3].y : vertexPool[0].y;
        v[0].z = (flags & 4) ? vertexPool[3].z : vertexPool[0].z;
        
        flags = idxPtr[0];
        v[1].x = (flags & 1) ? vertexPool[3].x : vertexPool[0].x;
        v[1].y = (flags & 2) ? vertexPool[3].y : vertexPool[0].y;
        v[1].z = (flags & 4) ? vertexPool[3].z : vertexPool[0].z;

        flags = idxPtr[1];
        v[2].x = (flags & 1) ? vertexPool[3].x : vertexPool[0].x;
        v[2].y = (flags & 2) ? vertexPool[3].y : vertexPool[0].y;
        v[2].z = (flags & 4) ? vertexPool[3].z : vertexPool[0].z;

        // --- 2. Calcular Plano do Triângulo (Normal + D) ---
        TempVec3_Set(v[0].x, v[0].y, v[0].z);
        TempVec3_Set(v[1].x, v[1].y, v[1].z);
        TempVec3_Set(v[2].x, v[2].y, v[2].z);
        Plane_CalcFromTempVerts(); // Seta global g_PlaneNormal, g_PlaneD

        // --- 3. Calcular Normal Unitária Local (Redundante? Para teste de arestas) ---
        Vec3 edge1, edge2, normal;
        Vec3_Sub(&edge1, &v[1], &v[0]); // v1 - v0
        Vec3_Sub(&edge2, &v[2], &v[0]); // v2 - v0
        Vec3_Cross(&edge1, &edge2);     // edge1 = edge1 x edge2 (Normal não norm.)
        Vec3* n = Vec3_Normalize(&edge1); 
        triNormal[0] = n->x; triNormal[1] = n->y; triNormal[2] = n->z;

        // PlaneD = -Dot(Normal, v0)
        planeD = -Vec3_Dot((Vec3*)triNormal, &v[0]);

        // --- 4. Teste Backface / Paralelo ---
        // Dot(Normal, RayDir)
        float denom = triNormal[0] * ent->rayDir.x + 
                      triNormal[1] * ent->rayDir.y + 
                      triNormal[2] * ent->rayDir.z;

        if (denom < g_Epsilon) // Paralelo ou Backface (assumindo culling)
            continue; // Próximo triângulo

        // --- 5. Calcular Distância Interseção (t) ---
        // t = -(Dot(N, Origin) + D) / Denom
        // Código: planeD -= maxDist; t = -(Dot(N, Origin) + planeD) / denom;
        // Inferência: 'maxDist' (param_3) é subtraído de D para otimizar clamp posterior? 
        // Ou param_3 é um offset da origem.
        planeD -= maxDist; 
        float num = -(Vec3_Dot((Vec3*)triNormal, &ent->rayOrigin) + planeD);
        t = num / denom;

        // Early out: mais longe que melhor hit atual (outResult[0])
        if (t > outResult[0]) 
            continue;

        // --- 6. Testar Ponto no Triângulo (Edge Planes) ---
        // Calcula planos das 3 arestas (V0->V1, V1->V2, V2->V0)
        // Normal da aresta = Cross(TriNormal, EdgeVector) -> Aponta para dentro
        // Dist = -Dot(EdgeNormal, VertexStart)
        
        // Aresta 0: V0 -> V1
        Vec3_Sub(&edge1, &v[1], &v[0]);
        Vec3_Cross(&triNormal, &edge1); // Usa triNormal como temp? Código usa buffers locais complexos.
        Vec3_Normalize(&triNormal); 
        edgeNormals[0] = *(Vec3*)&triNormal; // Cuidado: triNormal sobrescrito
        edgeDist[0] = -Vec3_Dot(&edgeNormals[0], &v[0]);

        // Aresta 1: V1 -> V2 ... (Similar)
        // Aresta 2: V2 -> V0 ... (Similar)
        // O decompilado faz isso chamando FUN_1000d0e0 / FUN_1000c180 / FUN_1000d6d0 / FUN_10018ee0 / FUN_1005c310 / FUN_10018ec0 repetidamente.

        // Validação Ponto Interno:
        // P = Origin + t * Dir
        // Testa Dot(EdgeNormal[i], P) + EdgeDist[i] >= -Epsilon para i=0,1,2
        // O código faz: FUN_10061eb0 (calc P?), FUN_1007c570, FUN_10010960, depois compara _DAT_10100498 com t + edgeDist[i].
        
        bool inside = true;
        // Simulação da lógica de comparação final do decompilado:
        // if (g_Epsilon <= t + edgeDist[0] && g_Epsilon <= t + edgeDist[1] && ...) inside = true;
        
        // Inferência: As variáveis local_10c, local_fc, local_bc, local_ac guardam edgeDist[0..3].
        // O código testa 4 distâncias (Quad?), mas loop é triângulo. Provavelmente 3 arestas + 1 extra ou padding.
        
        if (inside) 
        {
            // HIT CONFIRMADO
            outResult[0] = t;                 // Distância
            outResult[1] = triNormal[0];      // Normal X (inferência: triNormal salvo antes de sobrescrever)
            outResult[2] = triNormal[1];      // Normal Y
            outResult[3] = triNormal[2];      // Normal Z
            hit = true;
            // Não dá break! Continua procurando hit mais próximo (menor t).
            // goto LAB_1007c54d (fim do loop iteration)
        }
        else 
        {
            // --- 7. Fallback: Teste de Arestas (CCD / Colisão Contínua / Espessura) ---
            // Se maxDist > Epsilon (param_3 > g_Epsilon)
            if (maxDist > g_Epsilon)
            {
                // Chama 4x para arestas (V3-V0, V0-V1, V1-V2, V2-V3?)
                // v[3] seria v[0] de novo? Ou vértice extra do quad.
                // Args: vStart, vEnd, triNormal, edgePlane, ent, maxDist, outResult
                bool h1 = Edge_Check(&v[3], &v[0], (Vec3*)triNormal, &edgeNormals[0], ent, maxDist, outResult);
                bool h2 = Edge_Check(&v[0], &v[1], (Vec3*)triNormal, &edgeNormals[1], ent, maxDist, outResult);
                bool h3 = Edge_Check(&v[1], &v[2], (Vec3*)triNormal, &edgeNormals[2], ent, maxDist, outResult);
                bool h4 = Edge_Check(&v[2], &v[3], (Vec3*)triNormal, &edgeNormals[3], ent, maxDist, outResult); // Inferência v[3]
                hit = hit || h1 || h2 || h3 || h4;
            }
        }

LAB_NEXT_TRI:
        idxPtr += 4; // Avança 4 uints (16 bytes)
    }

    return hit;
}
```

---

### Observações Finais
1.  **Otimização Estranha:** `planeD -= maxDist` antes de calcular `t` sugere que `maxDist` é usado para deslocar o plano na direção da normal, efetivamente fazendo um "shrink" da malha ou teste de proximidade, não um clamp padrão de `t`.
2.  **Vertex Pool (`param_4`):** A lógica de flags (`& 1`, `& 2`, `& 4`) aplicada independentemente a X, Y, Z é **muito incomum** para seleção de vértice (geralmente seleciona o vetor inteiro). Isso sugere que `param_4` pode conter **componentes mistos** (ex: Base X, Base Y, Transformed Z) ou que as flags representam **máscaras de componente** para skinning/morphing por vértice.
3.  **Estrutura de Índice:** 4 `uints` por triângulo. 3 usados para vértices (com flags), 1 lido (`puVar11[2]`) mas aparentemente não usado para buscar vértice no loop principal (usado depois no `FUN_1007b970` como `&local_118`). Isso sugere **Quad Strips** ou **Triângulos com vértice compartilhado explícito** para testes de aresta.
4.  **Variáveis Globais Temporárias:** `FUN_1000d0e0` / `FUN_1000c180` / `FUN_10018ec0` dependem fortemente de estado global (registradores FPU ou variáveis estáticas), o que torna o pseudocódigo acima uma aproximação funcional, não uma tradução literal de registradores.