## Relatório de Análise: `FUN_1006f5dc`

### 1. Nome Provável
**`FormatNumberToString`** ou **`BuildFormatSpecifier`** (inferência)
*   A função constrói uma *format string* estilo `printf` (ex: `%+#lo`, `%lx`) em um buffer de saída com base em flags numéricas.

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `output_buffer` | `undefined1 *` (inferência: `char *`) | Ponteiro para buffer de destino onde a string de formato será escrita. |
| `param_2` | `default_type_char` | `char` | Caractere de tipo padrão (ex: `'d'`, `'x'`, `'o'`) usado se flags específicas não sobrescreverem. |
| `param_3` | `format_flags` | `uint` | Bitmask de flags controlando prefixos (`+`, `#`), tamanho (`l`) e tipo de conversão (`o`, `x`, `X`). |

### 3. Passo a Passo (Lógica Interna)
1.  **Inicialização**: Escreve `'%'` (0x25) no início do buffer (`param_1[0]`). Avança ponteiro interno `puVar1` para `param_1 + 1`.
2.  **Flag Sinal (`+`)**:
    *   Testa bit 5 (`0x20`) de `format_flags`.
    *   Se setado: escreve `'+'` (0x2b) no buffer e avança `puVar1`.
3.  **Flag Alternativa (`#`)**:
    *   Testa bit 3 (`0x8`) de `format_flags`.
    *   Se setado: escreve `'#'` (0x23) no buffer e avança `puVar1`.
4.  **Modificador Tamanho (`l`)**:
    *   Escreve `'l'` (0x6c) no buffer (posição atual de `puVar1`). **Nota:** Parece incondicional (inferência: assume `long` ou `unsigned long`).
5.  **Determinação do Tipo de Conversão (Caractere Final)**:
    *   Extrai bits 10-8 (`0xE00`) de `format_flags`.
    *   **Caso `0x400` (bit 10):** Força tipo **Octal** (`'o'`). Sobrescreve `param_2`.
    *   **Caso `0x800` (bit 11):** Calcula tipo **Hexadecimal** complexo:
        *   Pega `~(byte)param_3 & 4` (inverte bit 2 de `param_3` e isola bit 2).
        *   Faz `OR` com `0xB` (11 decimal).
        *   Shift left 3 (`<< 3`): resulta em `0x58` (`'X'`) ou `0x78` (`'x'`) dependendo do bit 2 original.
        *   Sobrescreve `param_2` com `'x'` ou `'X'`.
    *   **Default:** Mantém `param_2` original (ex: `'d'`, `'u'`).
6.  **Finalização**:
    *   Escreve o caractere de tipo final em `puVar1[1]`.
    *   Escreve terminador nulo (`0`) em `puVar1[2]`.
    *   Retorna.

### 4. Globais / Estruturas (Offsets)
*   **Nenhum acesso a variáveis globais ou estruturas complexas detectado.** A função opera puramente nos parâmetros e stack local.

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`) detectada.** Função *leaf* (folha).

### 6. Mapeamento de Flags (Inferência baseada em `printf`)
| Bitmask (`param_3`) | Bit | Efeito no Formato |
| :--- | :--- | :--- |
| `0x20` | 5 | Adiciona flag `'+'` (sinal sempre visível). |
| `0x08` | 3 | Adiciona flag `'#'` (forma alternativa: `0x` prefix, etc). |
| `0x400` | 10 | Força conversão **Octal** (`%lo`). |
| `0x800` | 11 | Força conversão **Hexadecimal** (`%lx` ou `%lX`). Case depende do bit 2 (`0x4`). |
| `0xE00` | 8-10 | Máscara para seleção da base (Octal/Hex/Decimal). |

### 7. Pseudocódigo Limpo (C)

```c
/**
 * Constrói uma string de formato printf (ex: "%+#lx") em 'buffer'
 * baseada em flags de formatação numérica.
 * 
 * @param buffer       Buffer de saída (min 5-6 bytes).
 * @param default_type Caractere de tipo padrão (ex: 'd', 'u').
 * @param flags        Bitmask de controle de formato.
 */
void BuildFormatSpecifier(char *buffer, char default_type, uint32_t flags)
{
    char *p = buffer;
    char type_char = default_type;

    // 1. Início do especificador
    *p++ = '%';

    // 2. Flag '+' (Mostrar sinal) -> Bit 5 (0x20)
    if (flags & 0x20) {
        *p++ = '+';
    }

    // 3. Flag '#' (Forma alternativa) -> Bit 3 (0x08)
    if (flags & 0x08) {
        *p++ = '#';
    }

    // 4. Modificador de tamanho 'l' (long) -> Parece incondicional
    *p++ = 'l';

    // 5. Determinação do Tipo de Conversão (Bits 8-10: 0xE00)
    switch (flags & 0xE00) {
        case 0x400: // Bit 10 setado: Octal
            type_char = 'o';
            break;
            
        case 0x800: // Bit 11 setado: Hexadecimal
            // Lógica original: (~(byte)flags & 4 | 0xB) << 3
            // Se bit 2 (0x4) de flags for 0 -> (4 | 0xB) << 3 = 0xF << 3 = 0x78 ('x')
            // Se bit 2 (0x4) de flags for 1 -> (0 | 0xB) << 3 = 0xB << 3 = 0x58 ('X')
            // Inferência: Bit 2 controla Uppercase vs Lowercase.
            if (flags & 0x4) {
                type_char = 'X'; // Maiúsculo
            } else {
                type_char = 'x'; // Minúsculo
            }
            break;
            
        default: // Decimal, Unsigned, etc (usa default_type)
            break;
    }

    // 6. Escrita final do tipo e terminador nulo
    *p++ = type_char;
    *p = '\0';
}
```

### 8. Observações Finais
*   A função assume que o buffer tem espaço suficiente (mínimo 5 bytes: `%`, `+`, `#`, `l`, `type`, `\0`).
*   A escrita incondicional de `'l'` sugere que esta rotina é específica para formatação de inteiros de 32 bits (`long`/`uint32_t`) na arquitetura alvo (provavelmente x86 32-bit onde `int` e `long` são 32 bits).
*   A lógica do caso `0x800` (`(~(byte)flags & 4 | 0xB) << 3`) é uma forma otimizada de selecionar `'x'` (0x78) ou `'X'` (0x58) baseada no bit 2 (`0x4`) das flags.