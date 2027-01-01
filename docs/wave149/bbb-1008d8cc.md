# Relatório de Análise: `FUN_1008d8cc`

## 1. Informações Gerais
*   **Endereço:** `0x1008d8cc`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), com dois parâmetros inteiros/ponteiros.
*   **Tipo de Retorno:** `int` (`undefined4`) — Booleano/Status (0 = Falha/Ignorado, 1 = Sucesso).

## 2. Nome Provável
*   **`Entity_SetRenderMode`** ou **`Object_SetAlphaMode`** (inferência)
*   *Justificativa:* A função verifica um estado global, valida um ponteiro de entidade (`param_1`), escreve um byte em `offset 0x5AA` (provavelmente modo de blend/alpha) e despacha para um manipulador específico se o tipo da entidade (`offset 0x10`) for `5`.

## 3. Parâmetros
| Reg/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entity_ptr` | `int` / `Entity*` | Ponteiro para a estrutura da entidade/objeto. Se `0`, reseta estado global. |
| `param_2` | `mode_value` | `int` / `char` | Valor do modo de renderização/alpha (apenas o byte baixo é usado). |

## 4. Globais e Estruturas (Offsets)

### Globais
| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `PTR_DAT_100e885c` | `int*` | Ponteiro global para estrutura de **Contexto do Motor / Cena Ativa** (inferência). |
| `DAT_100feaf4` | `int` | **Flag de Estado Global / Contador de Frame / Modo Ativo** (inferência). Resetado para `0` ou `0xE` (14). |

### Estrutura da Entidade (`param_1` / `Entity`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x10` | `char` / `byte` | **Tipo da Entidade** (inferência). Valor `5` identifica um subtipo específico (ex: Mesh, Sprite, Particle). |
| `+0x5AA` | `char` / `byte` | **Modo de Renderização / Alpha / Blend Mode** (inferência). Armazena o byte baixo de `param_2`. |

### Estrutura Contexto Global (`PTR_DAT_100e885c`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x1C` | `int` | **ID / Contador / Ponteiro de Frame Atual** (inferência). Comparado com retorno de `FUN_1008f084`. |

## 5. Chamadas Importantes
| Endereço | Nome / Assinatura | Descrição |
| :--- | :--- | :--- |
| `0x1008f084` | `FUN_1008f084()` | Retorna `int`. Provavelmente **`GetCurrentFrameID()`** ou **`GetRenderContextID()`** (inferência). |
| `0x10092eda` | `FUN_10092eda(int entity, int mode)` | Manipulador específico para entidades do **Tipo 5**. Aplica lógica customizada de renderização. |

## 6. Passo a Passo (Lógica)
1.  **Obtém Contexto Atual:** Chama `FUN_1008f084()` para pegar um ID/Contador atual (`iVar1`).
2.  **Verifica Sincronismo Global:** Compara `iVar1` com `GlobalContext[0x1C]`.
    *   Se **iguais**: Reseta `DAT_100feaf4` para `0` (estado "limpo"/sincronizado).
3.  **Valida Ponteiro da Entidade (`param_1`):**
    *   Se **nulo (0)**:
        *   Seta `DAT_100feaf4 = 0xE` (14) — Código de erro/estado "Entidade Inválida" (inferência).
        *   Retorna `0` (Falha).
4.  **Armazena Modo:** Escreve o byte baixo de `param_2` em `Entity[0x5AA]`.
5.  **Dispatch por Tipo:** Verifica `Entity[0x10]` (Tipo).
    *   Se **Tipo == 5**: Chama `FUN_10092eda(entity_ptr, mode_value)` para processamento especializado.
6.  **Sucesso:** Retorna `1`.

## 7. Pseudocódigo Limpo

```c
// Globals (inferência de nomes)
int g_GlobalState_Flag = 0;                 // DAT_100feaf4
EngineContext* g_pCurrentContext = NULL;    // PTR_DAT_100e885c

// Entity Structure (inferência)
struct Entity {
    // ... 0x10 bytes padding ...
    char type;              // +0x10
    // ... 0x59A bytes padding ...
    char renderMode;        // +0x5AA
    // ...
};

// External Functions
int GetCurrentFrameID();                    // FUN_1008f084
void HandleType5RenderMode(Entity* e, int mode); // FUN_10092eda

// ---------------------------------------------------------

int Entity_SetRenderMode(Entity* entity, int modeValue)
{
    int currentFrameID = GetCurrentFrameID();

    // Verifica se o contexto global está no frame esperado
    if (g_pCurrentContext->frameID == currentFrameID) { // Offset 0x1C
        g_GlobalState_Flag = 0; // Reseta flag de estado
    }

    // Validação de ponteiro nulo
    if (entity == NULL) {
        g_GlobalState_Flag = 14; // 0xE: Estado de erro "Entidade Nula" (inferência)
        return 0; // Falha
    }

    // Aplica o modo de renderização (apenas byte baixo)
    entity->renderMode = (char)modeValue; // Offset 0x5AA

    // Lógica específica para Tipo 5 (ex: Mesh/Alpha Entity)
    if (entity->type == 5) { // Offset 0x10
        HandleType5RenderMode(entity, modeValue);
    }

    return 1; // Sucesso
}
```