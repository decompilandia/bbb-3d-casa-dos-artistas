# Relatório de Análise: `FUN_1006c6fb`

## 1. Informações Gerais
*   **Endereço:** `0x1006C6FB`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BBB3D), sem parâmetros explícitos na assinatura.
*   **Tipo de Retorno:** `undefined8` (provavelmente `int64` ou par de `int32`/`float` retornados em `EDX:EAX`).
*   **Nome Provável:** `RenderFrame_UpdateDebugOrUIState` (inferência) / `ProcessMainLoopCallback` (inferência).
*   **Contexto:** Função chamada possivelmente no loop principal de renderização ou atualização, manipulando um objeto/estrutura global (`DAT_1012f938`) e verificando um flag de estado (`DAT_1012f934`).

---

## 2. Parâmetros
*   **Nenhum parâmetro explícito** detectado na assinatura (`void`).
*   **Entradas Implícitas (Globais):**
    *   `DAT_1012f938`: Ponteiro para estrutura/objeto principal (provavelmente `TObject` ou `TMesh`/`TPivot` do Blitz3D).
    *   `DAT_1012f934`: Flag inteiro (estado/condição).
    *   `DAT_100d113c`: Ponteiro de função (Callback/Hook "Pre").
    *   `DAT_100d1138`: Ponteiro de função (Callback/Hook "Main").
    *   `DAT_100fe7f8`, `DAT_100fe7e8`: Variáveis globais de estado (possivelmente coordenadas, tempo, ou handles de recurso).

---

## 3. Globais e Estruturas (Offsets)

| Endereço | Nome Simbólico | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x1012F938` | `g_pMainObject` / `g_RenderContext` | `void*` / `TObject*` | Objeto central passado para os callbacks. Offset `+0x0` (próprio endereço). |
| `0x1012F934` | `g_GameStateFlag` / `g_bSpecialMode` | `int32_t` | Flag de controle. Se `0`, executa caminho simples; se não-zero, executa lógica extra (Função `0x13`). |
| `0x100D113C` | `g_pfnPreCallback` | `void (*)(void*)` | Função chamada no início (setup/pre-render). |
| `0x100D1138` | `g_pfnMainCallback` | `void (*)(void*)` | Função principal chamada sempre (render/update). |
| `0x100FE7F8` | `g_GlobalVal_High` / `g_ReturnVal1` | `uint32_t` / `float` | Valor lido para compor retorno (High 32 bits). |
| `0x100FE7E8` | `g_GlobalVal_Low` / `g_ReturnVal2` | `uint32_t` / `float` | Valor lido para compor retorno (Low 32 bits). |
| `0x1007AC83` | `FUN_1007ac83` | `void (*)(int)` | Função de sistema (Blitz3D Runtime): `SetRenderState` / `EnableEntity` / `SetBuffer` (inferência). Arg `0x13` (19 dec). |
| `0x1007ACE4` | `FUN_1007ace4` | `void (*)(int)` | Função de sistema (Blitz3D Runtime): `ClearRenderState` / `DisableEntity` / `RestoreBuffer` (inferência). Arg `0x13`. |

---

## 4. Chamadas Importantes

1.  **`(*DAT_100d113c)(&DAT_1012f938)`** (Início)
    *   Callback de "Pré-processamento". Passa o endereço do objeto global.
2.  **`(*DAT_100d1138)(&DAT_1012f938)`** (Comum aos dois ramos)
    *   Callback Principal ("Main Loop"). Executado **sempre**.
3.  **`FUN_1007ac83(0x13)`** (Ramo `ELSE` / Flag != 0)
    *   Ativa estado/modulo `19` (0x13). Ex: Habilita Debug UI, Wireframe, ou Buffer especial.
4.  **`FUN_1007ace4(0x13)`** (Ramo `ELSE` / Flag != 0)
    *   Desativa estado/modulo `19`. Limpeza pós-render do estado especial.
5.  **Leitura de `DAT_100fe7f8` e `DAT_100fe7e8`**
    *   Captura valores globais para retorno (provavelmente status/coordenadas/handles atualizados pelos callbacks).

---

## 5. Passo a Passo (Lógica)

1.  **Pré-Callback:** Executa `g_pfnPreCallback(&g_pMainObject)`.
2.  **Captura Estado Inicial:** Lê `g_GlobalVal_High` e `g_GlobalVal_Low` para `uVar1`, `uVar2` (valores de retorno padrão).
3.  **Verificação de Flag:** Testa `g_GameStateFlag` (`DAT_1012f934`).
4.  **Caminho Comum (Sempre):** Executa `g_pfnMainCallback(&g_pMainObject)`.
5.  **Ramo Condicional (Flag != 0):**
    *   Ativa modo especial `0x13` via `FUN_1007ac83`.
    *   **Re-lê Globais:** Atualiza `uVar1`, `uVar2` com valores atuais de `DAT_100fe7f8`/`DAT_100fe7e8` (os callbacks ou a ativação `0x13` podem ter modificado).
    *   Desativa modo especial `0x13` via `FUN_1007ace4`.
6.  **Retorno:** Retorna par `uVar1:uVar2` (64 bits em `EDX:EAX`).

---

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef void (*CallbackFn)(void* pObject);
typedef int64_t (*SystemFn)(int mode); // Assinatura genérica para 0x1007ac83/ace4

// Globais (Endereços reais mantidos)
extern CallbackFn      g_pfnPreCallback;      // 0x100D113C
extern CallbackFn      g_pfnMainCallback;     // 0x100D1138
extern void*           g_pMainObject;         // 0x1012F938
extern int32_t         g_GameStateFlag;       // 0x1012F934
extern uint32_t        g_GlobalVal_High;      // 0x100FE7F8
extern uint32_t        g_GlobalVal_Low;       // 0x100FE7E8
extern SystemFn        Sys_EnableMode;        // 0x1007AC83 (inferência)
extern SystemFn        Sys_DisableMode;       // 0x1007ACE4 (inferência)

/**
 * Processa um frame/tick do loop principal.
 * Executa callbacks de pré e principal, com bloco condicional para modo especial (0x13).
 * 
 * @return int64_t Par de valores (High:Low) lidos de globais de estado (0x100FE7F8, 0x100FE7E8).
 */
int64_t MainLoop_ProcessFrame(void)
{
    uint32_t retHigh, retLow;

    // 1. Pré-processamento (Setup de câmera, inputs, etc.)
    if (g_pfnPreCallback != NULL) {
        g_pfnPreCallback(&g_pMainObject);
    }

    // 2. Captura valores de retorno padrão/atuais
    retHigh = g_GlobalVal_High;
    retLow  = g_GlobalVal_Low;

    // 3. Callback Principal (Render/Logic) - SEMPRE EXECUTADO
    if (g_pfnMainCallback != NULL) {
        g_pfnMainCallback(&g_pMainObject);
    }

    // 4. Bloco Condicional: Modo Especial (Flag != 0)
    if (g_GameStateFlag != 0) 
    {
        // Ativa recurso/modo 0x13 (19 decimal) - Ex: Debug Draw, UI Layer, Render Target
        Sys_EnableMode(0x13);

        // Atualiza valores de retorno APÓS ativação/callbacks internos possíveis
        retHigh = g_GlobalVal_High;
        retLow  = g_GlobalVal_Low;

        // Desativa recurso/modo 0x13
        Sys_DisableMode(0x13);
    }

    // 5. Retorna par de 32 bits combinado em 64 bits (EDX:EAX)
    return ((int64_t)retHigh << 32) | (uint64_t)retLow;
}
```

---

## 7. Observações e Inferências Finais

*   **(inferência)** O parâmetro `0x13` (19) sugere um índice de *Render State*, *Texture Stage*, *Entity Type* ou *Buffer ID* específico do engine Blitz3D/BBB3D.
*   **(inferência)** A re-leitura de `DAT_100fe7f8`/`DAT_100fe7e8` dentro do `else` implica que `Sys_EnableMode(0x13)` ou o `MainCallback` (se chamado novamente internamente, embora não pareça) modificam esses globais como saída.
*   **(inferência)** `DAT_1012f938` é passado por referência (`&`) para os callbacks, sugerindo que os callbacks podem modificar o ponteiro do objeto principal ou que a estrutura é grande e passada via ponteiro para mutação.
*   **(inferência)** A função não verifica `NULL` nos ponteiros de função globais (`DAT_100d113c`, `DAT_100d1138`) no assembly bruto, mas é prática segura assumir que a engine os inicializa.
*   **Padrão Blitz3D:** Essa estrutura lembra o loop `RenderWorld` / `UpdateWorld` onde hooks de usuário (callbacks) são permitidos, com um bloco extra para renderização de UI/Debug (o modo `0x13`).