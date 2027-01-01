# Relatório de Análise: `FUN_100a6bab`

## 1. Informações Gerais
*   **Endereço:** `0x100a6bab`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BB3D), sem parâmetros formais.
*   **Tipo de Retorno:** `int` / `bool` (0 ou 1).
*   **Nome Provável:** `CheckInputDeviceType` ou `IsJoystickConnected` **(inferência)**.
*   **Contexto:** Verifica se um dispositivo de entrada específico (provavelmente *Joystick/Gamepad*) está presente e ativo no sistema via DirectInput.

---

## 2. Parâmetros
*   **Nenhum parâmetro explícito.**
*   A função opera exclusivamente sobre estado global (ponteiro de função `DAT_101000e0`) e variáveis locais de pilha.

---

## 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `DAT_101000e0` | `HRESULT (__stdcall *)(void*)` | Ponteiro de função global (vtable/interface DirectInput). Provavelmente aponta para `IDirectInputDevice8::GetDeviceState` ou `IDirectInputDevice8::GetCapabilities` **(inferência)**. |
| `local_98` (Stack) | `BYTE[152]` / `DIDEVCAPS` | Buffer de 152 bytes (`0x98`) alocado na pilha. O primeiro DWORD (`local_98[0]`) é definido como `0x94` (tamanho da estrutura). Corresponde à estrutura `DIDEVCAPS` do DirectInput 8 **(inferência)**. |
| `local_88` (Offset `0x10` em `local_98`) | `DWORD` | Campo `dwDevType` da estrutura `DIDEVCAPS`. Indica o tipo principal do dispositivo. |

**Layout da Estrutura `DIDEVCAPS` (Parcial - Inferência baseada em offsets):**
```c
struct DIDEVCAPS {
    DWORD dwSize;        // Offset 0x00  -> local_98[0] (setado como 0x94)
    DWORD dwFlags;       // Offset 0x04
    DWORD dwDevType;     // Offset 0x08  -> local_88 (lido na comparação)
    DWORD dwAxes;        // Offset 0x0C
    DWORD dwButtons;     // Offset 0x10
    DWORD dwPOVs;        // Offset 0x14
    // ... resto da estrutura até 0x94 bytes
}
```
*Nota: O offset de `local_88` em relação a `local_98` é `0x10` (16 bytes), o que bate com `dwDevType` estar no offset `0x08` se houver padding ou se `dwSize`+`dwFlags`+`dwDevType` somarem 12 bytes e houver alinhamento, ou se `local_88` na verdade corresponde a `dwFlags`/`dwDevType` dependendo da versão do SDK. O valor `2` verificado corresponde a `DI8DEVTYPE_JOYSTICK` (valor padrão do DirectInput para Joystick).*

---

## 4. Chamadas Importantes

1.  **`(*DAT_101000e0)(local_98)`**
    *   Chamada indireta via ponteiro global.
    *   Passa o endereço do buffer `local_98` (preenchido com `dwSize = 0x94`).
    *   **Função Provável:** `IDirectInputDevice8::GetCapabilities` **(inferência)**.
    *   **Retorno:** `HRESULT` (0 = `DI_OK` / Sucesso; != 0 = Falha).

---

## 5. Passo a Passo (Lógica da Função)

1.  **Preparação do Buffer:** Aloca 152 bytes (`0x98`) na pilha (`local_98`). Define o primeiro DWORD (`dwSize`) como `0x94` (tamanho esperado da estrutura `DIDEVCAPS`). Isso é pré-requisito obrigatório para chamadas `GetCapabilities` do DirectInput.
2.  **Chamada de API:** Invoca a função apontada por `DAT_101000e0` passando o buffer.
3.  **Verificação de Sucesso:** Checa se o `HRESULT` retornado (`iVar1`) é **diferente de 0** (falha).
    *   *Correção Lógica:* No DirectInput, `SUCCEEDED(hr)` é `hr == 0` (`DI_OK`). O código faz `if (iVar1 != 0)`. Se a chamada falhou, pula para retorno `0`.
4.  **Verificação de Tipo:** Se a chamada succeeded (`iVar1 == 0`), lê o campo `dwDevType` (em `local_88`, offset `0x10` do buffer).
5.  **Comparação:** Verifica se `dwDevType == 2`.
    *   Constante `2` = `DI8DEVTYPE_JOYSTICK` **(inferência)**.
6.  **Retorno:**
    *   Se Sucesso **E** Tipo == Joystick -> Retorna `1` (True).
    *   Caso contrário -> Retorna `0` (False).

---

## 6. Pseudocódigo Limpo

```c
// Verifica se o dispositivo DirectInput associado é um Joystick (Gamepad)
// Retorna: 1 (Sim), 0 (Não ou Erro)
int CheckIfDeviceIsJoystick(void)
{
    // Estrutura DIDEVCAPS na pilha (tamanho 0x94 bytes)
    DIDEVCAPS caps = {0};
    HRESULT hr;

    // 1. Inicializa dwSize (obrigatório para GetCapabilities)
    caps.dwSize = sizeof(DIDEVCAPS); // 0x94

    // 2. Chama IDirectInputDevice8::GetCapabilities via ponteiro global
    // DAT_101000e0 -> Ponteiro para vtable method GetCapabilities
    hr = g_pDirectInputDevice_GetCapabilities(&caps);

    // 3. Checa falha na chamada (hr != 0 significa erro no DirectInput)
    if (hr != DI_OK) 
    {
        return 0; // Falha ao obter capacidades
    }

    // 4. Verifica o tipo principal do dispositivo (dwDevType)
    // Offset 0x10 no buffer local_98 corresponde a dwDevType
    // Valor 2 = DI8DEVTYPE_JOYSTICK
    if (caps.dwDevType == DI8DEVTYPE_JOYSTICK) 
    {
        return 1; // É um Joystick/Gamepad
    }

    return 0; // Outro tipo de dispositivo (Mouse, Teclado, etc.)
}
```

---

## 7. Observações Finais
*   A função assume que `DAT_101000e0` já foi inicializado corretamente (provavelmente durante `InitDirectInput` ou criação do device).
*   O uso de `local_88` pelo descompilador (Ghidra) sugere que a estrutura na pilha foi otimizada ou que `dwDevType` está no offset `0x10` relativo ao início do array `local_98` (o que alinha com `dwSize`(4) + `dwFlags`(4) + `dwDevType`(4) = offset `0xC`, mas Ghidra mostra `local_88` como `int` separado, provavelmente mapeando o offset `0x10` do frame stack). A lógica de comparação com `2` é forte indicativo de `DI8DEVTYPE_JOYSTICK`.
*   **Dependência:** Requer `dinput8.dll` e dispositivo DirectInput válido criado anteriormente.