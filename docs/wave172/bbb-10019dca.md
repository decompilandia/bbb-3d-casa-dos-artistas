## Relatório de Análise: `FUN_10019dca`

### 1. Informações Gerais
*   **Endereço:** `0x10019DCA`
*   **Convenção de Chamada:** `__fastcall` (primeiro parâmetro em `ECX`/`param_1`)
*   **Nome Provável:** `ResetGameStateFlags` / `InitRoundState` (inferência)
*   **Retorno:** `void`

### 2. Parâmetros
| Registrador/Variável | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` (ECX) | `undefined4` (provavelmente `int` ou `float` bits) | Valor de entrada do qual apenas o byte mais significativo (bits 24-31) é utilizado. |

### 3. Globais e Estruturas (Offsets)
*Base address: `0x10000000` (inferência padrão BBB3D)*

| Endereço Absoluto | Offset Relativo | Nome Atribuído (inferência) | Tipo | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `0x100FAAF8` | `+0xFAAF8` | `g_GameModeFlags` / `g_CurrentLevelID` | `byte` | Recebe o byte alto de `param_1`. |
| `0x100FAAFC` | `+0xFAAFC` | `g_TimerCounter` / `g_Score` | `dword` | Zera contador principal. |
| `0x100FAB00` | `+0xFAB00` | `g_FrameCounter` / `g_PlayerState` | `dword` | Zera estado secundário. |
| `0x100FAB04` | `+0xFAB04` | `g_GlobalFlag` / `g_RandomSeed` | `dword` | Zera flag global (acesso via `_DAT_` sugere `dd`). |

> **Nota:** O prefixo `_DAT_` em `_DAT_100fab04` indica que o Ghidra detecta uma definição de dado (`dd`/`dword`) sobreposta a um símbolo menor no mesmo endereço.

### 4. Passo a Passo (Análise Lógica)
1.  **Extração de Byte:** Isola o byte mais significativo (MSB) do parâmetro `param_1` através de *shift right* aritmético/lógico de 24 bits (`param_1 >> 0x18`).
2.  **Armazenamento de Modo/ID:** Armazena o byte extraído em `DAT_100faaf8` (provavelmente definindo o modo de jogo, ID de fase ou índice de personagem).
3.  **Zeragem de Estado:** Zera três variáveis globais consecutivas (`DAT_100faafc`, `DAT_100fab00`, `DAT_100fab04`), reinicializando contadores, pontuações ou flags de estado para o início de uma nova sessão/rodada.

### 5. Chamadas Importantes
*   **Nenhuma.** A função realiza apenas manipulação de registradores e memória global direta.

### 6. Pseudocódigo Limpo

```c
// Globals (Endereços base 0x100FAAF8)
extern unsigned char g_GameModeOrLevelID;   // 0x100FAAF8
extern unsigned int  g_MainCounter;         // 0x100FAAFC
extern unsigned int  g_SecondaryCounter;    // 0x100FAB00
extern unsigned int  g_GlobalStateFlag;     // 0x100FAB04

void __fastcall ResetGameStateFlags(unsigned int param_1)
{
    // Extrai o byte mais significativo (bits 24-31)
    unsigned char modeByte = (unsigned char)(param_1 >> 24);

    // Define modo/nível atual
    g_GameModeOrLevelID = modeByte;

    // Reseta estado da rodada/sessão
    g_MainCounter      = 0;
    g_SecondaryCounter = 0;
    g_GlobalStateFlag  = 0;
}
```