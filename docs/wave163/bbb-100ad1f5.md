# Relatório de Análise: `FUN_100ad1f5`

## 1. Informações Gerais
*   **Endereço:** `0x100ad1f5`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB3D para funções de script/engine)
*   **Nome Provável:** `InputDevice_CheckButtonPressed` ou `Joystick_GetButtonState` (inferência)
*   **Retorno:** `uint` (Booleano/Status: 1 para sucesso/pressionado, 0 para falha/não pressionado)

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `int`) | `buttonIndex` | Índice do botão a ser verificado (0-31). Usado como máscara de bit e passado para a API. |

## 3. Globais e Estruturas (Offsets Conhecidos)

| Endereço | Tipo | Nome Sugerido | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `DAT_1011e394` | `void**` (vtable) | `g_pDirectInputDevice` | Ponteiro para interface **IDirectInputDevice8** (ou similar). O primeiro DWORD aponta para a vtable. |
| `DAT_100d3960` | `GUID*` / `DWORD` | `GUID_Button` / `DIDFT_BUTTON` | Parâmetro constante passado para `GetObjectInfo`. Provavelmente um GUID de tipo de objeto (ex: `GUID_Button`) ou um DWORD `DIDFT_BUTTON` (0x800000). |
| `DAT_1011e79c` | `uint` (DWORD) | `g_InputButtonStateMask` | Bitmask global armazenando o estado atual dos botões (1 bit por botão). |

### Offsets da VTable (`DAT_1011e394`)
| Offset | Função COM | Descrição |
| :--- | :--- | :--- |
| `+0x14` | `GetObjectInfo` | **5º método** da vtable (índice 5). `HRESULT GetObjectInfo(LPDIDEVICEOBJECTINSTANCE, DWORD, DWORD)`. |

## 4. Chamadas Importantes
1.  **`IDirectInputDevice8::GetObjectInfo`** (via `*(code **)(*DAT_1011e394 + 0x14)`)
    *   **Objetivo:** Obter informações sobre um objeto (botão) específico do dispositivo.
    *   **Argumentos:**
        1.  `this` (`DAT_1011e394`)
        2.  `pdidoi` (`&DAT_100d3960`) - Ponteiro para estrutura `DIDEVICEOBJECTINSTANCE` (ou similar) para receber dados / ou GUID de filtro.
        3.  `dwObj` (`param_1` / `buttonIndex`) - Índice do objeto.
        4.  `dwHow` (`&local_8`) - Flag `DIPH_BYOFFSET` (geralmente 0) ou similar; aqui recebe flags de retorno em `local_8`.

## 5. Passo a Passo (Lógica da Função)

1.  **Inicialização:** Zera variável local `local_8` (receberá flags do objeto).
2.  **Chamada COM:** Invoca `GetObjectInfo` no dispositivo DirectInput (`DAT_1011e394`), passando o índice do botão (`param_1`) e o endereço de `local_8` para receber flags (`dwHow`).
3.  **Verificação de Sucesso (HRESULT):** Checa se o retorno `uVar1` (HRESULT) é `>= 0` (`SUCCEEDED`).
4.  **Verificação de Tipo (Inferência):** Se sucesso, extrai os 2 bits menos significativos de `local_8` (`local_8 & 3`).
    *   Compara se o resultado é **exatamente 3** (`0x03`).
    *   *Nota:* `DIDOI_FFACTUATOR` (0x01) | `DIDOI_POLLED` (0x02) = 0x03? Ou verificação de flags específicas de tipo de objeto (Button). O código checa `(char)uVar1 == '\x03'`.
5.  **Atualização de Estado Global:** Se o tipo for válido (== 3):
    *   Calcula máscara de bit: `1 << (param_1 & 0x1f)`.
    *   Faz `OR` bit a bit em `DAT_1011e79c` (`g_InputButtonStateMask`), marcando o botão como "ativo/pressionado/detectado".
    *   Retorna **1** (Sucesso/Verdadeiro).
6.  **Falha:** Se `GetObjectInfo` falhou ou o tipo não era 3:
    *   Retorna `uVar1 & 0xffffff00` (Zera o byte menos significativo do HRESULT, efetivamente retornando 0 para códigos de erro padrão como `0x800xxxxx`, ou o código de erro alto).

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef struct IDirectInputDevice8Vtbl IDirectInputDevice8Vtbl;
typedef struct IDirectInputDevice8 { IDirectInputDevice8Vtbl* lpVtbl; } IDirectInputDevice8;

// Globais (Endereços reais mantidos)
extern IDirectInputDevice8* g_pDirectInputDevice;        // DAT_1011e394
extern void*                g_pButtonObjectInfoParam;    // DAT_100d3960 (Provavelmente LPDIDEVICEOBJECTINSTANCE ou GUID*)
extern uint32_t             g_InputButtonStateMask;      // DAT_1011e79c

// Assinatura da vtable offset 0x14 (GetObjectInfo)
typedef HRESULT (__stdcall *GetObjectInfo_t)(IDirectInputDevice8* This, void* pdidoi, DWORD dwObj, DWORD* pdwHow);

uint32_t InputDevice_CheckButtonPressed(int buttonIndex)
{
    HRESULT hr;
    DWORD   dwFlags = 0; // local_8

    // 1. Chama GetObjectInfo (VTable + 0x14)
    //    g_pButtonObjectInfoParam parece ser passado como buffer de saída (pdidoi) 
    //    ou como GUID de filtro. dwHow (pdwHow) recebe flags em dwFlags.
    GetObjectInfo_t pfnGetObjectInfo = (GetObjectInfo_t)g_pDirectInputDevice->lpVtbl[5]; // Offset 0x14 / 5
    hr = pfnGetObjectInfo(g_pDirectInputDevice, g_pButtonObjectInfoParam, buttonIndex, &dwFlags);

    // 2. Verifica se a chamada COM succeeded
    if (SUCCEEDED(hr)) 
    {
        // 3. Verifica flags do objeto (Inferência: dwFlags & 3 == 3)
        //    Possivelmente checa se é um botão válido (DIDOI_FFACTUATOR | DIDOI_POLLED) ou similar.
        if ((dwFlags & 0x3) == 0x3) 
        {
            // 4. Atualiza bitmask global de estado dos botões
            //    Garante índice 0-31 via & 0x1F
            g_InputButtonStateMask |= (1u << (buttonIndex & 0x1F));
            return 1; // TRUE: Botão existe/pressionado/detectado
        }
    }

    // 5. Falha: Retorna HRESULT com byte baixo zerado (geralmente 0)
    return hr & 0xFFFFFF00;
}
```

## 7. Observações Finais
*   A função parece fazer **duas coisas**: validar se o índice `buttonIndex` corresponde a um objeto do tipo "Botão" (flags `== 3`) no dispositivo DirectInput, e **cachear** esse estado na bitmask global `g_InputButtonStateMask`.
*   O uso de `param_1` tanto como índice (`dwObj`) quanto como posição de bit na máscara global implica que o mapeamento 1-para-1 entre índice do DirectInput e bit da engine é assumido.
*   O retorno `hr & 0xFFFFFF00` é uma forma idiomática de retornar "Falha (0)" para a maioria dos `HRESULT` de erro (que têm o bit 31 setado), mas preservaria códigos de sucesso diferentes de `S_OK` (ex: `S_FALSE` = 1) no byte alto, embora o `if` anterior já trate `SUCCEEDED`.