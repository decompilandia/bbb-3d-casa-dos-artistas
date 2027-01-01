# Relatório de Análise: `FUN_100f8d6f`

## 1. Informações Gerais
*   **Endereço:** `0x100f8d6f`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão Blitz3D/BB3D), 3 parâmetros na pilha/registradores.
*   **Nome Provável:** `RenderSceneWithState` / `ExecuteRenderPass` / `DrawWorldWithDebug` (inferência)
*   **Retorno:** `undefined4` (provavelmente `int` ou `bool` indicando sucesso/falha, ou resultado da função interna).

---

## 2. Parâmetros
| Reg/Stack | Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `camera` / `entity` / `context` | `undefined4` | Provavelmente ponteiro para câmera, entidade raiz ou contexto de renderização. |
| `param_2` | `flags` / `mode` | `undefined4` | Flags de renderização, modo de desenho ou layer. |
| `param_3` | `param_extra` | `undefined4` | Parâmetro adicional (ex: tempo, delta, matriz). |

---

## 3. Globais e Estruturas (Offsets Conhecidos)

| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x1010013c` | `DAT_1010013c` | `void (*)(void*)` | **Função de "Begin" / Setup** (ex: `BeginScene`, `SetRenderTarget`, `PushMatrix`). Chamada no início e potencialmente no fim (ramo `else`). |
| `0x10100138` | `DAT_10100138` | `void (*)(void*)` | **Função de "End" / Cleanup** (ex: `EndScene`, `PopMatrix`, `FlushCommands`). Chamada se flag ativa (início/meio) ou se flag inativa (fim). |
| `0x1016a5b8` | `DAT_1016a5b8` | `struct RenderContext*` / `void*` | **Contexto Global de Renderização** (provavelmente `bb_gfx_RenderContext` ou similar). Passado como argumento para as funções acima. |
| `0x1016a5b4` | `DAT_1016a5b4` | `int` / `bool` | **Flag de Estado Especial** (ex: `g_bDebugMode`, `g_bWireframe`, `g_bInsideSpecialPass`). Controla fluxo condicional. |

---

## 4. Chamadas Importantes (Import Thunks / Internas)

| Endereço | Nome (Ghidra) | Assinatura Provável | Função Presumida |
| :--- | :--- | :--- | :--- |
| `0x1009de63` | `FUN_1009de63` | `void __cdecl(int mode)` | **Ativa Modo de Render** (ex: `SetRenderState(0x13)`, `EnableWireframe`, `PushDebugMode`). `0x13` = 19 decimal. |
| `0x1009dec4` | `FUN_1009dec4` | `void __cdecl(int mode)` | **Desativa Modo de Render** (par de `FUN_1009de63`). `PopDebugMode`, `RestoreRenderState`. |
| `0x100f8dcc` | `FUN_100f8dcc` | `undefined4 __cdecl(undefined4, undefined4, undefined4)` | **Núcleo da Renderização** (DrawScene, RenderWorld, DrawEntityTree). Recebe os 3 parâmetros originais. |

---

## 5. Passo a Passo (Lógica de Fluxo)

1.  **Setup Inicial:** Chama `DAT_1010013c(&DAT_1016a5b8)` — Prepara o contexto de render (início de frame, seta target, etc).
2.  **Checagem de Flag:** Lê `DAT_1016a5b4` para `bVar3`.
3.  **Bloco Condicional (Flag Ativa `bVar3 == true`):**
    *   Chama `DAT_10100138(&DAT_1016a5b8)` — Executa cleanup/flip intermediário ou "End" de um pass anterior.
    *   Chama `FUN_1009de63(0x13)` — **Ativa estado especial** (ex: modo debug, wireframe, stencil, render-to-texture específico).
4.  **Execução Principal:** Chama `FUN_100f8dcc(param_1, param_2, param_3)` — **Desenha a cena/entidades**. Guarda retorno em `uVar2`.
5.  **Bloco Condicional Pós-Render (Flag Ativa `bVar3 == true`):**
    *   Chama `FUN_1009dec4(0x13)` — **Restaura estado** (desfaz o passo 3.2).
6.  **Bloco Alternativo (Flag Inativa `bVar3 == false`):**
    *   Chama `DAT_10100138(&DAT_1016a5b8)` — Executa cleanup/finalização padrão (apenas se *não* fez o bloco especial).
7.  **Retorno:** Retorna `uVar2` (resultado do render principal).

---

## 6. Pseudocódigo Limpo (C-style)

```c
// Endereço: 0x100F8D6F
// Inferência: Função wrapper de renderização que gerencia estado global (debug/special pass) 
// ao redor do draw call principal (FUN_100f8dcc).

int RenderSceneWrapper(void* param_1, void* param_2, void* param_3)
{
    // Typedefs para clareza (inferência)
    typedef void (*RenderCallback)(void* pContext);
    typedef void (*StateCallback)(int mode);

    // Globais (offsets reais)
    RenderCallback  g_pfnBeginRender   = (RenderCallback)0x1010013c; // DAT_1010013c
    RenderCallback  g_pfnEndRender     = (RenderCallback)0x10100138; // DAT_10100138
    StateCallback   g_pfnSetState      = (StateCallback)0x1009DE63;  // FUN_1009de63
    StateCallback   g_pfnRestoreState  = (StateCallback)0x1009DEC4;  // FUN_1009dec4
    int*            g_pRenderContext   = (int*)0x1016A5B8;           // DAT_1016a5b8
    int*            g_pSpecialFlag     = (int*)0x1016A5B4;           // DAT_1016a5b4
    
    int ( *pCoreRender )(void*, void*, void*) = (int(*)(void*,void*,void*))0x100F8DCC; // FUN_100f8dcc

    int result;
    bool bSpecialModeActive;

    // 1. Setup Inicial do Frame/Contexto
    g_pfnBeginRender(g_pRenderContext);

    // 2. Verifica se deve entrar no modo especial (Debug/Wireframe/RTT)
    bSpecialModeActive = (*g_pSpecialFlag != 0);

    if (bSpecialModeActive)
    {
        // 3a. Fecha pass anterior / Prepara para estado especial
        g_pfnEndRender(g_pRenderContext);
        
        // 3b. Ativa estado especial (0x13 = 19)
        g_pfnSetState(0x13); 
    }

    // 4. Renderização Principal (Draw Scene / World / Entities)
    result = pCoreRender(param_1, param_2, param_3);

    if (bSpecialModeActive)
    {
        // 5a. Restaura estado padrão (desfaz 0x13)
        g_pfnRestoreState(0x13);
    }
    else
    {
        // 5b. Finalização padrão do frame (apenas se NÃO fez modo especial)
        g_pfnEndRender(g_pRenderContext);
    }

    return result;
}
```

---

## 7. Observações Finais
*   **Padrão "Sandwich":** A função implementa um padrão clássico de *Setup -> [Optional State Change] -> Draw -> [Optional Restore] -> Teardown*.
*   **Mutual Exclusion:** Note que `g_pfnEndRender` (DAT_10100138) é chamado **ou** dentro do `if (bSpecial)` **ou** no `else`, nunca nos dois. Isso sugere que `g_pfnEndRender` finaliza um "passo de render".
    *   Se *Special*: Fecha o pass normal -> Muda estado -> Desenha -> Restaura estado. (O pass especial não chama EndRender no final aqui, talvez seja feito fora ou no próximo frame).
    *   Se *Normal*: Desenha -> Fecha pass normal.
*   **Constante `0x13`:** Valor mágico passado para gerenciamento de estado. Em DirectX 7/8 (comum em Blitz3D), `19` (`D3DRENDERSTATE_ZWRITEENABLE` ou similar) ou índice de *RenderState* / *TextureStageState*. (inferência).
*   **Thread Safety:** Acesso direto a globais (`DAT_1016a5b4`, `DAT_1016a5b8`) sugere execução single-threaded (main loop).