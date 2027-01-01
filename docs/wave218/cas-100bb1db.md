## Relatório de Análise: `FUN_100bb1db`

### 1. Nome Provável
**`Entity_ApplyScale`** ou **`BB3D_ScaleEntity`** (inferência)
*   **Justificativa:** A função recebe uma entidade (`param_1`), um contexto/gráfico (`param_2`) e um valor inteiro de escala (`param_3`), repassando-os para uma rotina interna de baixo nível (`FUN_10099c40`) após converter a escala para fixed-point 16.16 (shift left 7 bits ≈ multiplicação por 128, ajustando para precisão interna do motor).

---

### 2. Parâmetros
| Ordem | Tipo Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` | `entityHandle` | Handle/ponteiro para a entidade 3D a ser escalada. |
| 2 | `undefined4` | `graphicsContext` | Contexto gráfico ou ponteiro para a cena/mundo atual (geralmente `bb3d_graphics` ou similar). |
| 3 | `int` | `scaleValue` | Valor de escala inteiro (provavelmente unidade de jogo ou porcentagem bruta). |

---

### 3. Passo a Passo
1.  **Recebe argumentos:** Entidade, Contexto Gráfico, Valor de Escala Inteiro.
2.  **Conversão de Precisão (Fixed-Point):** Realiza *shift left* de 7 bits no `scaleValue` (`param_3 << 7`).
    *   *Nota:* Multiplica o valor por 128. Sugere que a rotina de baixo nível espera valores no formato **16.16** ou **24.8**, onde a parte fracionária tem 7-8 bits de precisão.
3.  **Chamada Interna:** Invoca `FUN_10099c40` passando:
    *   Arg1: `graphicsContext` (`param_2`)
    *   Arg2: `entityHandle` (`param_1`)
    *   Arg3: `scaledValue` (`param_3 << 7`)
4.  **Retorno:** Retorna `void` (resultado ignorado ou aplicado via side-effect na entidade).

---

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso direto a globais ou offsets de estrutura identificado no corpo desta função.*  
A manipulação de estado ocorre inteiramente dentro de `FUN_10099c40`.

---

### 5. Chamadas Importantes
| Endereço | Nome Original | Nome Sugerido | Convenção | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `0x10099c40` | `FUN_10099c40` | `Entity_SetScaleInternal` / `Gfx_ScaleEntity` | `cdecl` (inferência) | Rotina de baixo nível que aplica a matriz de escala na entidade no contexto gráfico fornecido. |

---

### 6. Pseudocódigo Limpo

```c
// Inferência: Convenção de chamada __cdecl padrão Blitz3D (caller clean-up)
// Inferência: Tipos 'undefined4' correspondem a handles/ponteiros de 32 bits (Entity*, BBGraphics*)

void Entity_ApplyScale(Entity* entityHandle, BBGraphics* graphicsContext, int scaleValue)
{
    // Converte escala inteira para fixed-point interno (precision << 7 == * 128)
    // Formato provável: 24.8 ou 16.16 dependendo do range esperado do motor.
    int fixedPointScale = scaleValue << 7; 

    // Delega para rotina interna de transformação geométrica
    // Ordem dos parâmetros invertida em relação à wrapper: (Context, Entity, Scale)
    Gfx_ScaleEntityInternal(graphicsContext, entityHandle, fixedPointScale);
    
    return;
}
```

---

### 7. Observações Finais
*   **Wrapper Padrão:** Esta função atua como *thin wrapper* (camada de adaptação) da API de script Blitz3D (`ScaleEntity`) para a implementação nativa C++.
*   **Ordem dos Parâmetros:** A inversão da ordem (`param_2, param_1` na call vs `param_1, param_2` na assinatura) é típica de *thunks* de binding onde a VM passa argumentos em ordem de declaração, mas a função nativa espera `this` (contexto) primeiro.
*   **Precisão:** O uso de `<< 7` em vez de `<< 8` (comum em 16.16) ou `<< 16` sugere um formato **24.8** (24 bits inteiros, 8 bits fracionários) ou uma otimização específica do motor para range de escala de entidades.