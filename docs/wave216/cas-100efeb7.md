## Relatório de Análise: `FUN_100efeb7`

### 1. Informações Gerais
*   **Endereço:** `0x100efeb7`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/x86)
*   **Tipo de Retorno:** `int` (`undefined4`)
*   **Nome Provável:** `Entity_SetTarget` ou `Entity_AssignTarget` (inferência baseada no padrão *setter* + chamada de limpeza/pré-atribuição)

### 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ponteiro) | Ponteiro para a estrutura da entidade/objeto (`this`). |
| `param_2` | `undefined4` (ponteiro/handle) | Novo valor a ser atribuído ao offset `0x150` (provavelmente ponteiro para entidade alvo, *target*, ou objeto de foco). |

### 3. Análise Passo a Passo
1.  **Chama `FUN_100efe6e(param_1)`**:
    *   Executa rotina de preparação/limpeza na entidade (`param_1`) antes de atribuir o novo valor.
    *   Possivelmente libera referência anterior, reseta flags ou valida estado (inferência).
2.  **Atribuição Direta (`*(param_1 + 0x150) = param_2`)**:
    *   Escreve o valor de `param_2` no offset `0x150` da estrutura da entidade.
    *   Não há verificação de nulo ou contagem de referências visível neste trecho (inferência: gerenciamento de ciclo de vida feito em `FUN_100efe6e` ou externamente).
3.  **Retorno**:
    *   Retorna `0` (sucesso/void).

### 4. Globais, Estruturas e Offsets
| Offset | Tamanho | Uso Contexto | Observações |
| :--- | :--- | :--- | :--- |
| `+0x150` | 4 bytes | **Campo Alvo (Target)** | Armazena `param_2`. Provavelmente ponteiro para outra entidade (`Entity*`), alvo de IA, câmera ou interação. |

**Estrutura Parcial da Entidade (Inferência):**
```c
struct Entity { // Tamanho mínimo > 0x150 (336 bytes)
    // ... campos anteriores ...
    // offset 0x14C ...
    void*   m_pTarget;        // Offset 0x150 - Ponteiro genérico para alvo
    // ... campos posteriores ...
};
```

### 5. Chamadas Importantes
| Endereço | Nome | Relação |
| :--- | :--- | :--- |
| `0x100efe6e` | `FUN_100efe6e` | **Pré-condição / Limpeza**. Chamada antes da atribuição. Essencial para entender efeitos colaterais (ex: `Release` do target anterior). |

### 6. Pseudocódigo Limpo

```c
/**
 * Atribui um novo alvo (target) à entidade.
 * Chama rotina de limpeza/preparação interna antes da atribuição.
 *
 * @param pEntity   Ponteiro para a estrutura da entidade (this).
 * @param pNewTarget Ponteiro/handle para o novo alvo (offset 0x150).
 * @return          0 (sucesso).
 */
int Entity_SetTarget(Entity* pEntity, void* pNewTarget)
{
    // 1. Executa lógica de pré-atribuição (limpar target anterior, flags, etc.)
    Entity_PrepareTargetChange(pEntity); // FUN_100efe6e

    // 2. Atribui o novo ponteiro ao campo m_pTarget (offset 0x150)
    pEntity->m_pTarget = pNewTarget;

    return 0;
}
```

---
*Notas: Nomes de funções (`Entity_PrepareTargetChange`) e structs (`Entity`) são inferências baseadas em padrões de engine Blitz3D/BBB3D. Offset `0x150` confirmado no código assembly.*