## Relatório de Análise: `FUN_100bf3d6`

### 1. Nome Provável
**`EntitySetAlpha`** ou **`SetEntityAlpha`** (inferência)
*   **Justificativa:** A função atua como *wrapper* para `FUN_100bf2ec` passando a constante `0xF` (15 decimal). No motor Blitz3D, o comando `EntityAlpha` aceita um parâmetro `mode` (geralmente 0=Solid, 1=Additive, 2=Blend, etc.). O valor 15 não é um modo padrão documentado, sugerindo uma flag interna específica, um modo combinado ou um índice de *render state* específico da engine (ex: `RS_ALPHABLENDENABLE` + flags customizadas).

### 2. Parâmetros
| Ordem | Nome Original | Tipo Estimado | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `param_1` | `undefined4` (provavelmente `Entity*`) | `entity` | Ponteiro/Handle para a entidade alvo. |
| 2 | `param_2` | `undefined4` (provavelmente `float` ou `int`) | `alphaValue` | Valor de alpha/opacidade (geralmente 0.0 a 1.0 ou 0 a 255). |
| 3 | `param_3` | `undefined4` | `flags` / `context` | Parâmetro adicional (possivelmente flags de renderização ou ponteiro de contexto). |

### 3. Passo a Passo
1.  **Entrada:** Recebe a entidade (`param_1`), valor de alpha (`param_2`) e parâmetro extra (`param_3`).
2.  **Chamada Interna:** Invoca `FUN_100bf2ec` (rotina central de configuração de propriedades de entidade/render state).
3.  **Argumentos da Chamada:**
    *   `arg1`: `entity` (entidade alvo).
    *   `arg2`: `0xF` (Constante **15** - Índice/ID da propriedade "Alpha Mode" ou "Blend State" customizado).
    *   `arg3`: `alphaValue` (valor de alpha passado pelo chamador).
    *   `arg4`: `flags` (parâmetro extra repassado).
4.  **Retorno:** Retorno *void* (nenhum valor retornado).

### 4. Globais / Estruturas (Offsets)
*   **Nenhum acesso direto a globais ou offsets de estrutura identificado** neste trecho. A lógica é delegada para `FUN_100bf2ec`.
*   **Constante Identificada:** `0xF` (15) — Provavelmente um `enum` interno do tipo `ENTITY_PROPERTY_ALPHA_MODE` ou `RENDER_STATE_BLEND_FACTOR` (inferência).

### 5. Chamadas Importantes
| Endereço | Nome Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100bf2ec` | `FUN_100bf2ec` | `EntitySetPropertyInternal` / `SetRenderState` | Função central que aplica a propriedade na entidade ou no device gráfico (Direct3D). |

### 6. Pseudocódigo Limpo

```c
// Wrapper para configurar modo de Alpha/Blending específico (Mode 15) em uma entidade.
void EntitySetAlphaMode15(Entity* entity, float alphaValue, int flags)
{
    // Chama o setter interno de propriedades da entidade/engine
    // 0xF (15) = ID da propriedade "Alpha Blend Mode Custom" (inferência)
    EntitySetPropertyInternal(entity, ENTITY_PROP_ALPHA_MODE_CUSTOM, alphaValue, flags);
    
    return;
}
```

---

**Observações Finais:**
*   A função é um *thin wrapper* (wrapper fino) sem lógica condicional.
*   A semântica exata do modo `15` depende da implementação de `FUN_100bf2ec`. Em Blitz3D padrão, `EntityAlpha` usa modos 0 a 3. O modo 15 sugere extensão da engine "Casa dos Artistas" (BBB3D) para shaders customizados, *lightmaps* ou *particle systems* específicos.
*   O tipo de `alphaValue` (`float` vs `int`) depende da convenção de `FUN_100bf2ec`; Blitz3D padrão usa `float` (0.0-1.0) para `EntityAlpha`.