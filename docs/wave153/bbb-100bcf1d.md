## Relatório de Análise: `FUN_100bcf1d`

### 1. Nome Provável
`AtualizarMatrizObjeto` ou `AtualizarTransformacaoEntidade` (inferência)
*   **Justificativa:** A função verifica flags de estado/renderização e chama uma rotina (`FUN_100c226b`) que recebe um ponteiro para matriz/transformação (`param_1 + 0x110`) e parâmetros de câmera/view, atualizando o ponteiro de retorno. Comum em engines Blitz3D para sincronizar matrizes de mundo/view/projeção antes do draw.

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `Entidade*` / `TEntity*` | `this` / `entidade` | Ponteiro para a estrutura da entidade/objeto (provavelmente `TEntity` ou `TMesh`). |
| `param_2` | `undefined4` (prov. `float*` ou `TMatrix*`) | `matrizView` / `cameraView` | Parâmetro passado direto para `FUN_100c226b` (provavelmente matriz de View da câmera). |
| `param_3` | `undefined4` (prov. `float*` ou `TMatrix*`) | `matrizProj` / `cameraProj` | Parâmetro passado direto para `FUN_100c226b` (provavelmente matriz de Projeção da câmera). |

---

### 3. Passo a Passo (Lógica)

1.  **Verificação de Flag de Renderização/Estado (Offset `0x11C`):**
    *   Testa o bit `0x20` (bit 5) no byte em `entidade + 0x11C`.
    *   **Se o bit NÃO estiver setado (== 0):**
        *   Verifica flag de "Hidden/Invisível" ou "NoUpdate" no byte `entidade + 0x6D` (bit `0x08`, bit 3).
        *   Se esse bit estiver setado (`!= 0`), **retorna imediatamente** (pula atualização).
    *   **Se o bit `0x20` ESTIVER setado (!= 0):**
        *   Verifica flags em `entidade + 0x6C` (DWORD). Máscara `0x300` (bits 8 e 9).
        *   Se **ambos** os bits 8 e 9 estiverem setados (`== 0x300`), **retorna imediatamente**.

2.  **Atualização da Matriz/Transformação:**
    *   Chama `FUN_100c226b` passando:
        1.  Ponteiro atual da matriz/transformação da entidade (`*(entidade + 0x110)`).
        2.  `param_2` (View).
        3.  `param_3` (Proj).
    *   Armazena o ponteiro retornado em `entidade + 0x110`.

3.  **Fim da função.**

---

### 4. Globais / Estruturas (Offsets)

> **Estrutura Base:** `TEntity` (ou similar, tamanho > 0x11C) — (inferência baseada em layout Blitz3D)

| Offset | Tipo | Tamanho | Nome Sugerido | Significado (Inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `+0x6C` | `uint32_t` | 4 | `flags_estado` / `render_flags` | Flags gerais de estado/renderização. Bits 8 e 9 (`0x300`) verificados em conjunto. |
| `+0x6D` | `uint8_t` | 1 | `flags_visibilidade` / `misc_flags` | Flags de visibilidade. Bit 3 (`0x08`): Provavelmente "Hidden", "Culled" ou "NoTransformUpdate". |
| `+0x110` | `void*` / `TMatrix*` | 4 | `ptr_matriz_atual` / `transform_ptr` | Ponteiro para estrutura de matriz/transformação calculada (World/View/Proj combinadas). Atualizado pela chamada. |
| `+0x11C` | `uint8_t` | 1 | `flags_tipo_entidade` / `entity_type_flags` | Flags de tipo/classe da entidade. Bit 5 (`0x20`): Provavelmente "IsCamera", "IsLight", "Static" ou "UseAlternateLogic". |

---

### 5. Chamadas Importantes

| Endereço | Nome Original | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100c226b` | `FUN_100c226b` | `void* CalcularMatrizMundoViewProj(void* matrizAtual, void* view, void* proj)` | **Rotina core de matemática.** Recebe matriz atual da entidade + matrizes da câmera, calcula a transformação final (MVP ou WorldView) e retorna novo ponteiro (provavelmente aloca/atualiza pool de matrizes). |

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Estrutura inferida da entidade (parcial)
typedef struct _TEntity {
    // ... campos anteriores ...
    uint32_t flags_estado;        // +0x6C
    uint8_t  flags_visibilidade;  // +0x6D
    // ... padding/outros campos ...
    void*    ptr_matriz_atual;    // +0x110
    // ...
    uint8_t  flags_tipo;          // +0x11C
    // ...
} TEntity;

// Protótipo da função chamada (inferência)
void* CalcularMatrizMundoViewProj(void* matrizAtual, void* matrizView, void* matrizProj);

/**
 * Atualiza a matriz de transformação da entidade para o frame atual,
 * respeitando flags de visibilidade e tipo de entidade.
 *
 * @param entidade       Ponteiro para a entidade (this).
 * @param matrizView     Matriz de View da câmera ativa.
 * @param matrizProj     Matriz de Projeção da câmera ativa.
 */
void AtualizarMatrizObjeto(TEntity* entidade, void* matrizView, void* matrizProj)
{
    // 1. Lógica de Early-Out baseada no tipo da entidade (bit 0x20 em +0x11C)
    if ((entidade->flags_tipo & 0x20) == 0) 
    {
        // Caminho padrão: Verifica se entidade está oculta/ignorada (bit 0x08 em +0x6D)
        if (entidade->flags_visibilidade & 0x08) 
        {
            return; // Não atualiza matriz se flag "Hidden/Skip" ativa
        }
    }
    else 
    {
        // Caminho especial (ex: Câmera, Luz, Estático): Verifica combo de bits 8 e 9 em +0x6C
        // Ambos bits (0x100 e 0x200) devem estar setados para pular.
        if ((entidade->flags_estado & 0x300) == 0x300) 
        {
            return; // Condição específica de estado atingida
        }
    }

    // 2. Calcula/Atualiza a matriz de transformação (World * View * Proj ou similar)
    // A função interna gerencia ciclo de vida do buffer de matrizes (pool/arena).
    entidade->ptr_matriz_atual = CalcularMatrizMundoViewProj(
        entidade->ptr_matriz_atual, 
        matrizView, 
        matrizProj
    );
}
```

---

### Observações Finais
*   A função é **determinística e sem side-effects globais** aparentes, exceto a atualização do ponteiro `+0x110`.
*   A distinção de lógica via `flags_tipo & 0x20` sugere polimorfismo simples (ex: `TMesh` vs `TCamera` vs `TPivot`).
*   `FUN_100c226b` é o "motor" da transformação; sua análise revelaria se há alocação de memória (`BBAlloc`) ou uso de pool estático.