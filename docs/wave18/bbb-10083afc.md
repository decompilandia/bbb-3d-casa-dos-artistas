# Relatório de Análise de Função Descompilada (Blitz3D)

## 1. Nome Provável da Função
**`bbStringFormat`** (ou similar implementação de `Format$` / `sprintf` da runtime do Blitz3D).
*Inferência:* A função processa uma string de formato contendo placeholders (`%`) e argumentos variádicos, produzindo uma string formatada. O Switch Case gigante reflete uma Máquina de Estados de parsing de formato string.

## 2. Parâmetros
*   `param_1` (int/undefined4): **Contexto da VM** ou buffer de saída.
*   `param_2` (byte *): **String de Formato** (ex: "Vida: %d").
*   `param_3` (undefined4 *): **Lista de Argumentos** (array de valores/referências a substituir).

## 3. Passo a Passo da Execução
1.  **Inicialização:** Variáveis de estado (`local_34`) e flags são zeradas.
2.  **Loop de Leitura:** A função itera sobre `param_2` (string de formato) caractere por caractere.
3.  **Máquina de Estados (Switch Case):**
    *   **Case 0 (Padrão/Texto):** Copia caracteres literais para a saída. Verifica se é caractere ASCII estendido.
    *   **Case 1 (Encontrou `%`):** Inicializa o parser de formato. Reseta flags de largura, precisão e tipo.
    *   **Case 2 (Flags de Formatação):** Processa modificadores como Espaço (` `), Cerquilha (`#`), Mais (`+`), Menos (`-`), Zero (`0`).
    *   **Case 3 (Largura):** Lê a largura do campo (ex: `%10d`). Suporta argumentos dinâmicos via `*`.
    *   **Case 4 (Precisão):** Detecta o ponto `.` para iniciar leitura de precisão.
    *   **Case 5 (Leitura da Precisão):** Lê o valor numérico da precisão.
    *   **Case 6 (Tamanho/Prefixo):** Processa modificadores de tamanho como `I64` (int64), `h` (short), `l` (long), `w` (wide/unicode).
    *   **Case 7 (Especificador de Tipo):** O estágio final. Processa o caractere de conversão:
        *   **`d`, `i`, `u`:** Inteiros (chamadas a rotinas de divisão/resto).
        *   **`s`:** String. Copia da lista de argumentos.
        *   **`f`, `e`, `g`:** Ponto flutuante. Chamarotinas de "float trap" (`PTR___fptrap`).
        *   **`x`, `p`:** Hexadecimal. Algoritmo de conversão de base.
        *   **`n`:** Armazena a contagem de caracteres escritos no endereço do argumento.
4.  **Conversão Numérica:** Nos cases 7 (para tipos numéricos), há um loop while que divide o número pela base (10, 8, 16) e converte o resto em caracteres ASCII (soma com `0x30`).
5.  **Pós-Processamento:** Aplica padding (preenchimento com espaços ou zeros), sinais (`+`, `-` ) e justificação (esquerda/direita).
6.  **Finalização:** Retorna o resultado (provavelmente uma string ou handle).

## 4. Globais e Estruturas (Offsets)
*   `s_american_english_100d3240`: Tabela de lookup para classificação de caracteres (ctype), usada para determinar se um char é dígito, espaço, etc.
*   `PTR_DAT_100e549c`: Tabela de flags ou ponteiros de função auxiliar.
*   `PTR_s__null__100e8368`: Ponteiro global para string "<null>" ou string vazia padrão.
*   `PTR___fptrap_100e5780`...: Ponteiros para funções de "floating point trap" (suporte a matemática de ponto flutuante). O Blitz/Compilador usa essas trampolines para operações float em ambientes que podem não ter suporte nativo direto ou para abstração.

## 5. Chamadas Importantes
*   `FUN_1008423d`: Função de append de caractere/byte no buffer de saída.
*   `FUN_100842db`: Lê/próximo argumento da lista variádica (`va_arg`).
*   `FUN_100842f8`: Provavelmente converte float para string ou prepara buffer de float.
*   `FUN_10080fe1`: Manipulação de string (possivelmente formatando string temporária).
*   `__aullrem` / `__aulldiv`: Funções de runtime para divisão e resto de inteiros longos (64-bit), indicando suporte a formatos `%I64d`.
*   `_strlen`: Padrão da biblioteca C para comprimento de string.

## 6. Pseudocódigo Limpo (Inferido)

```c
string FormatarString(string formato, list args) {
    string resultado = "";
    int estado = ESTADO_TEXTO;
    
    for (char c in formato) {
        switch (estado) {
            case ESTADO_TEXTO:
                if (c == '%') {
                    estado = ESTADO_FLAGS;
                    resetar_flags();
                } else {
                    resultado += c; // FUN_1008423d
                }
                break;
                
            case ESTADO_FLAGS:
                // Processa +, -, #, 0, espaço
                if (c == '+') flags |= FLAG_SINAL;
                else if (c == '0') flags |= FLAG_ZERO_PAD;
                // ...
                else estado = ESTADO_LARGURA; // Falha no padrão, avança
                break;
                
            case ESTADO_LARGURA:
                if (is_digit(c)) {
                    largura = largura * 10 + (c - '0');
                } else if (c == '.') {
                    estado = ESTADO_PRECISAO;
                } else {
                    estado = ESTADO_TIPO; // Avança para tipo
                }
                break;
                
            case ESTADO_PRECISAO:
                if (is_digit(c)) {
                    precisao = precisao * 10 + (c - '0');
                } else {
                    estado = ESTADO_TIPO;
                }
                break;
                
            case ESTADO_TIPO:
                // Processa o especificador final (s, d, f, x, I64...)
                if (c == 's') {
                    string s = args.proximo();
                    resultado += aplicar_padding(s, largura, flags);
                } 
                else if (c == 'd' || c == 'i') {
                    int val = args.proximo_int();
                    string num_str = converter_int_para_string(val, base=10, flags);
                    resultado += aplicar_padding(num_str, largura, flags);
                }
                else if (c == 'x') {
                    int val = args.proximo_int();
                    resultado += converter_para_hex(val, flags);
                }
                else if (c == 'f') {
                    float val = args.proximo_float();
                    // Chamada complexa aos fptrap para converter float
                    resultado += converter_float_para_string(val, precisao);
                }
                // Reinicia para o próximo caractere
                estado = ESTADO_TEXTO;
                break;
        }
    }
    return resultado;
}
```