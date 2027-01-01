# Relatório de Análise: `FUN_100e7ea3`

## 1. Informações Gerais
*   **Endereço:** `0x100E7EA3`
*   **Convenção de Chamada:** `__fastcall` (primeiro parâmetro em `ECX`/`param_1`)
*   **Nome Provável:** `CleanupDirectInput` / `ShutdownInputSystem` / `ReleaseInputDevices` (inferência)
*   **Retorno:** `int` (sempre retorna `1` indicando sucesso)

## 2. Parâmetros
| Registrador/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `void*` / `DWORD` | Ponteiro ou handle de contexto (provavelmente `HWND` ou `LPARAM` de configuração), passado para o método `Unacquire`/`SetCooperativeLevel` do DirectInput. |

## 3. Variáveis Locais
| Offset (EBP) | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `-0x8` | `local_8` | `DWORD` / `void*` | Cópia mutável de `param_1`. Modificada para `0xFFFFD8F0` se flag específica estiver ativa. |

## 4. Globais e Estruturas (Offsets Conhecidos)

| Endereço | Símbolo (Atribuído) | Tipo Provável | Descrição / Uso no Código |
| :--- | :--- | :--- | :--- |
| `0x1013DC98` | `g_dwInputFlags` / `DAT_1013dc98` | `DWORD` | Flags globais do sistema de entrada. Bit `0x20` (bit 5) verificado. |
| `0x10138B98` | `g_pKeyboardDevice` / `DAT_10138b98` | `IDirectInputDevice8*` | Ponteiro para dispositivo de teclado (ou genérico). Liberado via `FUN_100c6028`. |
| `0x10138B9C` | `g_pDirectInput` / `DAT_10138b9c` | `IDirectInput8*` | Ponteiro para interface principal do DirectInput (`IDirectInput8`). Métodos chamados via vtable. |
| `0x10103B28` | `GUID_SysKeyboard` / `DAT_10103b28` | `GUID*` | Provavelmente `GUID_SysKeyboard` (constante do DirectInput), passado em `CreateDevice`/`Unacquire` context. |

### Estrutura de VTable Implícita (COM `IDirectInput8` / `IDirectInputDevice8`)
*   **Offset `+0x8`**: `Release` (padrão COM `IUnknown::Release`, 3º método).
*   **Offset `+0x10`**: `CreateDevice` ou `EnumDevices` / `GetDeviceStatus` / `RunControlPanel` (5º método da vtable `IDirectInput8`).
    *   *Contexto:* Chamado com `GUID_SysKeyboard`, `dwFlags=5`, `hwnd=0`, `ppDevice=&local_8`, `pUnkOuter=0`. Assinatura compatível com `IDirectInput8::CreateDevice` (inferência forte).

## 4. Passo a Passo (Lógica da Função)

1.  **Inicialização Local:** Copia `param_1` para `local_8`.
2.  **Verificação de Flag (`g_dwInputFlags & 0x20`):**
    *   Se **verdadeiro** (bit 5 setado):
        *   Sobrescreve `local_8` com o valor constante `0xFFFFD8F0` (valor sentinela / handle especial / `DISCL_FOREGROUND | DISCL_NONEXCLUSIVE` combinado? `0xFFFFD8F0` não mapeia diretamente para flags padrão conhecidas, parece um cookie/handle interno específico do engine).
        *   Chama **VTable `g_pDirectInput` + 0x10** (`CreateDevice` inferido):
            *   `this` = `g_pDirectInput`
            *   `rguid` = `&GUID_SysKeyboard` (`0x10103B28`)
            *   `dwFlags` = `5`
            *   `hwnd` = `0`
            *   `ppDevice` = `&local_8` (endereço da variável local)
            *   `pUnkOuter` = `0` (NULL)
            *   *Nota:* Passar `&local_8` como `ppDevice` (saída) enquanto `local_8` já contém um valor de entrada (`0xFFFFD8F0`) sugere que a API espera um `IN/OUT` ou que o código está reutilizando a variável de forma atípica, ou `param_1`/`local_8` é na verdade a `HWND` da janela (mas `hwnd` é passado como 0). **Inferência:** `param_1` é a `HWND` principal; `local_8` vira ponteiro para receber o device; `0xFFFFD8F0` pode ser um placeholder ou flag de criação específica do wrapper.
3.  **Limpeza do Dispositivo Secundário (`g_pKeyboardDevice`):**
    *   Se `g_pKeyboardDevice != NULL`:
        *   Chama `FUN_100C6028(g_pKeyboardDevice)` (Wrapper de `Release`/`Unacquire`/Destruição do device).
    *   Zera `g_pKeyboardDevice`.
4.  **Liberação da Interface Principal (`g_pDirectInput`):**
    *   Se `g_pDirectInput != NULL`:
        *   Chama **VTable `g_pDirectInput` + 0x8** (`Release` padrão COM).
        *   Zera `g_pDirectInput`.
5.  **Retorno:** Retorna `1` (Sucesso).

## 5. Chamadas Importantes

| Endereço / Offset | Função / Método | Tipo | Argumentos Principais | Propósito |
| :--- | :--- | :--- | :--- | :--- |
| `FUN_100C6028` | `ReleaseInputDevice` / `CleanupDevice` | `cdecl` / `fastcall` | `g_pKeyboardDevice` | Libera dispositivo de entrada específico (teclado/mouse). |
| `VTable[0x10]` | `IDirectInput8::CreateDevice` (inferido) | `stdcall` (COM) | `this, &GUID_SysKeyboard, 5, 0, &local_8, 0` | Cria dispositivo de teclado do sistema (se flag ativa). Estranho estar no *cleanup*. |
| `VTable[0x8]` | `IDirectInput8::Release` | `stdcall` (COM) | `this` | Decrementa contagem de referência da interface principal DirectInput. |

## 6. Pseudocódigo Limpo (C Style)

```c
// Flags globais do sistema de entrada
extern DWORD g_dwInputFlags;          // 0x1013DC98
// Dispositivo de teclado (ou mouse) criado anteriormente
extern IDirectInputDevice8* g_pKeyboardDevice; // 0x10138B98
// Interface principal do DirectInput 8
extern IDirectInput8* g_pDirectInput;           // 0x10138B9C
// GUID do teclado do sistema (constante DI)
extern const GUID GUID_SysKeyboard;             // 0x10103B28

// Wrapper interno para liberar device específico (Unacquire + Release)
void __cdecl ReleaseInputDeviceWrapper(IDirectInputDevice8* pDevice); // FUN_100C6028

int __fastcall CleanupDirectInput(HWND hWnd) // param_1 = hWnd (inferência)
{
    void* pDeviceOut = hWnd; // local_8 inicia com param_1 (HWND?)

    // Bloco condicional: Recria device se flag 0x20 estiver ativa? (Inferência: Flag "RecreateOnFocusLoss" ou similar)
    if (g_dwInputFlags & 0x20) 
    {
        // Valor mágico 0xFFFFD8F0 passado como parâmetro 'ppDevice' (IN/OUT?) ou contexto.
        // 0xFFFFD8F0 = -10256 (signed). Não é flag padrão DI (DISCL_*). 
        pDeviceOut = (void*)0xFFFFD8F0; 

        // Chama IDirectInput8::CreateDevice (Offset VTable +0x10)
        // Assinatura: HRESULT CreateDevice(REFGUID rguid, LPDIRECTINPUTDEVICE8* lplpDirectInputDevice, LPUNKNOWN pUnkOuter)
        // A chamada passa 6 args: this, rguid, 5, 0, &pDeviceOut, 0.
        // Inferência: Engine usa wrapper ou versão estendida (ex: IDirectInput8W/CreateDeviceEx) ou calling convention __fastcall com args extras.
        g_pDirectInput->lpVtbl->CreateDevice( // Offset +0x10
            g_pDirectInput, 
            &GUID_SysKeyboard, 
            5,              // dwFlags (inesperado na API padrão)
            0,              // hwnd (inesperado)
            &pDeviceOut,    // ppDevice (saída)
            0               // pUnkOuter
        );
        // Nota: O device criado em 'pDeviceOut' (variável local) NÃO é salvo em global nem liberado aqui. 
        // Possível vazamento ou lógica de "teste de criação" / "reset forçado".
    }

    // 1. Libera dispositivo de teclado/mouse anexado anteriormente
    if (g_pKeyboardDevice != NULL)
    {
        ReleaseInputDeviceWrapper(g_pKeyboardDevice); // FUN_100C6028
        g_pKeyboardDevice = NULL;
    }

    // 2. Libera interface principal do DirectInput (COM Release)
    if (g_pDirectInput != NULL)
    {
        g_pDirectInput->lpVtbl->Release(g_pDirectInput); // Offset +0x8 (IUnknown::Release)
        g_pDirectInput = NULL;
    }

    return 1; // Sucesso
}
```

## 7. Observações e Inferências Críticas

1.  **Lógica Invertida no Cleanup:** A chamada para `CreateDevice` (offset `+0x10`) dentro de uma função de *limpeza* (`Cleanup`/`Shutdown`) é altamente atípica.
    *   *Hipótese 1:* A flag `0x20` indica "Dispositivo Perdido" (`DIERR_INPUTLOST`/`DIERR_NOTACQUIRED`) e a função tenta **recriar** o device antes de sair? Mas o device criado é perdido (variável local).
    *   *Hipótese 2:* A flag `0x20` controla um estado "Input Ativo". Se ativo ao fechar, força uma re-inicialização interna do subsistema DirectInput para garantir estado limpo no próximo `Init`.
    *   *Hipótese 3:* `FUN_100e7ea3` não é *Shutdown* geral, mas sim `ResetInputSystem` ou `HandleFocusChange`.
2.  **Assinatura `CreateDevice` Estranha:** A API padrão `IDirectInput8::CreateDevice` recebe 3 parâmetros (`this, rguid, ppDevice, pUnkOuter`). A chamada observada passa 6 (`this, rguid, 5, 0, &local_8, 0`).
    *   Isso sugere **`IDirectInput8::CreateDeviceEx`** (recebe `DIDEVICEINSTANCE`/`DICREATEDEVICEEX` struct) ou um **Wrapper Interno** (`FUN_100xxxx`) que foi inlined ou chamado via vtable customizada do engine (Blitz3D costuma ter wrappers).
    *   O `5` e o `0` (3º e 4º args) podem ser `dwFlags` e `hwnd` de um wrapper `CreateDeviceEx(hwnd, flags, ...)`.
3.  **`0xFFFFD8F0`:** Valor passado como `ppDevice` (argumento de saída). Na API COM, `ppDevice` é `OUT`. Passar um valor não-NULL pré-definido como buffer de saída é inválido, a menos que a função trate como `IN/OUT` (ex: reutilizar objeto) ou `local_8` não seja `ppDevice` mas sim um parâmetro de contexto (`LPVOID pvRef`).
4.  **`FUN_100C6028`:** Provavelmente faz `IDirectInputDevice8::Unacquire()` seguido de `Release()`.
5.  **Retorno `1`:** Estilo Blitz3D/BlitzPlus (True = 1).