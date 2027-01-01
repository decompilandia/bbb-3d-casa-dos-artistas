## Relatório de Análise: `FUN_100a6aaa`

### 1. Informações Gerais
*   **Endereço:** `0x100a6aaa`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BBB3D), sem parâmetros formais.
*   **Nome Provável:** `InicializarSistemaTempo` ou `SetupTimerPrincipal` (inferência).
*   **Retorno:** `void`.

### 2. Parâmetros
*   **Nenhum parâmetro explícito** detectado na assinatura.

### 3. Variáveis Globais e Estruturas (Offsets)
| Endereço | Tipo/Offset | Descrição | Uso na Função |
| :--- | :--- | :--- | :--- |
| `DAT_1013367c` | `uint16_t` (acesso `_0_2_`) | **Flags de Estado Global / Configuração do Motor** (inferência). Bitmask de status do sistema. | **Escrita (OR):** Seta bits `0x100` e `0x004`. |
| `DAT_10133680` | `uint32_t` / `int` | **Timestamp Inicial / Contador de Ticks Bruto** (inferência). Armazena o valor retornado pela função de tempo. | **Escrita:** Recebe retorno de `DAT_10100200`. |
| `DAT_10133664` | `uint32_t` / `int` | **Tempo Base / Referência de Frame Inicial** (inferência). Cópia do timestamp inicial para cálculos de delta time. | **Escrita:** Cópia de `DAT_10133680`. |
| `DAT_10100200` | `uint32_t (*)()` (Ponteiro de Função) | **Ponteiro para `GetTickCount` (Win32) ou `timeGetTime` / `QueryPerformanceCounter` wrapper** (inferência). Resolvido em tempo de execução (IAT/Import Thunk). | **Leitura/Call:** Invocado para obter tempo atual. |

**Detalhe dos Bits em `DAT_1013367c` (inferência):**
*   `0x100` (Bit 8): Flag "Timer Inicializado" ou "High-Res Timer Ativo".
*   `0x004` (Bit 2): Flag "Sistema de Tempo Pronto" ou "Loop Principal Ativo".

### 4. Chamadas Importantes
1.  **`(*DAT_10100200)()`** (Endereço `0x10100200`):
    *   Função importada do Windows API (provavelmente `kernel32.GetTickCount` ou `winmm.timeGetTime`).
    *   Retorna contagem de milissegundos desde o boot do sistema (DWORD).
    *   **Crítica:** Define o ponto zero temporal do jogo.

### 5. Passo a Passo (Lógica da Função)
1.  **Atualização de Flags de Estado:** Realiza operação `OR` bit a bit em `DAT_1013367c` com o valor `0x104`. Isso sinaliza para o resto do motor que o subsistema de tempo foi configurado e está ativo.
2.  **Captura do Tempo Inicial:** Chama a função apontada por `DAT_10100200` (API de tempo do Windows) para obter o timestamp atual em milissegundos.
3.  **Armazenamento do Timestamp Bruto:** Salva o valor retornado em `DAT_10133680`. Este valor representa o "tempo zero" absoluto do sistema operacional.
4.  **Inicialização da Referência de Frame:** Copia o valor de `DAT_10133680` para `DAT_10133664`. Esta variável servirá como `last_frame_time` ou `base_time` para o cálculo de *delta time* no loop principal.
5.  **Retorno:** Finaliza a inicialização.

### 6. Pseudocódigo Limpo (C Style)

```c
// Globais (Endereços reais mantidos para referência cruzada)
extern uint16_t g_EngineFlags;        // 0x1013367c
extern uint32_t g_InitialRawTime;     // 0x10133680
extern uint32_t g_LastFrameTime;      // 0x10133664
extern uint32_t (*g_pfnGetSystemTime)(); // 0x10100200 (Ponteiro IAT para GetTickCount/timeGetTime)

void InicializarSistemaTempo(void)
{
    // 1. Seta flags de inicialização do timer (Bits 8 e 2)
    // 0x104 = 0x100 | 0x004
    g_EngineFlags |= 0x104;

    // 2. Obtém timestamp inicial do SO (ms desde boot)
    g_InitialRawTime = g_pfnGetSystemTime();

    // 3. Inicializa variável de controle de frame/delta time
    g_LastFrameTime = g_InitialRawTime;
}
```

---
*Relatório gerado automaticamente a partir de snippet Ghidra. Inferências marcadas com (inferência).*