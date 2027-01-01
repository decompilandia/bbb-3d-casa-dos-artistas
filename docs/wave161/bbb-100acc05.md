# Relatório de Análise: `FUN_100acc05`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100acc05`
*   **Nome Provável:** `CheckAndSetInputDeviceFlag` / `VerificarDispositivoEntradaEDefinirFlag` (inferência)
*   **Assinatura:** `uint __cdecl FUN_100acc05(uint deviceIndex)`
*   **Convenção de Chamada:** `__cdecl` (caller cleanup, parâmetro na stack/registrador `param_1`)

## 2. Parâmetros
| Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint` / `undefined4` | Índice do dispositivo de entrada a ser verificado (ex: 0=Teclado, 1=Mouse, 2=Joystick). Usado como máscara de bit e passado para a API do DirectInput. |

## 3. Variáveis Locais
| Endereço (Stack) | Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `EBP-0x8` | `local_8` | `uint` | Variável de saída (`[out]`) para receber o tipo/capacidade do dispositivo (`dwDevType`) retornado pela API. Inicializada com 0. |

## 4. Globais e Estruturas (Offsets)
| Endereço | Nome (Ghidra) | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x1011e394` | `DAT_1011e394` | `IDirectInput8A **` (inferência) | Ponteiro global para a interface **`IDirectInput8`** (objeto principal do DirectInput). Acessa a vtable em `[0]` e o método `GetDeviceStatus`/`GetDeviceCapabilities` no offset `0x14` (20 decimal / 5º método da vtable). |
| `0x100d3920` | `DAT_100d3920` | `GUID *` / `const GUID` (inferência) | Ponteiro para um **GUID** de dispositivo pré-definido (provavelmente `GUID_SysKeyboard`, `GUID_SysMouse` ou `GUID_Joystick`) armazenado na seção `.rdata`. |
| `0x1011e794` | `DAT_1011e794` | `uint` (Bitmask/Flags) | **Bitmask global de dispositivos ativos/presentes**. A função define o bit correspondente a `param_1` se o dispositivo for do tipo esperado. |

### Estrutura da VTable `IDirectInput8` (Parcial - Offset `0x14`)
*   Offset `0x00`: `QueryInterface`
*   Offset `0x04`: `AddRef`
*   Offset `0x08`: `Release`
*   Offset `0x0C`: `CreateDevice`
*   Offset `0x10`: `EnumDevices`
*   **Offset `0x14`: `GetDeviceStatus` OU `GetDeviceCapabilities`** (inferência baseada na assinatura `(This, guid, param, out)` e retorno de tipo em `local_8`).
    *   *Nota:* `GetDeviceCapabilities` (DI8) recebe `(LPCGUID, LPDIDEVCAPS)`. `GetDeviceStatus` recebe `(LPCGUID)`. A chamada passa 4 args (`This, guid, param_1, &local_8`), sugerindo `GetDeviceCapabilities` onde `param_1` seria `dwSize` da struct `DIDEVCAPS` ou um wrapper interno. No entanto, o teste `local_8 & 3 == 3` sugere leitura de `dwDevType` (offset 4 na struct `DIDEVCAPS`). Assumimos que a chamada preenche `local_8` com o `dwDevType` ou similar.

## 5. Chamadas Importantes
| Endereço | Função / Método | Descrição |
| :--- | :--- | :--- |
| `*(code **)(*DAT_1011e394 + 0x14)` | `IDirectInput8::GetDeviceCapabilities` (inferência) | Verifica as capacidades/tipo do dispositivo identificado por `DAT_100d3920`. Retorna `HRESULT` em `EAX` e preenche `local_8`. |

## 6. Passo a Passo (Lógica da Função)
1.  **Inicialização:** Zera a variável local `local_8` (receberá o tipo do dispositivo).
2.  **Chamada COM:** Chama o método no offset `0x14` da vtable de `DAT_1011e394` (`IDirectInput8`).
    *   Argumentos: Interface (`This`), GUID do dispositivo (`DAT_100d3920`), `param_1` (índice/tamanho), Ponteiro para saída (`&local_8`).
3.  **Verificação de Sucesso (HRESULT):** Testa se o retorno (`uVar1`) é `>= 0` (`SUCCEEDED`).
4.  **Verificação de Tipo:** Se sucesso, lê `local_8`, aplica máscara `& 3` (bits 0 e 1 - `DIDEVTYPE_*` baixo) e compara se igual a `3` (`0x03`).
    *   *Constante DirectInput:* `DI8DEVTYPE_KEYBOARD` = `0x11` (baixo byte `0x11` & 3 = 1), `DI8DEVTYPE_MOUSE` = `0x12` (& 3 = 2), `DI8DEVTYPE_JOYSTICK` = `0x13` (& 3 = 3).
    *   **Conclusão:** A função verifica especificamente se o dispositivo é um **Joystick/Gamepad** (`dwDevType & 0xFF == 0x13` -> `& 3 == 3`).
5.  **Atualização de Estado Global:** Se for Joystick (`== 3`), define o bit `param_1` na bitmask global `DAT_1011e794` (`flags |= 1 << param_1`).
6.  **Retorno:**
    *   Sucesso + É Joystick: Retorna `1` (TRUE).
    *   Falha na API ou Tipo incorreto: Retorna `uVar1 & 0xffffff00` (baixo byte zerado, tipicamente `0` / FALSE).

## 7. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Inferidos)
/* 0x1011e394 */ IDirectInput8A *g_pDirectInput;       // Interface principal DI8
/* 0x100d3920 */ const GUID *g_pTargetDeviceGUID;      // GUID do dispositivo alvo (ex: GUID_Joystick)
/* 0x1011e794 */ uint32_t g_ActiveDeviceBitmask;       // Bitmask de dispositivos detectados/ativos

// Constantes DirectInput (Inferência)
#define DI8DEVTYPE_JOYSTICK_BASE 0x13 // (DWORD) -> Low byte 0x13. (0x13 & 3) == 3
#define DIDEVCAPS_DWDEVTYPE_OFFSET 4  // Offset de dwDevType dentro de DIDEVCAPS

// Tipos
typedef long HRESULT;
#define SUCCEEDED(hr) (((HRESULT)(hr)) >= 0)

/**
 * Verifica se o dispositivo especificado pelo GUID global é um Joystick/Gamepad.
 * Se positivo, registra o índice 'deviceIndex' na bitmask global de dispositivos ativos.
 *
 * @param deviceIndex Índice do dispositivo (0-31) usado como bit na bitmask global.
 * @return 1 (TRUE) se for Joystick e sucesso, 0 (FALSE) caso contrário.
 */
uint32_t __cdecl CheckAndSetJoystickFlag(uint32_t deviceIndex)
{
    HRESULT hr;
    uint32_t deviceTypeLowBits = 0; // Correspondente a local_8 (recebe dwDevType ou similar)

    // 1. Chama IDirectInput8::GetDeviceCapabilities (vtable + 0x14)
    // Assinatura real: HRESULT GetDeviceCapabilities(LPCGUID, LPDIDEVCAPS)
    // O código passa 4 args: This, guid, deviceIndex, &outVar.
    // Inferência: Wrapper interno ou preenchimento direto de DWORD em local_8.
    hr = g_pDirectInput->lpVtbl->GetDeviceCapabilities(
                g_pDirectInput, 
                g_pTargetDeviceGUID, 
                deviceIndex,        // Possivelmente dwSize ou índice interno
                &deviceTypeLowBits  // Recebe dwDevType (ou struct mas só lê o primeiro DWORD)
             );

    // 2. Checa falha na chamada COM
    if (FAILED(hr)) {
        return 0; // hr & 0xffffff00 garante baixo byte 0
    }

    // 3. Extrai tipo do dispositivo (bits 0-1 do dwDevType)
    // DI8DEVTYPE: Keyboard=0x11, Mouse=0x12, Joystick=0x13.
    // Máscara 0x3 isola os 2 LSBs. Joystick (0x13) -> 3.
    uint32_t typeClass = deviceTypeLowBits & 3;

    // 4. Verifica se é Joystick (Tipo 3)
    if (typeClass == 3) 
    {
        // 5. Define flag no bitmask global: g_ActiveDeviceBitmask |= (1 << deviceIndex)
        // Protege shift com 0x1f (máx 31 bits)
        g_ActiveDeviceBitmask |= (1u << (deviceIndex & 0x1F));
        return 1; // Sucesso: É Joystick
    }

    // 6. Não é Joystick (ou erro não capturado no HRESULT)
    return 0; // hr & 0xffffff00 -> 0
}
```