# Relatório de Análise: `FUN_1008a5ad`

## 1. Informações Gerais
*   **Endereço:** `0x1008a5ad`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), recebe 1 argumento em `param_1` (stack/registrador).
*   **Tipo de Retorno:** `uint` (32 bits). O retorno final mascara os 8 bits menos significativos (`& 0xffffff00`), sugerindo um código de status/erro no byte alto ou um handle/ponteiro alinhado.

## 2. Nome Provável (Inferência)
*   `GameLoop_CheckStateAndDispatch` ou `MainLoop_FrameUpdate`
*   **Justificativa:** A função verifica um contador global de tempo/frame (`FUN_1008f084`), checa flags de estado global (`PTR_DAT_100e885c`), e despacha para um método virtual (`offset 0x184`) de um objeto obtido via `FUN_10089832`. Típico de um loop principal que decide se processa a lógica do frame atual.

## 3. Parâmetros
| Nome (Original) | Tipo | Descrição Provável |
| :--- | :--- | :--- |
| `param_1` | `undefined4` (uint/pointer) | Contexto do jogo, ponteiro para estrutura principal ou ID de entidade/cena passada para `FUN_10089832`. |

## 4. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Offset | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `PTR_DAT_100e885c` | Base | `void*` | **Ponteiro Global para Estrutura de Estado Principal** (provavelmente `GameContext*` ou `BB3D_Runtime*`). |
| | `+0x1c` | `uint` | **Contador de Frame/Tempo Atual Esperado**. Comparado com retorno de `FUN_1008f084()`. |
| | `+0x20` | `byte` (`char`) | **Flag de Pausa / Jogo Inativo / Menu**. Se `!= 0`, pula lógica principal e seta `DAT_100feaf4 = 2`. |
| `DAT_100feaf4` | Base | `uint` | **Variável Global de Estado/Modo**. Recebe `0` (tempo não bateu) ou `2` (jogo pausado/inativo). |
| `FUN_1008f084` | - | `uint ()` | **GetCurrentFrameCount / GetTickCount**. Retorna contador global de frames ou ticks. |
| `FUN_10089832` | - | `uint (uint)` | **GetEntityObject / GetContextObject**. Recebe `param_1`, retorna ponteiro para objeto (provavelmente vtable). |
| `VTable_Offset_0x184` | `+0x184` | `uint (uint)` | **Método Virtual: `ProcessFrame` / `Update` / `RunLogic`**. Chamado no objeto retornado por `FUN_10089832`. |

## 5. Chamadas Importantes
1.  **`FUN_1008f084()`**: Obtém tempo/frame atual.
2.  **`FUN_10089832(param_1)`**: Resolve objeto de processamento a partir do parâmetro.
3.  **`(*(code **)(obj + 0x184))(obj)`**: **Dispatch Virtual** (Callvirt) do método de update/lógica do frame.

## 6. Passo a Passo (Lógica)
1.  **Obtém Tempo Atual:** Chama `FUN_1008f084()` -> `uVar1`.
2.  **Checa Sincronismo de Frame:** Compara `uVar1` com `GameState->frameCounter` (offset `0x1c`).
    *   Se **iguais**: Seta `GlobalStateVar (DAT_100feaf4) = 0`. (Indica "frame já processado" ou "aguardando próximo tick"?).
3.  **Checa Flag de Pausa/Inativo:** Testa `GameState->pauseFlag` (offset `0x20`).
    *   Se **TRUE (não-zero)**: Seta `GlobalStateVar = 2`. Pula para retorno.
    *   Se **FALSE (zero)**: Prossegue para lógica ativa.
4.  **Lógica Ativa (Else):**
    *   Chama `FUN_10089832(param_1)` para obter ponteiro do objeto `pObj`.
    *   Se `pObj != NULL`:
        *   Chama método virtual `pObj->vtable[0x184/4](pObj)` (provavelmente `Update`/`Render`/`Logic`).
        *   **Retorna imediatamente** com o valor retornado por esse método virtual.
5.  **Retorno Padrão (Fallthrough):**
    *   Se `pObj == NULL` ou flag de pausa ativa: Retorna `uVar1 & 0xFFFFFF00` (Zera o byte baixo do contador de tempo/frame obtido no passo 1).

## 7. Pseudocódigo Limpo

```c
// Inferência de tipos baseada no uso
typedef struct GameState_t GameState;
typedef struct GameObject_t GameObject; // Provavelmente tem vtable

// Globais
extern GameState*   g_pGameState;       // PTR_DAT_100e885c
extern uint32_t     g_GlobalModeFlag;   // DAT_100feaf4

// Protótipos das chamadas
uint32_t GetCurrentFrameCount(void);    // FUN_1008f084
GameObject* GetGameObject(uint32_t context); // FUN_10089832

// Offset 0x184 na vtable = índice 97 (0x184 / 4)
// typedef uint32_t (*ProcessFrameFn)(GameObject* this);

uint32_t GameLoop_CheckStateAndDispatch(uint32_t contextParam)
{
    uint32_t currentFrame = GetCurrentFrameCount();
    
    // 1. Verifica se o frame global avançou/é o esperado
    if (g_pGameState->frameCounter == currentFrame) 
    {
        g_GlobalModeFlag = 0; // Estado: Sincronizado / Aguardando / Frame Skip?
    }

    // 2. Verifica flag de pausa/jogo parado (offset 0x20)
    if (g_pGameState->pauseFlag != 0) 
    {
        g_GlobalModeFlag = 2; // Estado: Pausado / Menu / Inativo
    }
    else 
    {
        // 3. Jogo ativo: Tenta obter objeto de lógica
        GameObject* pObj = GetGameObject(contextParam);
        if (pObj != NULL) 
        {
            // 4. Dispatch Virtual: Chama Update/ProcessFrame (vtable + 0x184)
            // Inferência: Retorno direto do resultado do processamento do frame
            return pObj->vtable->ProcessFrame(pObj); 
        }
    }

    // 5. Fallthrough: Pausado, sem objeto, ou frame sincronizado sem objeto
    // Retorna o frame atual com byte baixo zerado (alinhamento/flag clearing?)
    return currentFrame & 0xFFFFFF00;
}
```

## 8. Observações Finais
*   **Comportamento Estranho no Fallthrough:** Se `GetGameObject` retorna `NULL` (enquanto jogo não pausado), a função retorna o tempo mascarado em vez de um código de erro explícito. Pode indicar que `param_1` é opcional ou que o chamador espera esse valor mascarado.
*   **`DAT_100feaf4`**: Funciona como uma máquina de estados global simples: `0` (Frame OK/Sync), `2` (Pausado). Valores `1` ou `>2` não aparecem aqui.
*   **Offset `0x184`**: Índice 97 na vtable. Em engines Blitz3D derivados, índices altos costumam ser métodos de `Entity`/`Mesh`/`Scene` como `Update`, `Render` ou `HandleEvent`.