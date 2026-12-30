# Relatório de Análise de Função Descompilada (Blitz3D)

### 1. Nome Provável da Função
**Inferência:** A lógica de manipulação de bits de expoentes (normalmente `0x7FF0` e `0x7FF8` para valores de 64 bits), a normalização de valores absolutos e a combinação final via soma de quadrados `dVar8 * dVar8 + dVar7 * dVar7` sugerem fortemente uma função de **Soma Vetorial 2D** ou **Magnitude de Vetor**.
*   **Nome sugerido:** `Vector2D_Add ou Math_VectorMagnitude_Add`.

### 2. Parâmetros
A função utiliza tipos de 64 bits representados por pares de registradores de 32 bits (int/uint).
*   `param_1` (int), `param_2` (uint): Juntos formam o primeiro número de ponto flutuante de 64 bits (**Vetor A** ou Operando 1). `param_2` contém a parte alta (sinal/expoente).
*   `param_3` (int), `param_4` (uint): Juntos formam o segundo número de ponto flutuante de 64 bits (**Vetor B** ou Operando 2).
*   `param_5` (undefined4): Contexto ou ponteiro de estado do motor Blitz3D, passado adiante sem modificação.

### 3. Passo a Passo da Execução
1.  **Salvamento de Contexto:** Chama `FUN_1007f385` para obter uma variável de estado (`uVar2`), provavelmente flags de controle de erro.
2.  **Tratamento de Casos Especiais (NaN/Inf):**
    *   Verifica se os expoentes são `0x7FF0` (Indicando NaN ou Infinito em double 64-bit).
    *   Se forem valores inválidos, chama rotinas de erro ou retorna valores padrão (`_DAT_100e5a68`).
3.  **Normalização e Valor Absoluto:**
    *   Compara os valores com `_DAT_100d1630` (provavelmente zero ou um limiar mínimo).
    *   Se negativos, inverte o sinal (operações com `-` e máscaras de bits `SUB84`). Isso indica cálculo de magnitude (distância), onde apenas o valor absoluto importa.
4.  **Determinação do Escalar Maior:**
    *   Compara os dois valores absolutos para encontrar o maior (`local_c`). Isso é uma técnica comum para evitar overflow em cálculos de hipotenusa (algoritmo escalonado).
5.  **Cálculo Intermediário:**
    *   Divide cada operando pelo maior escalar encontrado.
    *   Calcula a soma dos quadrados: `(A/Escalar)^2 + (B/Escalar)^2`.
    *   Chama `FUN_10077514` e `FUN_1007f2a7` para realizar operações de multiplicação e extração de raiz (inferência de `sqrt`).
    *   Reescala o resultado: `Escalar * sqrt(...)`.
6.  **Arredondamento e Ajuste Fino:**
    *   Calcula expoentes e mantissas para ajuste de precisão.
    *   Verifica limites de overflow/underflow (comparações com `0x401` e `-0x3FD` referem-se a expoentes em bias de ponto flutuante).
    *   Chama `FUN_1007f210` para aplicações de arredondamento final.
7.  **Finalização:** Prepara os resultados e chama `FUN_1007eb8d` para empacotar e retornar o valor final.

### 4. Globais e Estruturas (Offsets)
*   **`_DAT_100d1630`**: Usado como limiar de comparação (zero absoluto ou valor mínimo normalizado).
*   **`_DAT_100e5a68`**: Valor de retorno para erros ou NaN (Not a Number).
*   **Constantes Hexadécimais**:
    *   `0x7ff0`, `0x7ff8`: Máscaras para detectar valores especiais (NaN/Infinito) no padrão IEEE 754 de 64 bits.
    *   `0x133f`: Código de operação ou ID de erro passado à função de log.

### 5. Chamadas Importantes
*   `FUN_1007f385`: Gerenciador de estado/flags (Save/Restore).
*   `FUN_10077514`: Função matemática intermediária (possivelmente `Square` ou `Multiply`).
*   `FUN_1007f2a7`: Função matemática (forte candidato a `Sqrt` ou parte de `Hypot`).
*   `FUN_1007f210`: Função de preparação de resultados/rounding (ajuste de casas decimais).
*   `FUN_1007eb8d`: Função final de "empacotamento" do resultado antes do retorno.

### 6. Pseudocódigo Limpo
```c
// Inferência: Operação de Hipotenusa ou Soma Vetorial Normalizada
// f(x, y) = sqrt(x^2 + y^2) com tratamento preciso de escala
double VectorMath_Add(double param_A, double param_B, void* context) {
    
    // Salva contexto de erro
    uint errorFlags = SaveErrorContext(0x133f); 

    // Verificação de NaN/Infinito
    if (IsNaNOrInfinity(param_A) || IsNaNOrInfinity(param_B)) {
        if (!IsInfinityStrict(param_A) && !IsInfinityStrict(param_B)) {
             RestoreContext(errorFlags);
             return ERROR_VALUE; // _DAT_100e5a68
        }
        return param_A + param_B; // Propagação simples para Infinitos
    }

    // Normalização: Usa valor absoluto para cálculo de magnitude
    double abs_A = fabs(param_A);
    double abs_B = fabs(param_B);

    // Encontra o maior valor para escalonamento (evita overflow/sqrt(0))
    double max_val;
    if (abs_B <= abs_A) {
        max_val = abs_A;
    } else {
        max_val = abs_B;
    }

    // Caso trivial (zero)
    if (max_val == 0.0) {
        RestoreContext(errorFlags);
        return 0.0; // _DAT_100d1630
    }

    // Cálculo escalonado da hipotenusa:
    // result = max * sqrt((A/max)^2 + (B/max)^2)
    double norm_A = abs_A / max_val;
    double norm_B = abs_B / max_val;
    
    // Chamadas matemáticas internas
    double sum_sq = Math_MulAdd(norm_B, norm_A); // Aproximação de (A^2 + B^2)
    double root_val = Math_Sqrt(sum_sq);
    
    // Combinação final
    double result = Math_RoundAndScale(max_val * root_val);

    // Ajustes finos de overflow/underflow omitidos no pseudocódigo por brevidade
    
    return FinalizeResult(result, context);
}
```