# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provavel:** `CalculateVertexAnimLOD` (ou similar, ex: `ProcessMorphTarget`)
*   **Contexto:** Motor gráfico Blitz3D (BBB3D/Casa dos Artistas).
*   **Classe/Módulo:** Sistema de Animação ou Geometria.

## 2. Parâmetros
*   `param_1` (`int`): Ponteiro para o buffer de saída (vértices modificados/animados).
*   `param_2` (`int`): Ponteiro para o buffer de entrada ( vértices origem/pose base ou lista de índices).
    *   *Nota:* A aritmética `(param_2 - param_1)` sugere que ambos apontam para regiões contíguas de estruturas de vértices.
*   `param_3` (`int`): Contagem de elementos (ex: número de vértices ou grupos de vértices).
*   `param_4` (`float`): Escalar temporal ou de progresso (provavelmente um valor bruto que é normalizado).
*   `param_5` (`float*`): Buffer de dados auxiliar (ex: pesos de influência ou cache de cálculo).
*   `param_6` (`uint`): Contagem de elementos no buffer auxiliar (`param_5`).
*   `param_7` (`float`): Fator de escala de amplitude.
*   `param_8` (`float`): Offset ou ruído base.

## 3. Variáveis Globais e Offsets
*   `_DAT_100d3b38` (`float`): Limite superior ou fator de normalização temporal (ex: `1.0` ou `255.0`). Usado para normalizar `param_4`.
*   `_DAT_100d14a8` (`float`): Valor constante de ajuste de curva (possivelmente `1.0` ou um fator de bias).

## 4. Passo a Passo
1.  **Normalização:**
    *   O tempo/progresso (`param_4`) é convertido para um fator local (`local_8 = Global / param_4`).
    *   O buffer auxiliar (`param_5`) é pré-processado chamando `FUN_100b28ed` (possivelmente uma função de ruído ou seno) para cada elemento.
2.  **Loop Principal (Processamento de Vértices):**
    *   Itera `param_3` vezes (quantidade de vértices).
3.  **Cálculo de Fator de Distância/Influência:**
    *   Lê um valor base do buffer de entrada.
    *   Calcula uma distância ou intensidade baseada no tempo normalizado e uma constante `sqrt(2)/2` (~0.70710677).
    *   Aplica uma operação de diferença entre pares de valores no buffer auxiliar.
4.  **Determinação de Curva (LOD ou Atenuação):**
    *   Calcula um fator de atenuação quadrática (`fVar9 = diff * diff`).
    *   Existem dois ramos lógicos dependendo se a contagem (`param_6`) é par ou ímpar, sugerindo um cálculo de média ou variação centrada.
5.  **Aplicação de Amplitude:**
    *   Combina o fator calculado com `param_7` (escala) e `param_8` (offset).
    *   Limita ou ajusta o resultado via `FUN_100b2932`.
6.  **Escrita dos Dados:**
    *   O resultado final é multiplicado pelos valores originais no buffer de saída (`param_1`), modificando a geometria (ex: escalando vértices ou aplicando "morphing").

## 5. Chamadas Importantes
*   `FUN_100b28ed(float)`: Função de transformação auxiliar (ex: `Noise()`, `Sin()`, ou fator de influência).
*   `FUN_100ca804(double, int*)`: Calcula um valor e um índice/estado associado (ex: `Sqrt` + preparação de índice, ou seleção de chave de animação).
*   `FUN_100b297d(int)`: Mapeamento de índice ou lookup (ex: `GetMorphKey()`).
*   `FUN_100b2932(float)`: Limitador ou função de easing (ex: `Clamp` ou `Abs`).
*   `FUN_100b2989(float)`: Aplicação final ou conversão de unidade.

## 6. Pseudocódigo Limpo

```c
void ProcessVertexAnimation(float* out_buffer, int* in_indices, int vertex_count, float frame_time, float* aux_buffer, uint aux_count, float amplitude_scale, float base_offset) {
    
    // Fator de tempo normalizado (Looping?)
    float time_factor = GLOBAL_NORMALIZER / frame_time;
    int i = 0;

    // Prepara buffer auxiliar com função de ruído/onda
    for (uint k = 0; k < aux_count; k++) {
        aux_buffer[k] = TransformFunc(aux_buffer[k]);
    }

    if (vertex_count > 0) {
        int half_count = aux_count >> 1;
        
        do {
            int index_val = in_indices[i];
            float influence_base = 0.70710677; // Raiz de 2 sobre 2
            
            // Calcula intensidade baseada no índice e tempo
            float processed_time = TransformFunc((float)index_val * time_factor);
            float calc_val1 = influence_base;
            float calc_val2 = influence_base;
            float* ptr_aux = aux_buffer;
            int counter = half_count;

            // Processamento do buffer auxiliar (Acumulação)
            do {
                float v1 = *ptr_aux - processed_time;
                float v2 = ptr_aux[1] - processed_time;
                calc_val1 = v2 * calc_val1; // Acumulação multiplicativa
                calc_val2 = v1 * calc_val2;
                ptr_aux += 2;
                counter--;
            } while (counter != 0);

            // Determinação de curva par/impar
            float result_factor;
            if ((aux_count & 1) == 0) {
                result_factor = (processed_time + GLOBAL_BIAS) * calc_val2 * calc_val2;
                processed_time = 1.0 - processed_time;
            } else {
                result_factor = (*ptr_aux - processed_time) * calc_val2;
                result_factor = result_factor * result_factor;
                processed_time = GLOBAL_BIAS - (processed_time * processed_time);
            }

            // Cálculo do fator de animação final
            float combined_val = result_factor + (processed_time * calc_val1 * calc_val1);
            float anim_factor = MathHelperFunc(combined_val, &temp_index);
            
            // Recupera dado de estrutura externa e ajusta
            float key_val = LookupFunc(temp_index + aux_count);
            anim_factor = TransformFunc(anim_factor);
            
            // Aplica escala e offset
            float final_multiplier = ProcessFinal(anim_factor * key_val * amplitude_scale - base_offset);

            // Aplica ao vérticemultiplica valores existentes
            float* out_vert = &out_buffer[i];
            do {
                i++;
                *out_vert = final_multiplier * (*out_vert);
                out_vert++;
                // Verifica se o próximo 'vertice' pertence ao mesmo grupo de índice
            } while (*(in_indices - out_buffer + (int)out_vert) == index_val);

        } while (i < vertex_count);
    }
}
```