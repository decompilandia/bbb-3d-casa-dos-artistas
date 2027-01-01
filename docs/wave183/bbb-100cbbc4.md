## Relatório de Análise: `FUN_100cbbc4`

### 1. Assinatura e Nome Provável
*   **Endereço:** `0x100CBBBC` (inferido do nome `FUN_100cbbc4`)
*   **Nome Sugerido:** `GetAdjustedKeyCode` / `ProcessKeyInput` / `MapKeyWithModifierCheck`
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, registrador `EAX` para retorno e `ECX`/`stack` para `param_1`).
*   **Protótipo:**
    ```c
    uint GetAdjustedKeyCode(uint keyCode);
    ```

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (EAX/Stack) | `keyCode` | `uint` | Código da tecla bruta (provavelmente *scancode* ou *virtual key code* do DirectInput/Win32). |

### 3. Variáveis Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100E5490` | `DAT_100E5490` | `int` / `byte` | **Flag de modo de entrada / versão do subsistema**. Se `< 2`, usa caminho legado (tabela estática). Se `>= 2`, usa função dinâmica. |
| `0x100E549C` | `PTR_DAT_100E549C` | `byte *` | **Ponteiro para tabela de flags de teclas (Legado)**. Array indexado por `keyCode * 2`. Cada entrada parece ter 2 bytes (ou struct de 2 bytes). |
| `0x1007AF3A` | `FUN_1007AF3A` | `uint (uint, uint)` | **Função de verificação de estado de tecla (Moderno/Dinâmico)**. Recebe `(keyCode, mask)` e retorna estado. |

### 4. Lógica Passo a Passo
1.  **Verifica Modo de Entrada:** Testa a global `DAT_100E5490`.
    *   **Caminho Legado (`< 2`):** Acessa a tabela `PTR_DAT_100E549C` no índice `keyCode * 2`. Lê 1 byte (`byte` ptr) e aplica máscara `& 4` (bit 2). Resultado em `uVar1`.
    *   **Caminho Moderno (`>= 2`):** Chama `FUN_1007AF3A(keyCode, 4)`. Verifica se a flag `4` (bit 2) está ativa para essa tecla no sistema dinâmico.
2.  **Avalia Flag (Bit 2 / Valor 4):**
    *   Se `uVar1 == 0` (Flag **NÃO** setada): Executa transformação no `keyCode`.
    *   Se `uVar1 != 0` (Flag setada): Retorna `keyCode` original inalterado.
3.  **Transformação (Caso Flag == 0):**
    *   `keyCode = (keyCode & 0xFFFFFFDF) - 7;`
    *   `& 0xFFFFFFDF` limpa o **bit 5** (valor 32 / `0x20`). Em ASCII/Scancodes, isso geralmente converte **minúscula para maiúscula** (ex: 'a' (0x61) -> 'A' (0x41)).
    *   `- 7` subtrai 7 do resultado.
4.  **Retorno:** Retorna o `keyCode` processado (ou original).

### 5. Chamadas Importantes
*   **`FUN_1007AF3A(param_1, 4)`**: Verifica estado da tecla no sistema de entrada "moderno" (provavelmente wrapper DirectInput `GetDeviceState` ou similar). A máscara `4` sugere verificação de uma flag específica (ex: "IsExtendedKey", "IsKeyDown", "IsModifier", ou flag de "Tecla de Sistema"). **(inferência)**

### 6. Análise Semântica (Inferências)
*   **Bit 5 (`0x20`):** A operação `& 0xFFFFFFDF` é idempotente para códigos já maiúsculos/mapeados, mas força maiúsculas para letras ASCII minúsculas.
*   **Subtração de 7 (`-7`):** Juntamente com a força para maiúscula, sugere um mapeamento específico de layout de teclado ou conversão de *Scancode* para *Virtual Key Code* (ou vice-versa) para um subconjunto de teclas (ex: teclas de função, numpad, ou setas).
*   **Flag `4` (Bit 2):** Atua como **"Não Transformar"**. Se a tecla tem essa flag (ex: teclas modificadoras Shift/Ctrl/Alt, teclas de sistema, ou teclas já mapeadas), o código original é preservado.
*   **Global `DAT_100E5490`:** Provavelmente indica a versão do engine ou backend de input ativo (ex: `0`=Legado/DInput7, `1`=Legado/Win32, `2+`=Novo/DInput8/RawInput).

### 7. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Endereços originais mantidos para referência)
extern int      g_InputSystemMode;        // 0x100E5490
extern uint8_t* g_LegacyKeyFlagsTable;    // 0x100E549C (Tabela: [keyCode * 2] -> flags)
extern uint     (*GetKeyStateModern)(uint keyCode, uint mask); // 0x1007AF3A

/**
 * Processa código de tecla aplicando normalização (Uppercase + Offset -7)
 * a menos que a tecla possua a flag '0x4' (Bit 2) ativa no sistema de input.
 * 
 * @param keyCode Código bruto da tecla (Scancode/VK).
 * @return Código de tecla ajustado ou original.
 */
uint GetAdjustedKeyCode(uint keyCode)
{
    uint keyFlags = 0;

    // 1. Seleciona backend de verificação de flags
    if (g_InputSystemMode < 2) 
    {
        // Caminho Legado: Tabela estática (2 bytes por entrada? Acessa byte 0)
        // Índice = keyCode * 2
        keyFlags = g_LegacyKeyFlagsTable[keyCode * 2] & 0x4; 
    }
    else 
    {
        // Caminho Moderno: Função dinâmica
        keyFlags = GetKeyStateModern(keyCode, 0x4);
    }

    // 2. Se flag 0x4 NÃO está setada -> Aplica Transformação
    if (keyFlags == 0) 
    {
        // Limpa Bit 5 (0x20): Força Maiúscula (ASCII a-z -> A-Z)
        // Subtrai 7: Ajuste de offset específico do mapeamento do jogo.
        keyCode = (keyCode & 0xFFFFFFDF) - 7;
    }

    // 3. Retorna código processado
    return keyCode;
}
```

---

**Notas Finais:**
*   A multiplicação por 2 no índice da tabela legada (`keyCode * 2`) sugere fortemente que a estrutura da tabela tem **2 bytes por entrada** (ex: `struct { uint8_t flags; uint8_t padding_ou_outro_flag; }`), mas o código lê apenas o primeiro byte (`byte` ptr).
*   A constante `7` e a máscara `0xDF` são "Magic Numbers" específicos da engine BBB3D/Blitz3D para normalização de input.