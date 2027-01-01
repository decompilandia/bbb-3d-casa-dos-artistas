# Relatório de Análise: `FUN_100a6cc7`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100a6cc7`
*   **Nome Provável:** `ParseHexStringToInt` / `StrToHexInt` / `DecodeHexHash` (inferência)
*   **Protótipo:** `int __cdecl FUN_100a6cc7(char *hexString)`
*   **Convenção de Chamada:** `__cdecl` (caller cleanup, parâmetro na stack/registrador `param_1`)

## 2. Parâmetros
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `char *` | Ponteiro para string terminada em nulo (`\0`) contendo caracteres hexadecimais (0-9, A-F, a-f). |

## 3. Variáveis Locais
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `iVar1` | `int` | Acumulador do valor numérico resultante (inicializado em 0). |
| `cVar2` | `char` | Caractere atual sendo processado da string de entrada. |

## 4. Análise Passo a Passo
A função itera sobre uma string de entrada caractere a caractere, convertendo uma representação textual hexadecimal para um inteiro de 32 bits (signed `int`).

1.  **Inicialização:** `iVar1 = 0`.
2.  **Loop Principal:** `while (true)` percorre a string até encontrar o terminador nulo (`\0`).
    *   Carrega `cVar2 = *param_1` e incrementa `param_1`.
    *   **Condição de Saída:** Se `cVar2 == '\0'`, quebra o loop (`break`).
    *   **Normalização do Caractere (Decodificação Hex):**
        *   **Caso Minúsculas (`'a'` a `'f'`):** Se `'a' <= cVar2 <= 'f'`, subtrai `0x27` (39 decimal).
            *   *Lógica:* `'a' (0x61) - 0x27 = 0x3A (10)` ... `'f' (0x66) - 0x27 = 0x3F (15)`. (inferência: mapeia 'a'..'f' para 10..15).
        *   **Caso Maiúsculas (`'A'` a `'F'`):** Se `'@' < cVar2 < 'G'` (ou seja, `'A'` a `'F'`), subtrai `7`.
            *   *Lógica:* `'A' (0x41) - 7 = 0x3A (10)` ... `'F' (0x46) - 7 = 0x3F (15)`. (inferência: mapeia 'A'..'F' para 10..15).
        *   **Caso Dígitos (`'0'` a `'9'`):** Não entra em nenhum `if`, mantém valor ASCII original.
            *   *Nota:* `'0'` é `0x30` (48), `'9'` é `0x39` (57). O cálculo final subtrai implicitamente `0x30` (ver passo 3).
    *   **Acumulação (Horner's Method Base 16):**
        *   `iVar1 = (iVar1 + 0xffffffd) * 0x10 + (int)cVar2;`
        *   Simplificação algébrica: `iVar1 = (iVar1 - 3) * 16 + cVar2`.
        *   Expandindo para dígito `d` (valor numérico 0-15): `novo_valor = (antigo_valor * 16) + (d - 48)`.
        *   Como `cVar2` normalizado para letras resulta em `10..15` (valores `0x3A..0x3F`) e dígitos permanecem `0x30..0x39`, a subtração de `3` (0xFFFFFFFD = -3) combinada com a multiplicação por 16 e adição do ASCII ajustado resulta na conversão correta: `val = val * 16 + digit_value`. (inferência: a constante `-3` compensa o offset ASCII `0x30` dos dígitos e o offset `0x3A` das letras).
3.  **Retorno:** Retorna `iVar1` (valor inteiro convertido).

## 5. Globais, Estruturas e Offsets
*   **Nenhum acesso a variáveis globais ou estruturas detectado.** A função é puramente computacional e *stateless* (apenas usa parâmetros e stack local).

## 6. Chamadas Importantes (Calls)
*   **Nenhuma chamada de função externa (`CALL`) identificada no corpo da função.** Lógica inline.

## 7. Pseudocódigo Limpo (C)

```c
/**
 * Converte uma string hexadecimal (terminada em null) para um inteiro signed de 32 bits.
 * Suporta dígitos '0'-'9', letras maiúsculas 'A'-'F' e minúsculas 'a'-'f'.
 * Não realiza verificação de overflow nem validação de caracteres inválidos (ignora/processa lixo se não for hex).
 *
 * @param hexString Ponteiro para a string hexadecimal (ex: "1A3F", "deadbeef").
 * @return Valor inteiro correspondente.
 */
int ParseHexStringToInt(const char *hexString)
{
    int result = 0;
    char currentChar;

    // Itera até o terminador nulo
    while ((currentChar = *hexString++) != '\0')
    {
        // Normaliza caractere para valor numérico bruto (ASCII ajustado)
        // '0'-'9' -> 0x30-0x39 (mantidos)
        // 'A'-'F' -> 0x41-0x46 -> subtrai 7 -> 0x3A-0x3F
        // 'a'-'f' -> 0x61-0x66 -> subtrai 0x27 -> 0x3A-0x3F
        if (currentChar >= 'a' && currentChar <= 'f')       // Minúsculas
        {
            currentChar -= 0x27; // 39 decimal
        }
        else if (currentChar > '@' && currentChar < 'G')    // Maiúsculas ('A' a 'F')
        {
            currentChar -= 7;
        }
        // Else: assume dígito '0'-'9' (não modifica)

        // Acumula: result = (result * 16) + (currentChar - '0')
        // Otimização compilador: (result - 3) * 16 + currentChar
        // Equivale a: result * 16 - 48 + currentChar
        result = (result - 3) * 16 + (int)currentChar;
    }

    return result;
}
```

## 8. Observações Finais
*   **Comportamento com Entrada Inválida:** Caracteres fora de `0-9`, `A-F`, `a-f` (ex: `G`, `Z`, `@`, espaço) não são filtrados explicitamente e produzirão resultados numéricos incorretos/inesperados baseados na aritmética ASCII. (inferência).
*   **Endianness/Arquitetura:** Lógica padrão little-endian x86 (acumulação MSB para LSB via multiplicação).
*   **Otimização:** A expressão `(iVar1 + 0xffffffd) * 0x10` é a forma otimizada pelo compilador (GCC/MSVC) para `iVar1 * 16 - 48`, evitando uma instrução `IMUL` com imediato grande ou instruções separadas de `SUB`/`MUL`.