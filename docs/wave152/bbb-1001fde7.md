# Relatório de Análise: `FUN_1001fde7` (Loop Principal / Game Loop)

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `MainGameLoop` / `RunFrameLoop` / `ProcessGameTick` (inferência) |
| **Endereço** | `0x1001FDE7` |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D BBB) |
| **Retorno** | `int` (Bool: `1` = Saiu limpo / Fim de jogo, `0` = Falha / Encerramento forçado) |
| **Parâmetros** | `int param_1` → **`target_frame_time_ms`** (Tempo alvo por frame em milissegundos, ex: 16 para ~60 FPS, 33 para ~30 FPS) |

---

## 2. Globais e Estruturas (Offsets Conhecidos)

| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição (Inferência baseada em SDK Blitz3D) |
| :--- | :--- | :--- | :--- |
| `0x100D1328` | `DAT_100D1328` | `int (*)()` | **`bbGetTime`** / `GetTickCount` wrapper. Retorna tempo atual em ms. |
| `0x100D10C4` | `DAT_100D10C4` | `void (*)(int)` | **`bbDelay`** / `Sleep` wrapper. Pausa execução por `n` ms. |
| `FUN_1001FD54` | `FUN_1001FD54` | `char (*)()` | **`ProcessGameFrame`** / `UpdateAndRender`. Retorna `0` (false) se deve sair do loop (ex: `EndGraphics`, `KeyHit(1)`, janela fechada). |

> **Nota:** Os endereços `0x100D1xxx` residem na seção `.data`/`.bss` (Data Segment), típicos de ponteiros de função importados do runtime `blitz3d.dll` ou `bbb3d.dll` e fixados na inicialização do motor.

---

## 3. Chamadas Importantes

1.  **`DAT_100D1328()` (GetTime)**: Captura timestamp inicial (`iVar3`) e timestamp final do frame (`iVar4`).
2.  **`FUN_1001FD54()` (ProcessFrame)**: **Coração do jogo**. Processa input, lógica, física, IA, renderização e swap de buffers.
3.  **`DAT_100D10C4(iVar4)` (Delay)**: Limita FPS (Frame Limiter). Dorme o tempo restante para atingir `param_1` ms/frame.

---

## 4. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização do Timer**: Chama `GetTime()` uma vez antes do loop (`iVar3 = tempo_inicial`).
2.  **Início do Loop Infinito**: `while(true)`.
3.  **Processamento do Frame**: Chama `FUN_1001FD54()`.
    *   Se retornar **`0` (False)**: Jogo solicitou saída (ESC, Fechar Janela, `End` command). **Retorna `0` imediatamente**.
4.  **Cálculo de Delta Time**: Chama `GetTime()` novamente (`tempo_atual`).
    *   `iVar4 = (tempo_inicial + target_ms) - tempo_atual`.
    *   *Lógica:* "Quanto tempo falta para completar o budget do frame?".
5.  **Verificação de Atraso (Break Condition)**:
    *   Se `iVar4 < 1`: O frame **estourou o orçamento** (lag). Não há tempo para dormir. **Sai do loop (`break`)** e retorna `1`.
6.  **Clamping do Sleep (Sanitização)**:
    *   Se `iVar4 > 100`: Limita sleep máximo a **100ms** (evita travar a thread por tempo excessivo se o relógio pular ou debug pause).
7.  **Sleep**: Chama `Delay(iVar4)` para ceder CPU.
8.  **Loop**: Repete do passo 3.
9.  **Fim da Função**: Se saiu pelo `break` (lag), retorna `1`.

---

## 5. Pseudocódigo Limpo (C Style)

```c
// Inferência: param_1 = target_frame_duration_ms (ex: 16 para 60Hz)
int MainGameLoop(int target_frame_duration_ms)
{
    // Ponteiros de função globais (inferidos do SDK Blitz3D)
    // typedef int (*PFN_GETTIME)();
    // typedef void (*PFN_DELAY)(int ms);
    // typedef char (*PFN_PROCESSFRAME)();
    
    PFN_GETTIME    pGetTime    = (PFN_GETTIME)    DAT_100D1328; // bbGetTime / timeGetTime
    PFN_DELAY      pDelay      = (PFN_DELAY)      DAT_100D10C4; // bbDelay   / Sleep
    PFN_PROCESSFRAME pProcessFrame = (PFN_PROCESSFRAME) FUN_1001FD54; // Lógica + Render

    int frame_start_time = pGetTime(); // Timestamp base

    while (true)
    {
        // 1. Executa um frame completo (Input, Logic, Render, Flip)
        // Retorna 0 se o jogo deve fechar (ex: usuário apertou ESC / fechou janela)
        if (pProcessFrame() == 0)
        {
            return 0; // Encerramento limpo solicitado
        }

        // 2. Calcula tempo gasto e tempo restante para o budget
        int current_time = pGetTime();
        // remaining = (start + budget) - now
        int remaining_ms = (frame_start_time + target_frame_duration_ms) - current_time;

        // 3. Se estourou o tempo (remaining <= 0), não dorme. 
        // Sai do loop para tentar recuperar ou rodar o mais rápido possível.
        if (remaining_ms < 1)
        {
            break; // Sai do while(true), retorna 1 no final
        }

        // 4. Clamp de segurança: não dormir mais que 100ms (proteção contra debug pause / clock jump)
        if (remaining_ms > 100)
        {
            remaining_ms = 100;
        }

        // 5. Yield CPU / Frame Limiter
        pDelay(remaining_ms);
    }

    // Retorna 1 indicando que saiu do loop por "Lag/Timeout" e não por pedido de saída do usuário
    return 1; 
}
```

---

## 6. Observações Técnicas (Inferências)

*   **Arquitetura de "Fixed Timestep" Simplificada**: O motor não acumula tempo para *fixed updates* (física) separados de *render*. Ele apenas tenta manter o loop rodando a `param_1` ms. Se a lógica+render passa de `param_1`, o loop roda "unthrottled" até a carga diminuir.
*   **`frame_start_time` não é atualizado dentro do loop**: Isso é **crítico**. `iVar3` é capturado **uma vez** na entrada da função.
    *   *Consequência:* Se houver `Delay`, o próximo frame alvo será `start + 2*target`, `start + 3*target`, etc. Isso mantém a **frequência média** correta ao longo do tempo (evita *drift*), mas significa que um frame muito lento "empurra" os frames subsequentes para mais tarde (sem *catch-up* imediato).
*   **Retorno `0` vs `1`**:
    *   `0`: `ProcessFrame` pediu quit (Menu Sair, Alt+F4, `End`).
    *   `1`: Loop quebrado por performance (`remaining < 1`). O chamador (provavelmente `WinMain` / `bbWinMain`) decide se tenta reiniciar ou fecha.
*   **Magic Number `100`**: Limite superior de `Sleep`. Comum em engines Win32 para evitar que `Sleep(INFINITE)` ou valores gigantes congelem a janela se o depurador pausar a thread ou se houver wrap-around de `GetTickCount` (antes do Vista/7).