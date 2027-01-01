## Relatório de Análise: `FUN_1008dfa2` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
`CalculateEntityRenderAlpha` / `GetEntityAlphaValue` (inferência)
*   **Justificativa:** A função recebe um ponteiro para uma entidade/objeto (`param_1`), busca um componente gráfico/visual (`offset +8`), verifica flags de renderização (`offset 0x13c`) e retorna um valor `uint` que sofre deslocamento de bits (divisão por 2), típico de cálculos de transparência (alpha) ou intensidade.

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entityPtr` | `int` (ponteiro) | Ponteiro para a estrutura base da entidade/objeto do jogo. |

### 3. Variáveis Locais
| Endereço | Nome (Ghidra) | Tipo | Descrição Inferida |
| :--- | :--- | :--- | :--- |
| `ebp-0x10` | `local_10` | `undefined4` (int) | Buffer/Argumento passado para callback gráfico. Inicializado com `4`. |
| `ebp-0xC` | `local_c` | `uint` | **Valor de retorno principal**. Recebe o resultado do callback gráfico (`DAT_100d1324`). |

### 4. Globais e Estruturas (Offsets)

#### Globais
| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d1324` | `DAT_100d1324` | `void (*)(void*, void*, int)` | **Callback de sistema gráfico** (inferência: `GraphicsSystem_GetValue` ou similar). Chamado com contexto global, buffer local e tamanho `0xC`. |
| `0x1010aa08` | `DAT_1010aa08` | `void*` | **Contexto global do dispositivo gráfico / Renderer** (inferência: `g_pGraphicsContext` ou `g_pDevice`). |

#### Estrutura da Entidade (`param_1` / `Entity`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x08` | `void*` / `struct VisualComponent*` | Ponteiro para componente visual/gráfico da entidade (passado para `FUN_1008a56c`). |

#### Estrutura do Componente Visual (`uVar1` / retorno de `FUN_1008a56c`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x13C` | `BYTE` / `uint8_t` | **Flags de Renderização / Estado Visual** (Render Flags). |
| **Bit 4 (0x10)** | Flag | `FLAG_HALF_ALPHA_BASE` (inferência): Indica que o alpha base deve ser reduzido pela metade. |
| **Bit 6 (0x40)** | Flag | `FLAG_HALF_ALPHA_OVERRIDE` / `FLAG_FADE` (inferência): Indica redução adicional pela metade (acumulativa ou condicional). |

### 5. Chamadas Importantes
1.  **`FUN_1008a56c(visualComponentPtr)`**
    *   Recupera o ponteiro para a estrutura de dados visual interna (provavelmente `Mesh`, `Material` ou `RenderNode`) a partir do componente visual da entidade.
    *   Retorna `0` (NULL) se a entidade não tiver representação visual válida.
2.  **`(*DAT_100d1324)(DAT_1010aa08, &local_10, 0xC)`**
    *   **Chamada de Sistema Gráfico (Callback).**
    *   Passa o contexto global (`DAT_1010aa08`), um buffer de entrada/saída (`&local_10`, 12 bytes) e o tamanho do buffer (`0xC`).
    *   **Efeito Colateral Crítico:** Popula `local_c` (provavelmente nos bytes 4-7 ou 8-11 do buffer `local_10`) com o **valor base de Alpha/Intensidade** calculado pelo engine (ex: alpha do material, vertex alpha, ou fade global).

### 6. Lógica Passo a Passo
1.  **Validação Inicial:** Obtém o ponteiro do componente visual em `param_1 + 8` e chama `FUN_1008a56c` para resolver a estrutura visual interna (`uVar1`).
2.  **Falha Rápida:** Se `uVar1 == 0` (componente visual inválido/ausente), retorna `0` imediatamente.
3.  **Preparação Query Gráfica:** Inicializa `local_10` com `4` (provavelmente um `enum` de query: `QUERY_GET_ALPHA` ou `QUERY_GET_RENDER_STATE`).
4.  **Executa Query:** Chama o callback global `DAT_100d1324` passando o contexto do device, o buffer `local_10` e tamanho `12`. O engine preenche `local_c` com o valor base.
5.  **Aplica Flag 0x10 (Bit 4):** Verifica `*(byte *)(uVar1 + 0x13c) & 0x10`. Se verdadeiro, divide `local_c` por 2 (`>> 1`).
6.  **Aplica Flag 0x40 (Bit 6):** Verifica `*(byte *)(uVar1 + 0x13c) & 0x40`. Se verdadeiro, divide o valor **atual** (`uVar2`) por 2 novamente (`>> 1`).
    *   *Nota:* Se ambas flags estiverem ativas, o resultado final é `base / 4`.
7.  **Retorno:** Retorna o valor final calculado (`uVar2`).

### 7. Pseudocódigo Limpo (C Style)

```c
// Tipos inferidos para clareza
typedef struct VisualComponent VisualComponent;
typedef struct RenderVisualData RenderVisualData; // Retorno de FUN_1008a56c
typedef void (*GraphicsQueryCallback)(void* pDeviceContext, void* pQueryBuffer, int bufferSize);

// Globais (Endereços originais mantidos para referência)
extern GraphicsQueryCallback  g_pfnGraphicsQuery;      // 0x100D1324
extern void*                  g_pGraphicsDeviceContext; // 0x1010AA08

// Offsets de Estrutura (Inferidos)
#define OFFSET_ENTITY_VISUAL_COMPONENT   0x08
#define OFFSET_VISUAL_RENDER_FLAGS       0x13C
#define FLAG_RENDER_HALF_ALPHA_BASE      0x10 // Bit 4
#define FLAG_RENDER_HALF_ALPHA_OVERRIDE  0x40 // Bit 6

// Query Buffer Layout (Inferido - 12 bytes)
#pragma pack(push, 1)
typedef struct GraphicsQueryBuffer {
    int   queryType;      // offset 0: Input (ex: 4 = GET_ALPHA)
    uint  resultValue;    // offset 4: Output (local_c) - Valor alpha/intensidade 0-255 ou 0.0-1.0 scaled
    int   padding_or_extra; // offset 8: Preenchimento para completar 0xC bytes
} GraphicsQueryBuffer;
#pragma pack(pop)

uint CalculateEntityRenderAlpha(Entity* pEntity)
{
    // 1. Resolve estrutura visual interna
    VisualComponent* pVisualComp = *(VisualComponent**)((char*)pEntity + OFFSET_ENTITY_VISUAL_COMPONENT);
    RenderVisualData* pRenderData = FUN_1008a56c(pVisualComp);
    
    uint finalAlpha = 0;

    if (pRenderData != NULL)
    {
        // 2. Prepara buffer de query para o sistema gráfico
        GraphicsQueryBuffer queryBuf = {0};
        queryBuf.queryType = 4; // Constante mágica: Provavelmente QUERY_GET_CURRENT_ALPHA

        // 3. Chama o engine para obter valor base (preenche queryBuf.resultValue)
        g_pfnGraphicsQuery(g_pGraphicsDeviceContext, &queryBuf, sizeof(GraphicsQueryBuffer));
        
        finalAlpha = queryBuf.resultValue; // Copia para variável local (local_c)

        // 4. Aplica modificadores de flags da entidade (Render Flags @ 0x13C)
        BYTE renderFlags = *(BYTE*)((char*)pRenderData + OFFSET_VISUAL_RENDER_FLAGS);

        // Flag 0x10: Reduz alpha base pela metade (ex: transparência inerente do material/entidade)
        if (renderFlags & FLAG_RENDER_HALF_ALPHA_BASE)
        {
            finalAlpha >>= 1; // Divide por 2
        }

        // Flag 0x40: Reduz novamente pela metade (ex: fade out, distância, estado especial)
        // Nota: Acumula com a flag anterior (base / 4 se ambas ativas)
        if (renderFlags & FLAG_RENDER_HALF_ALPHA_OVERRIDE)
        {
            finalAlpha >>= 1; // Divide por 2 novamente
        }
    }

    return finalAlpha;
}
```

---

### Observações Finais (Inferências)
*   **Tipo de Retorno `uint`:** Provavelmente representa um valor de **Alpha (0-255)** ou **Intensidade** fixa (fixed-point), dado o uso de shifts aritméticos (`>> 1`) para divisão por potências de 2.
*   **Buffer `local_10` (12 bytes):** O layout inferido (`queryType`, `resultValue`, `padding`) é padrão em engines Blitz3D/BlitzMax para chamadas de sistema gráfico síncronas.
*   **Flags em `0x13C`:** A proximidade dos bits (4 e 6) sugere um byte de flags compacto. `0x10` costuma ser "Translúcido/Aditivo" ou "Alpha Test", mas aqui atua como divisor de alpha. `0x40` frequentemente usado para "Hide/Invisible" ou "Fading" em engines derivados do Blitz.
*   **`FUN_1008a56c`:** Atua como um `GetRenderDataFromVisualComponent`. Se a entidade não tem mesh/material válido, retorna NULL e a função zera o alpha.