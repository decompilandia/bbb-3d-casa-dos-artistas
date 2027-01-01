## Relatório de Análise: `FUN_100d02cd`

### 1. Informações Gerais
*   **Endereço:** `0x100d02cd`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86 32-bit).
*   **Nome Provável:** `Entity_SetAnimFrame` ou `SetEntityAnimationFrame` (inferência baseada na lógica de validação de frame e escrita em offsets de entidade).
*   **Retorno:** `int` (Booleano: 1 = Sucesso, 0 = Falha).

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ponteiro) | `entityPtr` | Ponteiro para a estrutura da entidade/objeto do jogo. |
| `param_2` | `uint` | `frameIndex` | Índice do frame de animação desejado (base 0). |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_101337d8`** (Offset `0x101337d8`): Variável global de erro/estado.
    *   Escrita com `0xE` (14 decimal) em caso de falha. Provavelmente código de erro `ERR_INVALID_FRAME` ou similar (inferência).

#### Estrutura da Entidade (`param_1` / `Entity`)
| Offset | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x10` | `void*` | `animDataPtr` | Ponteiro para dados de animação (passado para `FUN_100c5798`). |
| `+0x80` | `uint` | `currentFrame` | **Escrita:** Recebe `param_2` (novo frame). |
| `+0x84` | `int` / `float`? | `frameTimer` / `animState` | **Escrita:** Zera (`0`). Provavelmente reseta temporizador de interpolação ou flags de estado. |

#### Estrutura de Dados de Animação (Retorno de `FUN_100c5798` / `iVar1`)
| Offset | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x10c` | `uint` | `totalFrames` / `frameCount` | **Leitura:** Limite superior para validação de `param_2`. |

### 4. Chamadas Importantes
*   **`FUN_100c5798(void* animDataPtr)`**
    *   Provavelmente valida ou recupera o ponteiro para a estrutura de dados da animação atual da entidade.
    *   Retorna `0` (NULL) se a entidade não tiver animação válida ou dados corrompidos.
    *   Retorna ponteiro para `AnimData` se válido.

### 5. Passo a Passo (Lógica)
1.  **Recupera Dados de Animação:** Chama `FUN_100c5798` passando o ponteiro em `entityPtr + 0x10`.
2.  **Validação Básica:** Verifica se o retorno (`iVar1`) não é `NULL`.
3.  **Validação de Limites (Bounds Check):** Verifica se `frameIndex` (`param_2`) é **menor** que o total de frames (`*(uint*)(iVar1 + 0x10c)`).
    *   *Nota:* Não verifica se `frameIndex >= 0` pois `param_2` é `uint` (unsigned).
4.  **Sucesso (Branch True):**
    *   Zera `entityPtr + 0x84` (reset timer/estado).
    *   Define `entityPtr + 0x80` = `frameIndex` (aplica novo frame).
    *   Retorna `1` (Sucesso).
5.  **Falha (Branch False):**
    *   Define global `DAT_101337d8` = `0xE` (Código de erro).
    *   Retorna `0` (Falha).

### 6. Pseudocódigo Limpo

```c
// Definições de tipos inferidas
typedef struct AnimData AnimData; // Tamanho mínimo 0x110
typedef struct Entity Entity;     // Tamanho mínimo 0x88

// Códigos de erro globais (inferência)
#define ERR_INVALID_ANIM_FRAME 0xE

// Global
extern int g_LastErrorCode; // DAT_101337d8

// Protótipo da função auxiliar
AnimData* GetValidAnimData(void* animPtr); // FUN_100c5798

/**
 * Define o frame atual da animação de uma entidade.
 * 
 * @param entityPtr Ponteiro para a estrutura da entidade.
 * @param frameIndex Índice do frame alvo (0 a TotalFrames-1).
 * @return 1 se sucesso, 0 se falha (entidade sem animação ou frame inválido).
 */
int Entity_SetAnimFrame(Entity* entityPtr, uint32_t frameIndex)
{
    // 1. Obtém estrutura de dados de animação válida
    AnimData* animData = GetValidAnimData(entityPtr->animDataPtr); // Offset +0x10
    
    // 2. Valida existência de animação e limites do frame
    // animData->totalFrames está em +0x10c
    if (animData != NULL && frameIndex < animData->totalFrames) 
    {
        // 3. Aplica novo frame e reseta estado/timer
        entityPtr->frameTimer = 0;       // Offset +0x84
        entityPtr->currentFrame = frameIndex; // Offset +0x80
        
        return 1; // Sucesso
    }

    // 4. Falha: Registra erro global
    g_LastErrorCode = ERR_INVALID_ANIM_FRAME; // 0xE
    return 0; // Falha
}
```