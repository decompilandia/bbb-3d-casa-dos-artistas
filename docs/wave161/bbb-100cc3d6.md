# Relatório de Análise: `FUN_100cc3d6`

## 1. Informações Gerais
*   **Endereço:** `0x100cc3d6`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), passa parâmetros via pilha.
*   **Tipo de Retorno:** `uint` (32 bits), mas efetivamente retorna um valor de 16 bits (devido a `& 0xffff`).

## 2. Nome Provável
*   **`GetInputState`** ou **`CheckKeyState`** (inferência)
*   **Justificativa:** A função recebe um índice (`param_1`) e uma máscara de bits (`param_2`), consulta uma tabela global ou chama uma função de sistema para obter um estado bruto (`local_8`) e retorna o resultado mascarado. O valor sentinela `0xFFFF` sugere verificação de "tecla inválida/nula".

## 3. Parâmetros
| Registro/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `ushort` | `keyIndex` / `inputId` | Identificador da tecla/entrada a ser verificada. `0xFFFF` indica inválido. |
| `[esp+8]` | `ushort` | `mask` / `bitMask` | Máscara de bits para filtrar flags específicas do estado retornado (ex: pressionado, solto, clicado). |

## 4. Variáveis Locais
| Endereço (Stack) | Tipo | Nome Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `[ebp-8]` | `uint` | `local_8` | `rawState` | Armazena o estado bruto lido da tabela global ou retornado pela API do sistema. |

## 5. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Descrição |
| :--- | :--- | :--- |
| `0x100e54a0` | `PTR_DAT_100e54a0` | **Ponteiro para Tabela de Estados de Entrada (inferência)**. Aponta para um array de `ushort` (2 bytes por entrada). Índices válidos: `0` a `255` (`0xFF`). |
| `FUN_100861d2` | `FUN_100861d2` | **Função de Fallback/API de Sistema (inferência)**. Chamada para índices `>= 0x100`. Provavelmente `DirectInput_GetDeviceState` ou wrapper interno do Blitz3D para dispositivos estendidos (joystick, mouse axes, etc). |

## 6. Chamadas Importantes
1.  **`FUN_100861d2(1, &param_1, 1, &local_8, 0, 0)`**
    *   Chamada apenas se `param_1 >= 0x100`.
    *   Argumentos: `1` (flag/tipo?), endereço do índice, `1` (contagem?), endereço de saída, `0, 0` (flags extras).
    *   Retorna `int` (sucesso `!= 0`, falha `== 0`).

## 7. Passo a Passo (Lógica)
1.  **Validação Inicial:** Verifica se `param_1 == 0xFFFF`. Se verdadeiro, retorna `0` imediatamente (entrada inválida/sentinela).
2.  **Caminho Rápido (Índices 0-255):**
    *   Se `param_1 < 0x100` (256):
    *   Calcula offset: `PTR_DAT_100e54a0 + (param_1 * 2)` (tamanho `ushort`).
    *   Lê `ushort` desse endereço e estende para `uint` em `local_8`.
3.  **Caminho Lento/Estendido (Índices >= 256):**
    *   Chama `FUN_100861d2` passando o índice por referência e buffer de saída `local_8`.
    *   Se a chamada falhar (retorno `0`), retorna `0`.
4.  **Aplicação da Máscara e Retorno:**
    *   Aplica máscara de 16 bits no estado bruto: `local_8 & 0xFFFF`.
    *   Aplica máscara do parâmetro: `resultado & param_2`.
    *   Retorna resultado final.

## 8. Pseudocódigo Limpo

```c
/**
 * Verifica o estado de uma entrada (tecla/botão) aplicando uma máscara de bits.
 * 
 * @param inputId   ID da entrada (0-255: tabela interna; >=256: dispositivo estendido). 0xFFFF = Inválido.
 * @param bitMask   Máscara de bits para testar flags específicas (ex: KEY_DOWN, KEY_PRESSED).
 * @return          Estado filtrado (0 se inválido, falha ou flag não setada).
 */
uint GetInputState(ushort inputId, ushort bitMask)
{
    uint rawState = 0;

    // 1. Verifica sentinela de entrada inválida
    if (inputId == 0xFFFF) {
        return 0;
    }

    // 2. Caminho rápido: Tabela interna de teclado (0-255)
    if (inputId < 0x100) {
        // PTR_DAT_100e54a0 -> ushort g_KeyStateTable[256] (inferência)
        rawState = (uint)g_KeyStateTable[inputId]; 
    }
    // 3. Caminho estendido: Joystick, Mouse, ou dispositivos DirectInput (>= 256)
    else {
        // FUN_100861d2 -> DirectInput_GetDeviceState / Blitz3D_PollDevice (inferência)
        // Args: (flags?, &inputId, count?, &outState, 0, 0)
        int success = FUN_100861d2(1, &inputId, 1, &rawState, 0, 0);
        if (success == 0) {
            return 0; // Falha ao ler dispositivo
        }
    }

    // 4. Garante 16 bits e aplica máscara solicitada
    return (rawState & 0xFFFF) & (uint)bitMask;
}
```

## 9. Observações Finais
*   A tabela em `PTR_DAT_100e54a0` é atualizada provavelmente a cada frame pelo loop principal do Blitz3D (`PollInput`).
*   O uso de `ushort` para o estado sugere que cada entrada guarda *flags* (ex: bit 0 = Down, bit 1 = PressedThisFrame, bit 2 = ReleasedThisFrame) em vez de apenas booleano.
*   A função `FUN_100861d2` é crítica para suporte a mais de 256 entradas (comum em engines que mapeiam eixos de mouse/joystick como "teclas" virtuais).