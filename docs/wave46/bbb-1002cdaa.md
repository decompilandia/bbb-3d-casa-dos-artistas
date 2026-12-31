# Relatório de decompilação — `FUN_1002cdaa`

## Nome provável
`Mouse_Create` / `CreateMouseDevice` (inferência): fábrica que cria o dispositivo DirectInput do mouse e o objeto mouse associado.

## Assinatura inferida
Ghidra declara `undefined4 *FUN_1002cdaa(void)`, mas a função usa um argumento em `[EBP+8]`. Assinatura provável:

```c
Mouse* CreateMouse(Input* input);
```

(inferência)

## Parâmetros
- `input` (`[EBP+8]`): ponteiro para estrutura de entrada.
  - `input[1]` (`puVar1[1]`): ponteiro para `IDirectInput8` (inferência).
  - `*input` (`*puVar1`): ponteiro para estrutura cujo primeiro `dword` é usado como handle de janela em `SetCooperativeLevel` (inferência).

## Retorno
- Ponteiro para objeto mouse de `0x618` bytes em sucesso.
- `NULL` em qualquer falha de criação/configuração.

## Passo a passo
1. Executa `FUN_1007622c()` (configuração de frame/SEH, inferência).
2. Obtém `input = *(EBP+8)`.
3. Chama `IDirectInput8::CreateDeviceEx` (vtable `+0x24`) com:
   - `this = input[1]`
   - GUID em `DAT_100d34c0` (provável `GUID_SysMouse`, inferência)
   - IID em `DAT_100d3560` (provável `IID_IDirectInputDevice8`, inferência)
   - saída do dispositivo em `[EBP+8]`
   - último parâmetro `0`
4. Se falhar, registra erro via `FUN_1001feb9(s_mouse__CreateDeviceEx_failed_...)`.
5. Se sucesso, chama `IDirectInputDevice8::SetCooperativeLevel` (vtable `+0x34`) com:
   - dispositivo de `[EBP+8]`
   - handle de janela `*(undefined4 *)*input`
   - nível `5`
6. Se falhar, registra `s_mouse__SetCooperativeLevel_faile_...`.
7. Se sucesso, chama `IDirectInputDevice8::SetDataFormat` (vtable `+0x2c`) com:
   - dispositivo de `[EBP+8]`
   - formato em `DAT_100d36f8` (inferência: estrutura de formato de dados do mouse)
8. Se falhar, registra `s_mouse__SetDataFormat_failed_...`.
9. Em falha de `SetCooperativeLevel` ou `SetDataFormat`, libera o dispositivo via vtable `+0x08` (`Release`).
10. Em sucesso, aloca `0x618` bytes com `operator_new`.
11. Se alocação válida:
    - chama `FUN_1002d8ea()` (provável construtor base, com `ECX = objeto`, inferência)
    - define byte em offset `0x60C` (`puVar4[0x183]`) como `0`
    - define offset `0x614` (`puVar4[0x185]`) como ponteiro do dispositivo DirectInput
    - define offset `0x610` (`puVar4[0x184]`) como `input`
    - define offset `0x000` (`*puVar4`) como vtable `PTR_FUN_100d15e4`
12. Restaura `ExceptionList` e retorna o objeto ou `NULL`.

## Globais / estruturas relevantes
- `DAT_100d34c0`: GUID usado em `CreateDeviceEx` (inferência: `GUID_SysMouse`).
- `DAT_100d3560`: IID usado em `CreateDeviceEx` (inferência: `IID_IDirectInputDevice8`).
- `DAT_100d36f8`: estrutura de formato de dados passada a `SetDataFormat`.
- `PTR_FUN_100d15e4`: vtable da classe mouse.
- Objeto mouse, tamanho `0x618`:
  - `+0x000`: vtable
  - `+0x60C`: byte de estado/flag inicializado com `0`
  - `+0x610`: ponteiro para `input`
  - `+0x614`: ponteiro para `IDirectInputDevice8`
- Estrutura de entrada (`input`):
  - `+0x00`: ponteiro para estrutura cujo `+0x00` é handle de janela (inferência)
  - `+0x04`: ponteiro para `IDirectInput8` (inferência)

## Chamadas importantes
- `FUN_1007622c()`: setup de frame/SEH (inferência).
- `IDirectInput8::CreateDeviceEx` via vtable `+0x24`.
- `IDirectInputDevice8::SetCooperativeLevel` via vtable `+0x34`.
- `IDirectInputDevice8::SetDataFormat` via vtable `+0x2c`.
- `IDirectInputDevice8::Release` via vtable `+0x08`.
- `FUN_1001feb9(...)`: log de erro.
- `operator_new(0x618)`: alocação do objeto mouse.
- `FUN_1002d8ea()`: provável construtor base (inferência).

## Pseudocódigo limpo

```c
Mouse* CreateMouse(Input* input)
{
    // FUN_1007622c(): setup de frame/SEH (inferência)

    IDirectInput8* di = input->directInput;          // input[1]
    IDirectInputDevice8* device = NULL;

    HRESULT hr = di->CreateDeviceEx(
        &DAT_100d34c0,   // GUID (inferência)
        &DAT_100d3560,   // IID (inferência)
        &device,
        NULL
    );

    if (FAILED(hr)) {
        LogError(s_mouse__CreateDeviceEx_failed_...);
        return NULL;
    }

    hr = device->SetCooperativeLevel(
        *(HWND*)*input,  // handle de janela (inferência)
        5
    );

    if (FAILED(hr)) {
        LogError(s_mouse__SetCooperativeLevel_faile_...);
        device->Release();
        return NULL;
    }

    hr = device->SetDataFormat(&DAT_100d36f8);

    if (FAILED(hr)) {
        LogError(s_mouse__SetDataFormat_failed_...);
        device->Release();
        return NULL;
    }

    Mouse* mouse = (Mouse*)operator_new(sizeof(Mouse)); // 0x618

    if (mouse != NULL) {
        BaseConstructor(mouse); // FUN_1002d8ea, inferência

        mouse->flag_60C = 0;
        mouse->device = device;      // +0x614
        mouse->input = input;        // +0x610
        mouse->vtable = &PTR_FUN_100d15e4;
    }

    return mouse;
}
```