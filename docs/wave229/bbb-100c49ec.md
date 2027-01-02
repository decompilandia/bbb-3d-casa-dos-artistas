# Relatório de Análise: `FUN_100c49ec`

## 1. Informações Gerais
*   **Endereço:** `0x100c49ec`
*   **Convenção de Chamada:** `cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador)
*   **Nome Provável:** `InicializarCenaJogo` ou `ConfigurarAmbientePrincipal` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
| Registro/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `int` | `param_1` | Provavelmente ponteiro para contexto do dispositivo gráfico / instância do motor (inferência). |
| `[esp+8]` | `int` | `param_2` | Provavelmente ponteiro para estrutura de cena / mundo 3D / câmera (inferência). |

> **Nota:** A função valida se ambos são não-nulos antes de prosseguir.

## 3. Globais e Estruturas (Offsets Conhecidos)
A função acessa uma sequência de 8 globais contíguos (provavelmente uma struct de configuração de renderização/iluminação) iniciando em `_DAT_100d4508`.

| Símbolo Ghidra | Endereço | Offset Relativo | Tipo Provável | Uso |
| :--- | :--- | :--- | :--- | :--- |
| `_DAT_100d4508` | `0x100d4508` | `+0x00` | `int`/`float` | Passado como 3º arg para `FUN_100c4347` |
| `_DAT_100d4510` | `0x100d4510` | `+0x08` | `int`/`float` | Passado como 4º arg para `FUN_100c4347` |
| `_DAT_100d4518` | `0x100d4518` | `+0x10` | `int`/`float` | Passado como 5º arg para `FUN_100c4347` |
| `_DAT_100d4520` | `0x100d4520` | `+0x18` | `int`/`float` | Passado como 6º arg para `FUN_100c4347` |
| `_DAT_100d4528` | `0x100d4528` | `+0x20` | `int`/`float` | Passado como 7º arg para `FUN_100c4347` |
| `_DAT_100d4530` | `0x100d4530` | `+0x28` | `int`/`float` | Passado como 8º arg para `FUN_100c4347` |
| `_DAT_100d4538` | `0x100d4538` | `+0x30` | `int`/`float` | Passado como 9º arg para `FUN_100c4347` |
| `_DAT_100d4540` | `0x100d4540` | `+0x38` | `int`/`float` | Passado como 10º arg para `FUN_100c4347` |
| `_DAT_100d4548` | `0x100d4548` | `+0x40` | `int`/`float` | Passado como 3º arg para `FUN_100c4515` |

> **Aviso:** Ghidra indica `_DAT_100d4548` sobrepõe símbolos menores no mesmo endereço.

## 4. Chamadas Importantes (Resumo)
| Endereço | Nome Ghidra | Assinatura Inferida | Propósito Provável |
| :--- | :--- | :--- | :--- |
| `0x100c49d1` | `FUN_100c49d1` | `void()` | Limpeza/Reset de estado global antes da configuração (inferência). |
| `0x100c4515` | `FUN_100c4515` | `void(int ctx, int scene, int config)` | Configura parâmetros base de renderização/câmera usando global `_DAT_100d4548`. |
| `0x100c4566` | `FUN_100c4566` | `void()` | Ativa estado de renderização / Inicia frame / Seta matriz identidade (inferência). |
| `0x100c444f` | `FUN_100c444f` | `void(int, int, int, int, int, int, int, int, int, int, int, long long)` | **Configuração pesada de Viewport/Projeção/Clipping.** Recebe 12 argumentos (constantes mágicas visíveis). |
| `0x100c4347` | `FUN_100c4347` | `void(int, int, ... 8 globais ...)` | Aplica configurações de **Iluminação / Neblina (Fog) / Material / Ambiente** lidas do bloco de globais `0x100d4508`. |

## 5. Passo a Passo (Análise Lógica)
1.  **Validação de Entrada:** Verifica se `param_1` e `param_2` são não-nulos. Se algum for 0, aborta silenciosamente.
2.  **Reset Inicial:** Chama `FUN_100c49d1` para limpar estado anterior (buffers, matrizes, flags).
3.  **Configuração Base:** Chama `FUN_100c4515(param_1, param_2, _DAT_100d4548)`. Passa contexto, cena e um valor de configuração global (possivelmente FOV, Aspect Ratio ou Flag de modo de vídeo).
4.  **Preparação de Argumentos Compostos:**
    *   Constrói um `long long` (`uVar2`) combinando a constante `0xB18F` (45711 decimal) no *high dword* e `param_2` no *low dword*. (inferência: ID de textura/shader + ponteiro, ou fixed-point).
    *   Copia `param_1` para `iVar1` (preservação de registrador para chamada seguinte).
5.  **Setup de Pipeline Gráfico:** Chama `FUN_100c4566` (sem args). Provavelmente seta estados padrão do device (Z-buffer, Culling, Lighting ON).
6.  **Configuração de Viewport/Projeção (Chamada Crítica):** Chama `FUN_100c444f` com **12 argumentos**:
    *   `param_1`, `param_2`: Contexto e Cena.
    *   `0x7a26` (31270), `0x8084` (32900): Provavelmente **Largura/Altura do Viewport** ou coordenadas de clipping (inferência: valores grandes sugerem coordenadas de mundo ou fixed-point 16.16, não pixels de tela padrão 640x480).
    *   `64000`, `33000`, `30000`, `60000`, `15000`, `6000`: Provavelmente **Planos de Clipping (Near/Far), FOV, Range de Neblina, Distâncias de LOD** em fixed-point (ex: 6.0000, 3.3000).
    *   `iVar1` (`param_1`): Contexto novamente.
    *   `uVar2`: O `long long` composto (`0xB18F` + `param_2`).
7.  **Aplicação de Ambiente/Iluminação:** Chama `FUN_100c4347` passando `param_1`, `param_2` e os **8 globais sequenciais** (`_DAT_100d4508` a `_DAT_100d4540`). Provavelmente seta: Cor Ambiente, Cor Difusa, Cor Especular, Posição Luz, Direção, Atenuação, Densidade Neblina, Cor Neblina.

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Struct inferida para o bloco de globais 0x100d4508 - 0x100d4540
typedef struct {
    int field_00; // _DAT_100d4508
    int field_08; // _DAT_100d4510
    int field_10; // _DAT_100d4518
    int field_18; // _DAT_100d4520
    int field_20; // _DAT_100d4528
    int field_28; // _DAT_100d4530
    int field_30; // _DAT_100d4538
    int field_38; // _DAT_100d4540
} RenderConfig_t; // (inferência)

// Global singleton (inferência)
extern RenderConfig_t g_RenderConfig; // @ 0x100d4508
extern int g_GlobalConfigValue;       // @ 0x100d4548 (_DAT_100d4548)

void InicializarCenaJogo(int pDeviceContext, int pSceneContext)
{
    // 1. Validação de Ponteiros
    if (pDeviceContext == 0 || pSceneContext == 0) {
        return;
    }

    // 2. Reset de Estado Interno do Motor
    ResetEngineState(); // FUN_100c49d1

    // 3. Configuração Inicial de Câmera/Modo de Vídeo
    SetupBaseRenderParams(pDeviceContext, pSceneContext, g_GlobalConfigValue); // FUN_100c4515

    // 4. Prepara argumento composto (High Word: Magic/Flag 0xB18F, Low Word: Scene Context)
    //    Provavelmente usado para identificar a "Camera Principal" ou "Pass 0" no renderer.
    long long compositeArg = ((long long)0xB18F << 32) | (unsigned int)pSceneContext;

    // 5. Ativa Pipeline / Estados Default (ZWrite, CullMode, etc)
    EnableDefaultRenderStates(); // FUN_100c4566

    // 6. Configuração Detalhada de Viewport, Projeção e Clipping
    //    Constantes sugerem Fixed-Point (ex: 64000 == 6.4000) ou Unidades de Mundo Grandes.
    ConfigureViewportProjection(
        pDeviceContext,           // Arg 1: Device
        pSceneContext,            // Arg 2: Scene/Camera
        0x7A26,                   // Arg 3: Viewport X / Left Clip   (31270)
        0x8084,                   // Arg 4: Viewport Y / Top Clip    (32900)
        64000,                    // Arg 5: Near Plane / Width  (6.4000)
        33000,                    // Arg 6: Far Plane  / Height (3.3000)
        30000,                    // Arg 7: FOV X / Fog Start   (3.0000)
        60000,                    // Arg 8: FOV Y / Fog End     (6.0000)
        15000,                    // Arg 9: LOD Dist 1 / Near Clip Z (1.5000)
        6000,                     // Arg 10: LOD Dist 2 / Far Clip Z  (0.6000)
        pDeviceContext,           // Arg 11: Device Context (repassado)
        compositeArg              // Arg 12: Composite ID (Magic | ScenePtr)
    ); // FUN_100c444f

    // 7. Aplica Configurações de Iluminação, Neblina e Material (Lidas de Globais)
    ApplyEnvironmentSettings(
        pDeviceContext,
        pSceneContext,
        g_RenderConfig.field_00,  // _DAT_100d4508
        g_RenderConfig.field_08,  // _DAT_100d4510
        g_RenderConfig.field_10,  // _DAT_100d4518
        g_RenderConfig.field_18,  // _DAT_100d4520
        g_RenderConfig.field_20,  // _DAT_100d4528
        g_RenderConfig.field_28,  // _DAT_100d4530
        g_RenderConfig.field_30,  // _DAT_100d4538
        g_RenderConfig.field_38   // _DAT_100d4540
    ); // FUN_100c4347
}
```