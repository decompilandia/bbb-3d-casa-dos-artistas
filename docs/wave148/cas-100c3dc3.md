# Relatório de Análise: `FUN_100c3dc3`

## 1. Informações Gerais
*   **Endereço:** `0x100c3dc3`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), recebe 1 argumento inteiro (`int param_1`).
*   **Nome Provável:** `Entity_InitTimer` / `Object_SetupTimer` / `Timer_Configure` (inferência baseada na lógica de configuração de contadores e callback).
*   **Retorno:** `void`.

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para a estrutura da entidade/objeto (`Entity*` ou `Object*`). |

## 3. Globais e Estruturas (Offsets Inferidos)
A função manipula offsets relativos a `param_1` (base do objeto). A estrutura aparente é:

```c
struct GameEntity { // (inferência)
    // ... outros campos ...
    // Offset 0x27c (636): Ponteiro/Handle para o timer ou callback ativo.
    void*       timer_handle;        // 0x27c
    
    // Offset 0x284 (644): Valor calculado do delay/intervalo (clamped 100..65535).
    int         timer_delay_ms;      // 0x284
    
    // Offset 0x288 (648): Flag de estado / contador / ID do timer (zerado aqui).
    int         timer_state_or_id;   // 0x288
    
    // Offset 0x28c (652): Cópia do delay clampado para 16 bits (max 0xFFFF).
    int         timer_delay_clamped; // 0x28c
    
    // Offset 0x284 é lido em FUN_100c3ce8 (ver chamadas).
};
```

**Globais Acessados:**
*   `DAT_1010032c` (Endereço `0x1010032c`): Ponteiro de função (function pointer) para criação/registro de timer/callback. Assinatura provável: `void* (*)(int delay, int flags, void* callback, void* userdata, int param)`.

## 4. Chamadas Importantes
| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `FUN_100c3da6` | Função Interna | Provavelmente limpa/reseta estado anterior do timer na entidade. |
| `FUN_100c3ce8` | Função Interna | **Getter**: Lê um valor base de tempo da entidade (offset `0x284` ou similar) e retorna `int`. |
| `DAT_1010032c` (Indireto) | Função de Engine/Callback | **Registro de Timer**: Cria um timer periódico ou *one-shot* com callback `LAB_100c3d8c`. |
| `LAB_100c3d8c` | Código (Label) | **Callback do Timer**: Endereço de código passado como função de retorno para o timer. |

## 5. Passo a Passo (Lógica)
1.  **Limpeza/Preparação:** Chama `FUN_100c3da6(param_1)` para resetar estado prévio do timer nesta entidade.
2.  **Leitura Base:** Chama `FUN_100c3ce8(param_1)` para obter um valor base de tempo (em milissegundos, inferência).
3.  **Ajuste de Offset:** Subtrai **500** do valor base (`iVar1 = base - 500`).
4.  **Clamp Mínimo:** Se o resultado for menor que **100**, força para **100** (delay mínimo de 100ms).
5.  **Armazenamento (Delay Calculado):** Salva o valor ajustado em `param_1 + 0x284`.
6.  **Reset de Estado:** Zera `param_1 + 0x288` (flag/ID/contador).
7.  **Clamp Máximo (16-bit):** Se o valor ajustado exceder `0xFFFF` (65535), limita a `0xFFFF`.
8.  **Armazenamento (Delay Final):** Salva o valor clampado em 16 bits em `param_1 + 0x28c`.
9.  **Registro do Timer:** Chama a função global `DAT_1010032c` passando:
    *   Delay final (`iVar1` clampado).
    *   `0` (flags/parâmetro extra).
    *   Ponteiro para `LAB_100c3d8c` (rotina de callback).
    *   `param_1` (ponteiro `this`/userdata para o callback).
    *   `0` (parâmetro extra).
10. **Guarda Handle:** Armazena o retorno (handle do timer) em `param_1 + 0x27c`.

## 6. Pseudocódigo Limpo

```c
// Definições de tipo para clareza (inferência)
typedef void* TimerHandle;
typedef void (*TimerCallback)(void* userdata); // Assinatura provável do callback

// Ponteiro global para função de sistema de timer (inferência: Blitz3D BBTimerCreate ou similar)
extern TimerHandle (*g_pfnCreateTimer)(int delay_ms, int flags, TimerCallback cb, void* userdata, int param);

// Offset 0x284 lido por FUN_100c3ce8
// Offset 0x27c = TimerHandle
// Offset 0x288 = int state
// Offset 0x28c = short delay_clamped

void Entity_SetupTimer(Entity* pEntity)
{
    // 1. Reseta timer anterior se houver
    Entity_ResetTimerState(pEntity); // FUN_100c3da6

    // 2. Obtém delay base configurado na entidade
    int baseDelay = Entity_GetBaseTimerDelay(pEntity); // FUN_100c3ce8

    // 3. Aplica lógica de ajuste: delay = base - 500ms (compensação/lead time?)
    int calculatedDelay = baseDelay - 500;

    // 4. Garante delay mínimo de 100ms
    if (calculatedDelay < 100) {
        calculatedDelay = 100;
    }

    // 5. Salva delay calculado (sem clamp superior ainda)
    pEntity->timer_delay_ms = calculatedDelay; // Offset 0x284

    // 6. Zera estado/flag interno
    pEntity->timer_state_or_id = 0;            // Offset 0x288

    // 7. Clamp superior para 16 bits (65535 ms ~ 65 seg) para registro no sistema
    int clampedDelay = calculatedDelay;
    if (clampedDelay > 0xFFFF) {
        clampedDelay = 0xFFFF;
    }

    // 8. Salva delay final clampado
    pEntity->timer_delay_clamped = clampedDelay; // Offset 0x28c

    // 9. Registra timer no sistema global (Engine/OS)
    // Callback: Timer_CallbackHandler (LAB_100c3d8c)
    // Userdata: pEntity (para o callback saber de quem é)
    TimerHandle hTimer = g_pfnCreateTimer(
        clampedDelay, 
        0, 
        Timer_CallbackHandler, // LAB_100c3d8c
        pEntity, 
        0
    );

    // 10. Guarda handle para futura destruição/gerenciamento
    pEntity->timer_handle = hTimer; // Offset 0x27c
}
```

## 7. Observações Finais
*   A subtração de **500ms** sugere uma compensação de latência ou *lead time* (ex: disparar evento 500ms antes do tempo "real" da entidade).
*   O clamp duplo (mín 100, máx 65535) indica que o sistema de timer subjacente (`DAT_1010032c`) aceita apenas `WORD`/`unsigned short` para o delay.
*   `LAB_100c3d8c` é o endereço do handler de callback; em C original seria um ponteiro para função estática.
*   `FUN_100c3da6` e `FUN_100c3ce8` são helpers locais deste módulo.