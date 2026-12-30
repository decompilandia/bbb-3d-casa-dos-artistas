# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `CompareEntityDistance` ou `GetFloatComparisonResult` (Inferido)
*   **Endereço:** `FUN_100a2d9c`
*   **Assinatura:** `int CompareEntityDistance(int param_1, int param_2, double param_3, double *param_4)`

## 2. Análise de Parâmetros
*   **param_1 (int):** Parte baixa (Low DWORD) de um valor duplo ou ponteiro de entidade.
*   **param_2 (int):** Parte alta (High DWORD) de um valor duplo ou ponteiro de entidade.
    *   *Nota:* `param_1` e `param_2` são combinados via `CONCAT44` para formar um valor de 64 bits (provavelmente um `double` tratado como inteiros para manipulação binária direta).
*   **param_3 (double):** Um valor decimal usado como limiar ou referência na comparação.
*   **param_4 (double *):** Ponteiro de saída para o resultado da comparação (retorno por referência).

## 3. Globais e Estruturas (Offsets)
*   **_DAT_10100650:** Variável global constante (Provavelmente `0.0` ou `EPSILON` para comparação).
*   **_DAT_10101458:** Limiar numérico ou limite de verificação (ex: `INFINITY` ou constante de domínio).
*   **_DAT_10116c58:** Constante de retorno (ex: `1.0` ou valor de sucesso).
*   **_DAT_10116c60:** Constante de retorno alternativa (ex: `NaN` ou valor de erro).
*   **_DAT_10116c78:** Constante de retorno (ex: `-1.0` ou valor de falha).
*   **0x7ff00000:** Padrão IEEE 754 para o expoente de infinito positivo ou `NaN` (usado em verificações de validade de ponto flutuante).
*   **-0x100000:** Padrão de bits específico (possivelmente `NaN` quiet ou sinalização especial do Blitz3D para tipos inválidos).

## 4. Passo a Passo da Execução
1.  **Reconstrução:** Os parâmetros `param_1` e `param_2` são concatenados para formar um valor `dVar1`.
2.  **Normalização de Sinal:** Se `dVar1` for menor que `_DAT_10100650` (provavelmente zero), seu valor é negado (tornando-se positivo/módulo).
3.  **Verificação de Tipo (param_3):** O código verifica se `param_3` é um valor especial (infinito ou `NaN`) inspecionando seus bits superiores (`param_3._4_4_`).
    *   Se for **Infinito Positivo (`0x7ff00000`)**: Verifica se `dVar1` excede um limite (`_DAT_10101458`). Se exceder, retorna sucesso; caso contrário, retorna falha.
    *   Se for **Valor Especial Negativo/NaN (`-0x100000`)**: Verifica condições inversas ou trata como caso especial de erro.
4.  **Verificação de Tipo (dVar1):** Se `param_3` for normal, o código verifica se `dVar1` é infinito (`0x7ff00000`) ou inválido, lidando com edge cases de comparação numérica.
5.  **Lógica de Comparação:** Compara `param_3` contra `_DAT_10100650` para definir o resultado em `dVar2`.
6.  **Retorno:** O resultado final é gravado em `*param_4`. A função retorna `0` para falha/caminho especial e `1` para sucesso/valor válido.

## 5. Chamadas Importantes
*   **FUN_100a2ecc:** Chamada interna para determinar um estado ou processar um valor. Provavelmente `IsPositive`, `CheckSign` ou `GetStatus`. Retorna um inteiro que decide se o resultado é positivo ou negativo (se `iVar3 == 1`).

## 6. Pseudocódigo Limpo
```c
// Inferido: Constantes de ponto flutuante
const double GLOBAL_ZERO = 0.0; // _DAT_10100650
const double GLOBAL_LIMIT = 999.0; // _DAT_10101458 (Exemplo: Limite de distância)
const double RESULT_POSITIVE = 1.0; // _DAT_10116c58
const double RESULT_NEGATIVE = -1.0; // _DAT_10116c78
const double RESULT_ERROR = 0.0; // _DAT_10116c60

int CompareEntityDistance(int low_bits, int high_bits, double threshold, double *out_result) {
    // Reconstrói o valor de entrada A (ex: distância da entidade)
    double value_a = CONCAT44(high_bits, low_bits); 

    // Passo 1: Valor Absoluto (se for menor que zero, inverte)
    if (value_a < GLOBAL_ZERO) {
        value_a = -value_a;
    }

    // Verifica se threshold é Infinito (Padrão IEEE 0x7ff...)
    bool is_inf = (GET_HIGH_DWORD(threshold) == 0x7ff00000);
    
    // Verifica se threshold é NaN especial (Padrão -0x100000)
    bool is_nan = (GET_HIGH_DWORD(threshold) == -0x100000);

    double result_value = RESULT_POSITIVE; // Default

    if (is_inf) {
        // Caso: Threshold é Infinito
        if (GET_LOW_DWORD(threshold) != 0) goto check_value_a_inf;
        
        if (value_a > GLOBAL_LIMIT) {
            result_value = RESULT_POSITIVE;
        } else {
            result_value = 0.0; // Limite não atingido
        }
    } 
    else if (is_nan) {
        // Caso: Threshold é NaN ou tipo inválido
        if (value_a <= GLOBAL_LIMIT) {
            if (value_a == GLOBAL_LIMIT) {
                *out_result = RESULT_ERROR;
                return 1;
            }
            // continua para retorno 0
        }
        // Caso padrão: retorna 0 para NaN
        result_value = 0.0;
    } 
    else {
        // Caso: Valores Normais
    check_value_a_inf:
        if (GET_HIGH_DWORD(value_a) == 0x7ff00000) {
             if (GET_LOW_DWORD(value_a) != 0) return 0; // NaN em value_a
             // Lógica de comparação com Infinito
             result_value = (threshold > GLOBAL_ZERO) ? RESULT_POSITIVE : 0.0;
        } else {
             // Verificação de tipo inválido em value_a
             if (GET_HIGH_DWORD(value_a) != -0x100000) return 0;
             if (GET_LOW_DWORD(value_a) != 0) return 0;

             // Chamada auxiliar
             int status = FUN_100a2ecc(threshold); // Ex: Verifica sinal
             
             if (threshold > GLOBAL_ZERO) {
                 result_value = (status == 1) ? -RESULT_POSITIVE : RESULT_POSITIVE;
             } else if (threshold < GLOBAL_ZERO) {
                 result_value = (status != 1) ? 0.0 : RESULT_NEGATIVE;
             }
        }
    }

    *out_result = result_value;
    return 0; // Sucesso/Fim
}
```