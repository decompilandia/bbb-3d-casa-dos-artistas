## Relatório de Análise: `FUN_100c6da7`

### 1. Nome Provável
**`Entity_GetPosition`** ou **`GetEntityXYZ`** (inferência)
*   **Justificativa:** A função lê valores nos offsets `0x15C` e `0x160` de uma estrutura de entidade (provavelmente coordenadas X e Y ou X e Z) e os escreve em ponteiros de saída (`param_2`, `param_3`). O prefixo `FUN_100c6da7` é o endereço bruto.

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` / `Entity*` | `entity` | Ponteiro para a estrutura da entidade (objeto do jogo). |
| `param_2` | `undefined4*` / `float*` | `out_x` | Ponteiro de saída para receber a coordenada no offset `0x15C` (provavelmente **X**). |
| `param_3` | `undefined4*` / `float*` | `out_y` | Ponteiro de saída para receber a coordenada no offset `0x160` (provavelmente **Y** ou **Z**). |

**Retorno:** `undefined4` (int/bool)
*   `1` (Sucesso): Valores copiados.
*   `0` (Falha): Ponteiro de entidade inválido ou sistema não pronto.

---

### 3. Passo a Passo (Lógica Interna)

1.  **Verificação de Contexto/Frame Atual:**
    *   Chama `FUN_100ce919()` (provavelmente `GetCurrentContext` ou `GetCurrentFrameID`).
    *   Compara o retorno com `*(int *)(PTR_DAT_1011b8c4 + 0x1c)` (Campo `current_context_id` ou `frame_count` do gerenciador global).
    *   **Se iguais:** Zera a variável global `DAT_101337d8` (flag de estado/erro = 0).

2.  **Verificação de Validade do Sistema/Gerenciador:**
    *   Verifica o byte em `PTR_DAT_1011b8c4[0x20]` (Offset `0x20` no gerenciador global).
    *   **Se zero (FALSE/Null):**
        *   Seta `DAT_101337d8 = 2` (Código de erro: "Sistema não inicializado" ou "Gerenciador inválido").
        *   Retorna `0` (Falha).

3.  **Extração de Coordenadas (Sucesso):**
    *   Se `param_2` não é nulo: Escreve `*(undefined4 *)(param_1 + 0x15C)` em `*param_2`.
    *   Se `param_3` não é nulo: Escreve `*(undefined4 *)(param_1 + 0x160)` em `*param_3`.
    *   Retorna `1` (Sucesso).

---

### 4. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Offset | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | Base | `GameManager*` / `BB3D_Runtime*` | Ponteiro global para a estrutura principal do runtime do Blitz3D. |
| | `+ 0x1C` | `int` | `current_frame_id` ou `active_context_id`. Usado para validar se a entidade pertence ao frame/contexto atual. |
| | `+ 0x20` | `char` / `bool` | `is_initialized` ou `valid_flag`. Flag mestre de validade do runtime. |
| `DAT_101337d8` | Base | `int` | `g_last_entity_error` ou `g_entity_status_flag`. Armazena código de status/erro da última operação de entidade (0=OK, 2=Erro Sistema). |
| `param_1` (Entity) | `+ 0x15C` | `float` / `int` | **Coordenada X** (ou componente 1 do vetor de posição). |
| `param_1` (Entity) | `+ 0x160` | `float` / `int` | **Coordenada Y** (ou Z / componente 2 do vetor de posição). |

> **Nota sobre Offsets de Entidade (inferência):** No Blitz3D clássico, a posição costuma estar em `0x30` (vetor). Offsets `0x15C`/`0x160` são altos, sugerindo uma estrutura de entidade estendida ("Casa dos Artistas" / BBB3D) ou que `param_1` aponta para um sub-componente (ex: `Entity->physics_body` ou `Entity->render_node`).

---

### 5. Chamadas Importantes

| Endereço | Nome Original | Nome Sugerido | Propósito |
| :--- | :--- | :--- | :--- |
| `100ce919` | `FUN_100ce919` | `GetCurrentFrameContextID` | Obtém ID do frame/contexto de execução atual para validação de sincronismo. |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Globals (inferidos)
struct GameManager {       // PTR_DAT_1011b8c4
    // ... 
    int current_frame_id;  // Offset 0x1C
    char is_valid;         // Offset 0x20
    // ...
} *g_gameManager;

int g_lastEntityStatus;    // DAT_101337d8

// Estrutura da Entidade (parcial, inferida)
struct Entity {
    // ... (0x15C bytes de padding/campos anteriores)
    float pos_x;           // Offset 0x15C
    float pos_y;           // Offset 0x160 (ou pos_z)
    // ...
};

// Função auxiliar (inferida)
int GetCurrentFrameContextID(); // FUN_100ce919

/**
 * Obtém a posição (X, Y) de uma entidade.
 * 
 * @param entity Ponteiro para a entidade.
 * @param out_x  Ponteiro para receber X (opcional).
 * @param out_y  Ponteiro para receber Y (opcional).
 * @return 1 se sucesso, 0 se falha (runtime inválido ou entity fora de contexto).
 */
int Entity_GetPosition(Entity* entity, float* out_x, float* out_y)
{
    int currentFrameId = GetCurrentFrameContextID();

    // Verifica se a entidade está sincronizada com o frame atual do gerenciador
    if (g_gameManager->current_frame_id == currentFrameId) {
        g_lastEntityStatus = 0; // OK / Reset status
    }

    // Verifica se o runtime/jogo está inicializado e válido
    if (!g_gameManager->is_valid) {
        g_lastEntityStatus = 2; // ERRO: Sistema não pronto
        return 0;
    }

    // Copia coordenadas se ponteiros de saída forem válidos
    if (out_x != NULL) {
        *out_x = entity->pos_x; // *(entity + 0x15C)
    }
    if (out_y != NULL) {
        *out_y = entity->pos_y; // *(entity + 0x160)
    }

    return 1; // Sucesso
}
```