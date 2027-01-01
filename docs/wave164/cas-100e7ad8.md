# Relatório de Análise: `FUN_100e7ad8`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100e7ad8`
*   **Nome Provável:** `Input_EnableMouseButton` / `Mouse_RegisterButtonCallback` (inferência)
*   **Assinatura Reconstruída:**
    ```c
    int __cdecl FUN_100e7ad8(int button_index);
    ```
*   **Convenção de Chamada:** `__cdecl` (caller cleanup, parâmetro na stack/registrador `param_1`).
*   **Retorno:** `int` (Booleano/Status: `1` para sucesso/condição atendida, `0` ou código de erro caso contrário).

## 2. Parâmetros
| Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (undefined4) | Índice do botão do mouse a ser verificado/habilitado (ex: 0=Esquerdo, 1=Direito, 2=Meio). Usado como máscara de bit e passado para a interface COM. |

## 3. Variáveis Locais
| Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- |
| `local_8` | `uint` (4 bytes) | Variável de saída (`[out]`) para receber flags/estado do dispositivo via `GetDeviceData` ou similar. Inicializada em 0. |
| `uVar1` | `uint` | Armazena o `HRESULT` de retorno da chamada COM e posteriormente o valor de retorno da função. |

## 4. Globais e Estruturas Acessadas (Offsets)
| Endereço | Nome (Ghidra) | Uso Contexto | Descrição Inferida |
| :--- | :--- | :--- | :--- |
| `DAT_10138b9c` | `g_pIDirectInputDevice` (inferência) | **Leitura/Escrita (vtable)** | Ponteiro para interface **`IDirectInputDevice8`** (ou `IDirectInputDevice2`). Usado para chamar método no offset `0x14` (`GetDeviceData` ou `GetDeviceState`). |
| `DAT_10103b28` | `g_DIDeviceObjectData` / `g_DataFormatElement` (inferência) | **Leitura (const)** | Ponteiro para estrutura `DIDEVICEOBJECTDATA` ou descrição de formato de dados (`DIOBJECTDATAFORMAT`) referente ao botão. Passado como parâmetro de entrada/saída para o método COM. |
| `DAT_1013dc98` | `g_EnabledMouseButtonsMask` (inferência) | **Escrita (Bitwise OR)** | **Bitmask global** (DWORD) que armazena quais botões do mouse estão "habilitados/ativos". Bit `param_1` é setado se a condição for verdadeira. |

## 5. Chamadas Importantes (Call Graph)
1.  **`[vtable + 0x14]`** (`DAT_10138b9c` -> `IDirectInputDevice::GetDeviceData` ou `GetDeviceState`)
    *   **Offset VTable:** `0x14` (5º método da vtable `IDirectInputDevice`).
    *   **Assinatura Provável:** `HRESULT GetDeviceData(DWORD cbObjectData, LPDIDEVICEOBJECTDATA rgdod, LPDWORD pdwInOut, DWORD dwFlags)` OU `GetDeviceState`.
    *   **Argumentos:**
        1.  `this` (`DAT_10138b9c`)
        2.  `&DAT_10103b28` (Buffer/Formato do objeto)
        3.  `param_1` (Índice do botão / Flags)
        4.  `&local_8` (Ponteiro para receber contagem/flags de estado)

## 6. Análise Passo a Passo (Lógica Reversa)

1.  **Inicialização:** `local_8 = 0`. Prepara variável de saída.
2.  **Chamada COM (DirectInput):** Invoca método no offset `0x14` da vtable do device (`DAT_10138b9c`).
    *   Passa o objeto/formato (`DAT_10103b28`), o índice do botão (`param_1`) e o endereço de `local_8`.
    *   **Objetivo:** Provavelmente consultar o estado atual ou dados do evento do botão `param_1`.
3.  **Verificação de Sucesso (HRESULT):** `if ((-1 < (int)uVar1) ...` -> Verifica `SUCCEEDED(hr)`. Se falhou (`hr < 0`), pula para retorno de erro.
4.  **Análise de Flags/Estado:** `uVar1 = local_8 & 3; if ((char)uVar1 == '\x03')`.
    *   Máscara `0x3` (bits 0 e 1) aplicada sobre o valor retornado em `local_8`.
    *   Verifica se o resultado é **exatamente 3** (`0b11`).
    *   **Interpretação (inferência):** `local_8` provavelmente contém flags de estado (ex: `DIDOI_DOWN` + `DIDOI_UP` ou flags de transição). Valor `3` indica condição específica (ex: botão pressionado *e* evento capturado, ou estado "Down" + "Pressed").
5.  **Atualização de Estado Global:** `DAT_1013dc98 = DAT_1013dc98 | 1 << ((byte)param_1 & 0x1f);`
    *   Seta o bit correspondente a `param_1` na bitmask global `DAT_1013dc98`.
    *   Marca o botão como "habilitado/processado/neste frame".
6.  **Retorno Sucesso:** `return 1;`
7.  **Retorno Falha:** `return uVar1 & 0xffffff00;`
    *   Retorna o `HRESULT` de erro zerando o byte menos significativo (garante retorno não-1 / falso). Se `SUCCEEDED` mas condição `== 3` falhou, `uVar1` vale `0, 1, ou 2` (valor de `local_8 & 3`), retorno será `0`.

## 7. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Inferidos)
extern IDirectInputDevice8* g_pDIMouseDevice;        // DAT_10138b9c
extern void*              g_pButtonDataFormat;       // DAT_10103b28 (DIDEVICEOBJECTDATA* ou DIOBJECTDATAFORMAT*)
extern uint32_t           g_EnabledMouseButtonsMask; // DAT_1013dc98

/**
 * Verifica estado de um botão do mouse via DirectInput e atualiza bitmask global se condição atendida.
 * 
 * @param button_index Índice do botão (0, 1, 2...).
 * @return 1 se sucesso e condição (state == 3) atendida, 0 ou HRESULT erro caso contrário.
 */
int __cdecl Input_CheckAndEnableMouseButton(int button_index)
{
    HRESULT hr;
    uint32_t device_out_flags = 0; // local_8

    // 1. Chamada DirectInput: GetDeviceData ou GetDeviceState (VTable + 0x14)
    //    Parâmetros: Device, Format/Buffer, ButtonIndex, &OutFlags
    hr = g_pDIMouseDevice->lpVtbl->GetDeviceData( // ou GetDeviceState dependendo da assinatura real
        g_pDIMouseDevice,
        g_pButtonDataFormat,
        button_index,
        &device_out_flags
    );

    // 2. Checa falha catastrófica (Device lost, Invalid Param, etc)
    if (FAILED(hr)) {
        // Retorna código de erro sanitizado (high bytes)
        return (hr & 0xFFFFFF00);
    }

    // 3. Analisa flags retornadas (lower 2 bits)
    //    Inferência: Verifica se estado == 3 (ex: DOWN | PRESSED / TRIGGERED)
    uint32_t state_flags = device_out_flags & 0x3;

    if (state_flags == 3) 
    {
        // 4. Seta bit na mask global de botões ativos/habilitados
        //    (byte)button_index & 0x1f garante shift seguro 0-31
        g_EnabledMouseButtonsMask |= (1u << ((uint8_t)button_index & 0x1F));
        
        return 1; // Sucesso Lógico (Botão ativo detectado)
    }

    // 5. Sucesso na chamada COM, mas condição de estado não atendida
    //    Retorna 0 (falso) pois state_flags (0,1,2) & 0xFFFFFF00 == 0
    return (state_flags & 0xFFFFFF00); // Efetivamente retorna 0
}
```

## 8. Observações Finais
*   **Dependência DirectInput:** Função fortemente acoplada à API `IDirectInputDevice8` (DirectX 8+).
*   **Magic Number `3`:** A verificação `== 3` sugere uma máquina de estados de 2 bits (ex: Bit 0 = Down, Bit 1 = Pressed/Triggered). `3` = Ambos setados.
*   **Bitmask Global:** `DAT_1013dc98` funciona como cache de botões "confirmados" ativos, provavelmente lido pelo loop principal de input do jogo (Blitz3D `MouseDown()` / `MouseHit()`).
*   **Segurança de Shift:** Uso de `& 0x1f` (mod 32) no shift indica defensividade contra índices inválidos, típico de código compilado com otimizações ou macros seguras.