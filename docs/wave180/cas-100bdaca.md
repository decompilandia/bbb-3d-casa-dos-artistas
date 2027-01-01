## Relatório de Análise: `FUN_100bdaca`

### 1. Nome Provável
**`Entity_ApplyCollisionFlag`** ou **`Physics_SetEntityCollisionResponse`** (inferência)
*Baseado na verificação de flags de colisão (`0x200`) e chamada a rotina de cópia de vetor/matriz (`FUN_10099c40`) sobre offset `0x3C` (comum para dados de colisão/response em engines Blitz3D).*

---

### 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `pEntityA` / `pSource` | Ponteiro para entidade origem (verifica flag `0x200` no offset `0x68`). |
| `param_2` | `int` (ptr) | `pEntityB` / `pTarget` | Ponteiro para entidade alvo (recebe flag `0x200` no offset `0x8` e dados no `0x3C`). |
| `param_3` | `undefined4` (ptr/float*) | `pVectorData` / `pResponseVec` | Ponteiro para dados de vetor (provavelmente 2 floats: 8 bytes) a serem copiados. |

---

### 3. Passo a Passo (Lógica)
1.  **Validação de Ponteiros**: Verifica se `pEntityA` e `pEntityB` não são nulos.
2.  **Verificação de Flag (Origem)**: Checa se o bit `0x200` **NÃO** está setado em `pEntityA + 0x68` (campo de flags/estado da entidade origem).
3.  **Cópia de Dados de Colisão**: Se a condição acima for verdadeira, chama `FUN_10099c40` para copiar 8 bytes (provavelmente um vetor 2D ou dois floats) de `param_3` para `pEntityB + 0x3C` (offset de dados de resposta de colisão/velocidade).
4.  **Marcação de Processamento (Alvo)**: Seta o bit `0x200` em `pEntityB + 0x8` (campo de flags/estado da entidade alvo), indicando que a resposta de colisão foi aplicada/calculada.
5.  **Retorno**: Função `void`, retorna imediatamente se falhar nas validações.

---

### 4. Globais, Estruturas e Offsets (Inferidos)

#### Estrutura: `Entity` (Tamanho mínimo estimado: `0x6C+` bytes)
| Offset | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x08` | `uint32_t` | `flags_state_B` | **Escrita**: `OR 0x200` (Marca entidade B como processada/colidida). |
| `+0x3C` | `float[2]` / `Vector2` | `collision_response` / `velocity` | **Escrita (via call)**: Destino da cópia de 8 bytes (dados de resposta/impulso). |
| `+0x68` | `uint32_t` | `flags_state_A` | **Leitura**: Verifica se bit `0x200` **não** está setado (Condição de guarda). |

#### Constantes / Flags
| Valor | Significado Provável (inferência) |
| :--- | :--- |
| `0x200` | `FLAG_COLLISION_RESPONSE_APPLIED` ou `FLAG_PHYSICS_PROCESSED`. Usado bidirecionalmente: Origem verifica se *não* tem; Alvo recebe *setado*. |
| `8` (tamanho) | Tamanho de `Vector2` (2 * `float32`) ou `float[2]`. |

---

### 5. Chamadas Importantes
| Endereço | Nome Original | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10099c40` | `FUN_10099c40` | `void Vec2_Copy(float* dst, float* src, int size)` | Copia `size` bytes (8) de `src` (`param_3`) para `dst` (`pEntityB + 0x3C`). Rotina padrão de cópia de vetor/memória do runtime Blitz3D. |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Flags inferidas
#define ENTITY_FLAG_COLLISION_PROCESSED  0x200

// Estrutura parcial da Entidade (inferência)
typedef struct Entity {
    // ... campos anteriores ...
    uint32_t flags_0x08;        // +0x08: Flags de estado runtime (ex: colidiu, ativo)
    // ... campos intermediários ...
    float collisionData_0x3C[2]; // +0x3C: Vetor de resposta de colisão / impulso (x, y)
    // ... campos intermediários ...
    uint32_t flags_0x68;        // +0x68: Flags de configuração/tipo (ex: sólido, estático)
    // ...
} Entity;

/**
 * Aplica dados de resposta de colisão (impulso/velocidade) na entidade alvo (pEntityB)
 * se a entidade origem (pEntityA) não possuir a flag de processamento setada.
 * 
 * @param pEntityA   Entidade origem (verifica flag 0x200 em +0x68).
 * @param pEntityB   Entidade alvo (recebe dados em +0x3C e flag 0x200 em +0x08).
 * @param pResponseVec Ponteiro para vetor float[2] com dados de resposta (ex: normal * penetração).
 */
void Entity_ApplyCollisionResponse(Entity* pEntityA, Entity* pEntityB, const float* pResponseVec)
{
    // 1. Validação de ponteiros nulos
    if (pEntityA == NULL || pEntityB == NULL) {
        return;
    }

    // 2. Guarda: Verifica se Entidade A NÃO tem a flag 0x200 no offset 0x68
    // (inferência: A só processa colisão se NÃO for um tipo "já processado/estático/ignorado")
    if ((pEntityA->flags_0x68 & ENTITY_FLAG_COLLISION_PROCESSED) != 0) {
        return;
    }

    // 3. Copia 8 bytes (Vector2: x, y) de pResponseVec para pEntityB->collisionData_0x3C
    // FUN_10099c40(dst, src, size)
    Vec2_Copy(pEntityB->collisionData_0x3C, pResponseVec, 8);

    // 4. Marca Entidade B como tendo recebido processamento de colisão (flag 0x200 no offset 0x08)
    pEntityB->flags_0x08 |= ENTITY_FLAG_COLLISION_PROCESSED;
}
```