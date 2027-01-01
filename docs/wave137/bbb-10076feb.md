# Relatório de Análise: `FUN_10076feb`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x10076FEB`
*   **Nome Provável:** `ParseFloatFromString` / `StringToDouble` (inferência)
*   **Retorno:** `float10` (representa `long double` de 80 bits / `double` de 64 bits no registrador `ST(0)` x87).
*   **Parâmetros:**
    *   `param_1` (`byte *`): Ponteiro para a string de entrada (provavelmente `char *`).

## 2. Globais e Estruturas Acessadas

| Endereço / Símbolo | Tipo / Uso | Descrição |
| :--- | :--- | :--- |
| `DAT_100e5490` | `int` (global) | Flag/Contador de modo de parsing. Se `< 2`, usa tabela local; caso contrário, chama função auxiliar. |
| `PTR_DAT_100e549c` | `byte *` (global) | Ponteiro para tabela de propriedades de caracteres (ex: flags de whitespace, dígito, etc.). Indexada por `[char * 2]`. |
| `local_1c` | `undefined1 [24]` (stack) | Buffer/Struct temporária de 24 bytes passada para `FUN_1007d254`. Provavelmente uma struct de contexto de parsing ou resultado intermediário (inferência). |

## 3. Chamadas Importantes

| Endereço | Nome / Assinatura | Propósito |
| :--- | :--- | :--- |
| `FUN_1007af3a` | `uint (int char_val, int flag_mask)` | Verifica se caractere possui flag específica (máscara `8`) via caminho lento/função. |
| `_strlen` | `size_t (char *)` | Calcula comprimento da string restante após pular prefixo. |
| `FUN_1007d254` | `int (void *buffer, char *str, size_t len, undefined4 u4, undefined4 u5)` | **Core do parsing.** Converte substring para número. Retorna ponteiro (provavelmente para `local_1c` ou struct interna) onde o `double` resultante está no offset `+0x10`. |

## 4. Passo a Passo (Lógica)

1.  **Pular Caracteres Iniciais (Loop `while(true)`):**
    *   Verifica `DAT_100e5490`.
    *   **Caminho Rápido (`< 2`):** Acessa `PTR_DAT_100e549c[(*param_1) * 2]` e testa bit `0x8` (máscara `8`).
    *   **Caminho Lento (`>= 2`):** Chama `FUN_1007af3a(*param_1, 8)`.
    *   **Condição de Saída:** Se o resultado da verificação for `0` (bit `0x8` **não** setado), sai do loop.
    *   **Avanço:** `param_1++` (avança para próximo byte).
    *   *Interpretação:* Pula caracteres que possuem a flag `0x8` na tabela. Flag `0x8` tipicamente indica **Whitespace/Espaço em branco** (espaço, tab, newline) em parsers numéricos padrão (inferência baseada em convenção `ctype`).

2.  **Preparação para Parsing:**
    *   Zera `uVar4` e `uVar5` (argumentos extras para `FUN_1007d254`, possivelmente flags/base/locale).
    *   Calcula `sVar2 = strlen(param_1)` (tamanho da string restante após whitespace).

3.  **Conversão Numérica:**
    *   Chama `FUN_1007d254(&local_1c, param_1, sVar2, 0, 0)`.
    *   A função retorna um endereço `iVar3`.

4.  **Retorno do Valor:**
    *   Lê `double` (8 bytes) no offset `+0x10` a partir do endereço retornado (`iVar3 + 0x10`).
    *   Retorna como `float10` (registrador FPU `ST(0)`).

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Inferência: Tabela de flags de caractere (ctype-like)
// Offset 0x100e549c: WORD flags[256]; // Indexado por [ch * 2]
// Flag 0x08: _SPACE (Whitespace: ' ', '\t', '\n', '\r', '\v', '\f')

long double ParseFloatFromString(const char *str)
{
    // 1. Pular Whitespace inicial
    while (true)
    {
        unsigned char ch = *str;
        uint is_whitespace;

        // Verifica modo global (DAT_100e5490)
        if (g_ParseMode < 2) // DAT_100e5490
        {
            // Caminho rápido: Tabela local
            // PTR_DAT_100e549c aponta para WORD[256]
            is_whitespace = (g_CharFlagsTable[ch] & 0x08); // PTR_DAT_100e549c[ch * 2] & 8
        }
        else
        {
            // Caminho lento: Função auxiliar (locale/thread-safe?)
            is_whitespace = CheckCharFlag(ch, 0x08); // FUN_1007af3a(ch, 8)
        }

        // Se NÃO for whitespace, para de pular
        if (is_whitespace == 0) 
            break;

        str++; // Avança ponteiro
    }

    // 2. Preparar argumentos para parser core
    int unused_arg1 = 0; // uVar4
    int unused_arg2 = 0; // uVar5
    size_t remaining_len = strlen(str);

    // Struct local de 24 bytes (contexto/resultado)
    // Layout inferido: 
    //   +0x00 .. +0x0F: Header/Estado/Buffer
    //   +0x10 .. +0x17: double result (8 bytes)
    //   +0x18 .. +0x1B: padding/extra
    char parse_context[24]; // local_1c

    // 3. Chamar parser core (strtod-like)
    // Retorna ponteiro para a struct preenchida (provavelmente &parse_context)
    int *result_ptr = Core_ParseNumber(parse_context, str, remaining_len, unused_arg1, unused_arg2); 
    // FUN_1007d254

    // 4. Extrair double do offset 0x10 da struct resultado
    double result = *(double *)((char *)result_ptr + 0x10);

    return (long double)result; // Retorno float10 (ST0)
}
```

## 6. Observações Finais
*   A função implementa o comportamento padrão de `strtod`/`atof`: **pula whitespace inicial** e **converte o prefixo numérico válido**.
*   A existência de dois caminhos para verificação de whitespace (`DAT_100e5490`) sugere suporte a **locale** ou **thread-local storage** para a tabela `ctype`, alternando entre uma tabela global estática (rápida) e uma consulta via API/runtime (lenta).
*   `FUN_1007d254` é a rotina complexa de parsing (exponencial, hexadecimal, NaN, Inf, underflow/overflow) que popula a struct de 24 bytes.
*   O retorno `float10` indica compilação x87 padrão do Blitz3D/BBB3D, onde `double` é promovido para `long double` (80 bits) nos registradores da FPU.