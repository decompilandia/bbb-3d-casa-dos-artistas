# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `FormatDateToken` (Formatador de Token de Data/Hora)
*   **Origem:** Jogo BBB3D/Casa dos Artistas (Blitz3D).
*   **Assinatura Inferida:**
    ```c
    void FormatDateToken(char token_char, struct DateInfo* date, char** out_buffer, int* out_remaining, struct LocaleStrings* locale);
    ```

## 2. Parâmetros e Estruturas
*   `param_1` (char): O caractere de formatação (ex: 'd', 'm', 'y', 'H').
*   `param_2` (int*): **Estrutura de Data/Hora**. Offsets inferidos (tamanho do `int`):
    *   `[1]` (offset 0x04): Mês (1-12).
    *   `[2]` (offset 0x08): Hora (0-23).
    *   `[3]` (offset 0x0C): Dia do mês.
    *   `[4]` (offset 0x10): Minuto (?). Usado em 'B' e 'b'.
    *   `[5]` (offset 0x14): Ano completo (ex: 2023).
    *   `[6]` (offset 0x18): Dia da semana (0=Sab? 1=Dom... ou contador interno). Usado em 'A', 'a'.
    *   `[7]` (offset 0x1C): Dia do ano (1-366). Usado em 'j'.
    *   `[8]` (offset 0x20): Flag de Modo (ouverto/fechado?). Usado em 'z'.
*   `param_3` (char**): Ponteiro para o buffer de saída (cursor atual).
*   `param_4` (int*): Tamanho restante no buffer.
*   `param_5` (int): **Estrutura de Localidade (Locale)**. Ponteiros para strings de nomes (dias, meses). Offsets:
    *   `+0x00` a `+0x38`: Nomes (provavelmente Abreviados).
    *   `+0x1C`: Nome do dia da semana (`A`).
    *   `+0x38`: Nome baseado no minuto (`b`). *Inferência: Pode ser um offset diferente.*
    *   `+0x68`: Nome completo do dia (`B`).
    *   `+0x98`: "AM" (Manhã).
    *   `+0x9C`: "PM" (Tarde).
    *   `+0xA0`: Formato de Data Curta.
    *   `+0xA4`: Formato de Data Longa.
    *   `+0xA8`: Formato de Hora.

## 3. Passo a Passo da Execução
1.  **Verificação de Escopo:** O código verifica se `param_1` está nos intervalos `[', n[` ou `[Z, `[`. Caracteres fora disso retornam imediatamente.
2.  **Processamento por Token:**
    *   **'%':** Escreve o caractere `%` no buffer.
    *   **'d':** Escreve o dia (`param_2[3]`) com padding.
    *   **'m':** Escreve o mês (`param_2[1]`) com padding.
    *   **'y':** Escreve o ano com 2 dígitos (`param_2[5] % 100`).
    *   **'M' / 'S':** Processa Mês e Sequência (ordem depende da lógica interna).
    *   **'H':** Escreve a hora (`param_2[2]`).
    *   **'I':** Hora em formato 12h (1-12). Corrige 0 para 12.
    *   **'p':** Escreve "AM" ou "PM" baseado na hora (`param_2[2] < 12`).
    *   **'A' / 'a':** Escreve o nome do dia da semana a partir da estrutura de localidade (`param_5`).
    *   **'c' / 'x':** Processa formatação complexa aninhada (chamada recursiva ou processamento de string de formato padrão curto/longo).
    *   **'z' / '[':** Executa uma função externa `FUN_00a42e0` (provavelmente exibe o relógio gráfico ou atualiza o estado do jogo) e escreve um indicador de status (Aberto/Fechado) baseado em `param_2[8]`.
3.  **Finalização:**
    *   Atualiza os ponteiros `param_3` e `param_4` após escrever.
    *   Armazena contexto em globais (`DAT_1016b5c4`, `DAT_1016b5c8`) para controlar estados de formatação.

## 4. Chamadas Importantes
*   `FUN_1009c160`: Provável nome `WritePaddedInt`. Escreve um inteiro no buffer com preenchimento de zeros/espaços.
*   `FUN_1009c139`: Provável nome `WriteString`. Copia uma string da localidade para o buffer.
*   `FUN_1009c218`: Processa uma string de formato inteira (recursividade para formatos compostos `c`, `x`).
*   `FUN_00a42e0`: **Chamada crítica**. Realiza uma ação externa (ex: renderizar HUD do relógio) ao encontrar o token `z` ou `[`.

## 5. Pseudocódigo Limpo

```c
void FormatDateToken(char token, DateStruct* date, char** buffer, int* buf_len, Locale* locale) {
    int value;
    int width;
    char* str_ref;
    int temp_state = GlobalFormatState; // DAT_1016b5c4

    // Switch baseado no caractere de formato
    switch (token) {
        // Tokens Numéricos
        case 'd': value = date->day; width = 2; goto write_int;
        case 'm': value = date->month; width = 2; goto write_int;
        case 'y': value = date->year % 100; width = 2; goto write_int;
        case 'H': value = date->hour; width = 2; goto write_int;
        case 'w': value = date->weekday_idx; width = 1; goto write_int;
        
        // Lógica de Hora 12h
        case 'I':
            value = date->hour % 12;
            if (value == 0) value = 12;
            width = 2;
            goto write_int;

        // Dia do ano (Julian)
        case 'j':
            value = date->yearday + 1; // 'j' é 1-indexed
            width = 3;
            goto write_int;

        // Strings de Localidade
        case 'A': str_ref = locale->weekday_names[date->weekday_idx]; goto write_str;
        case 'a': str_ref = locale->short_names[date->weekday_idx]; goto write_str; // Inferido offset
        case 'p': str_ref = (date->hour < 12) ? locale->am_str : locale->pm_str; goto write_str;
        
        // Tokens Especiais
        case '%':
            WriteChar(buffer, buf_len, '%');
            return;

        case 'c':
        case 'x':
            if (token == 'c') {
                 ProcessFormatString(locale->short_date_fmt, date, buffer, buf_len, locale);
                 WriteChar(buffer, buf_len, ' '); // Insere espaço
                 // Fallothrough intencional para hora?
            }
            ProcessFormatString(locale->time_fmt, date, buffer, buf_len, locale);
            return;

        case 'z':
        case '[':
            TriggerGameAction(); // FUN_00a42e0 - Provavelmente desenha relógio
            str_ref = (date->state_flag) ? &PTR_CLOSED : &PTR_OPEN;
            goto write_str;
            
        default:
            return; // Token desconhecido
    }

write_int:
    WritePaddedInt(value, width, buffer, buf_len);
    return;

write_str:
    WriteString(str_ref, buffer, buf_len);
    return;
}
```