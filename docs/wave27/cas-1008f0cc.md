## Relatório de Análise: Função de Formatação Numérica (STL `num_put::do_put`)

### 1. Nome Provável
**`std::num_put<char, std::ostreambuf_iterator<char, std::char_traits<char>>>::do_put`** (ou wrapper interno equivalente MSVC STL)
*   Responsável por formatar e escrever valores numéricos (inteiros/ponto flutuante) em um stream de saída, respeitando `ios_base::formatflags` (largura, preenchimento, alinhamento, sinal, base hexadecimal, agrupamento de milhares).

---

### 2. Parâmetros (Inferidos da Convenção `thiscall` + Stack `unaff_EBP`)
| Offset EBP | Tipo Provável | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x08` | `std::ostreambuf_iterator<char>*` | `out_iter_ptr` | Ponteiro para o iterador de saída (retorno salvo aqui). |
| `+0x0C` | `std::ostreambuf_iterator<char>` | `it` | Iterador de saída atual (copia passada por valor). |
| `+0x10` | `std::ios_base&` / `void*` | `strm` | Referência ao stream (para flags, width, fill, locale). |
| `+0x14` | `const std::ios_base*` / `fmt_state*` | `fmt` | Ponteiro para estado de formatação (flags, width, precision). |
| `+0x18` | `char` / `char_type` | `fill_char` | Caractere de preenchimento (`fill()`). |
| `+0x1C` | `const char*` | `num_str` | String com o número já convertido (ex: "1234", "-56", "0xFF"). |
| `+0x20` | `int` / `streamsize` | `num_len` | Comprimento da string `num_str`. |

> **Nota:** A função usa `unaff_EBP` (frame pointer). O `this` (faceta `num_put`) provavelmente está em `ECX` ou stack não mostrado, mas a lógica opera sobre os parâmetros acima.

---

### 3. Passo a Passo (Lógica Principal)

1.  **Prólogo & Exceções**: `FUN_10099a6c` (setup SEH/guard stack).
2.  **Detecção de Prefixo/Sinal** (`EBP-0x14` = `prefix_len`):
    *   Se `num_str[0]` é `'+'` ou `'-'` → `prefix_len = 1`.
    *   Senão, se começa com `"0x"` ou `"0X"` → `prefix_len = 2`.
    *   Senão → `prefix_len = 0`.
3.  **Preparação de Buffer/Estado**:
    *   Chama `FUN_1008dcbd` (provavelmente aloca/prepara buffer temporário ou locale).
    *   Chama `FUN_1008f7a3` (provavelmente obtém faceta `numpunct` para separador de milhares).
    *   Chama `FUN_100980ef` (limpeza/guarda estado do buffer temporário).
4.  **Lógica de Agrupamento (Separador de Milhares)**:
    *   Usa string de agrupamento do `numpunct` (ex: `"\3"` para grupos de 3).
    *   Percorre `num_str` **de trás para frente** (ignorando prefixo), inserindo separadores (`,`, `.`, etc.) no buffer temporário.
    *   Atualiza `num_len` (novo comprimento com separadores) e `num_str` (aponta para buffer temporário).
    *   Flag `bVar4` (`grouping_applied`) indica se houve inserção.
5.  **Cálculo de Padding (Preenchimento)**:
    *   `pad_count = max(0, fmt->width - num_len)`.
    *   Zera `fmt->width` (consumido).
6.  **Escrita conforme Alinhamento (`fmt->flags & 0x1C0`)**:
    *   **`0x40` (Right/Internal Padrão?)** / **Default**: Escreve *padding* (fill char) **antes** do número.
    *   **`0x100` (Left / `std::ios_base::left`)**: Escreve **prefixo + número** primeiro, depois *padding* no final.
    *   **`0x80` (Internal / `std::ios_base::internal`)**: (Tratado no `else` do `0x100` junto com default? Código sugere: Default/Internal escreve padding *antes* do prefixo/número; Left escreve prefixo/número *antes* do padding).
    *   *Correção*: O código trata `0x40` e default/outros de forma similar (padding antes), `0x100` (padding depois). `internal` (sinal/prefixo antes do padding, dígitos depois) não parece explicitamente separado aqui, caindo no default (padding total antes). **(Inferência: Simplificação ou bug do decompilador)**.
7.  **Escrita do Conteúdo Principal**:
    *   **Se houve agrupamento (`bVar4`)**: Copia o buffer temporário (que tem separadores) em *chunks* até o separador nulo (`\x7f`/marcador), escrevendo pedaços no stream.
    *   **Senão**: Copia `num_str` original diretamente.
8.  **Escrita do Padding Final** (se `Left` ou sobra): Preenche com `fill_char` até `pad_count`.
9.  **Epílogo**: Restaura iterador de saída em `EBP+8`, `FUN_10001fd0` (unwind SEH), retorna iterador.

---

### 4. Globais / Estruturas (Offsets Relevantes)

| Endereço / Offset | Descrição | Uso Contexto |
| :--- | :--- | :--- |
| `DAT_10100444` | `char*` **Grouping String** (ex: `"\3\0"` ou `"\3"`) | Vem de `numpunct::grouping()`. `'\x7f'` (127) parece ser sentinela de fim. |
| `DAT_10112c10` | `const char*` **Thousands Separator** (ex: `","` ou `"."`) | Vem de `numpunct::thousands_sep()`. Passado para `FUN_1009dd90` (provavelmente `strlen` ou `traits::length`). |
| `EBP+0x14` + `0x0C` | `fmt->flags` (bitmask `fmtflags`) | Testado `& 0x1C0` (align: left=0x100, right=0x00, internal=0x80). |
| `EBP+0x14` + `0x14` | `fmt->width` (`streamsize`) | Lido para calc padding, zerado ao final. |
| `EBP+0x14` + `0x10` | `fmt->precision`? | Não usado diretamente aqui. |
| `EBP-0x1C` | `char` **Thousands Sep Char** | Resultado de `**(code**)(iVar12+8)` (virtual call `thousands_sep()`). |
| `EBP-0x30` | `char*` **Temp Buffer Ptr** | Buffer onde string com separadores é montada (`FUN_1009a1d0` escreve aqui). |

---

### 5. Chamadas Importantes (Mapeamento)

| Endereço | Nome Provável / Assinatura | Função |
| :--- | :--- | :--- |
| `FUN_10099a6c` | `__SEH_prolog4` / `__eh_prolog` | Setup de Exception Handling (stack cookie, frame). |
| `FUN_1008dcbd` | `init_temp_buffer` / `get_facet_data` | Prepara buffer temporário / pega faceta `numpunct`. |
| `FUN_1008f7a3` | `get_numpunct_facet` / `use_facet` | Obtém ponteiro para `std::numpunct<char>` (vtable em `piVar7`). |
| `FUN_100980ef` | `cleanup_temp_buffer` / `string_ctor` | Inicializa/limpa estrutura string temporária (`EBP-0x34`). |
| `FUN_1009a1d0` | `memmove` / `strcpy_s` / `buffer_insert` | **Move memória** para abrir espaço e insere separador (`0x2c` = `,`). Args: `dst, src, count`. |
| `FUN_1009dd90` | `strlen` / `char_traits::length` | Calcula comprimento do separador de milhares (`DAT_10112c10`). |
| `std::ostreambuf_iterator::operator=` | (Inlined/Call) | Escreve 1 char no stream buffer (`sputc`). |
| `FUN_10025aa0` | `__security_check_cookie` / `catch_guard` | Verificação de stack cookie / EH guard. |
| `FUN_10001fd0` | `__SEH_epilog4` / `__eh_epilog` | Teardown de Exception Handling. |

---

### 6. Pseudocódigo Limpo (C++ Estilizado)

```cpp
// Inferência: Assinatura baseada em std::num_put::do_put MSVC x86
// thiscall: ECX = this (num_put), Stack = args
std::ostreambuf_iterator<char> __thiscall 
NumPut_DoPut(
    void* this,                          // ECX (não usado explicitamente no corpo)
    std::ostreambuf_iterator<char>* out_iter_ptr, // [EBP+8] Return slot
    std::ostreambuf_iterator<char> it,   // [EBP+0xC] Current iterator (passed by val)
    const std::ios_base* fmt,            // [EBP+0x14] Format state (flags, width)
    char fill_char,                      // [EBP+0x18] Fill character
    const char* num_str,                 // [EBP+0x1C] Formatted number string (C-str)
    int num_len                          // [EBP+0x20] Length of num_str
) {
    // --- 1. Prolog & Prefix Detection ---
    int prefix_len = 0;
    char first = num_str[0];
    if (first == '+' || first == '-') {
        prefix_len = 1;
    } else if (first == '0' && (num_str[1] == 'x' || num_str[1] == 'X')) {
        prefix_len = 2;
    }

    // --- 2. Locale / Facet Setup (Numpunct) ---
    // FUN_1008dcbd: Prepara buffer temp / locale
    void* temp_buf_ctx = FUN_1008dcbd(&local_buffer); 
    // FUN_1008f7a3: Get numpunct facet vtable
    const std::numpunct<char>* np_facet = FUN_1008f7a3(temp_buf_ctx, 0, 1); 
    FUN_10025aa0(); // Cookie check
    // FUN_100980ef: Init string object at EBP-0x34 (temp string for grouping)
    std::string grouped_str; 
    FUN_100980ef(&grouped_str); 

    // Get thousands_sep char (virtual call vtable+8)
    char thousands_sep = np_facet->thousands_sep(); // **(code**)(vtable+8)()
    // Get grouping string (global DAT_10100444)
    const char* grouping = grouped_str.empty() ? &DAT_10100444 : grouped_str.c_str();

    // --- 3. Apply Grouping (Thousands Separators) ---
    bool grouping_applied = false;
    char* write_ptr = const_cast<char*>(num_str); // Assume buffer mutável ou temp
    int current_len = num_len;

    // Agrupamento processa da direita para esquerda (final da string para o prefixo)
    // grouping string ex: "\3\0" -> grupos de 3. '\x7f' (127) = fim/sem mais agrupamento.
    if (grouping && *grouping > '\0') {
        int group_idx = 0;
        int remaining = current_len - prefix_len; // Digits only
        const char* g = grouping;
        
        // Loop complexo no original: insere separadores movendo memória (FUN_1009a1d0)
        // Lógica simplificada:
        while (remaining > 0 && *g != '\x7f' && *g > '\0') {
            int group_size = *g;
            if (remaining <= group_size) break; // Último grupo incompleto não separa
            
            int insert_pos = prefix_len + remaining - group_size;
            // Move [insert_pos ... end] 1 byte para direita
            memmove(write_ptr + insert_pos + 1, write_ptr + insert_pos, current_len - insert_pos + 1);
            write_ptr[insert_pos] = thousands_sep; // 0x2c ','
            
            current_len++;
            remaining -= group_size;
            g++;
            if (*g > '\0') g++; // Próximo tamanho de grupo (ex: \3\2 -> 3,2,2,2...)
            grouping_applied = true;
        }
        num_len = current_len;
        num_str = write_ptr; // Agora aponta para buffer com separadores
    }

    // --- 4. Padding Calculation ---
    int width = fmt->width(); // *(int*)(fmt + 0x14)
    int pad_count = (width > num_len) ? (width - num_len) : 0;
    fmt->width(0); // Reset width *(int*)(fmt + 0x14) = 0

    // --- 5. Format Flags & Output ---
    int flags = fmt->flags() & 0x1C0; // *(uint*)(fmt + 0xC) & 0x1C0 (adjustfield)
    std::ostreambuf_iterator<char> current_it = it;

    auto write_chars = [&](const char* src, int count, std::ostreambuf_iterator<char>& it) {
        for (int i = 0; i < count; ++i) it = *src++; // operator=
        return it;
    };

    auto write_padding = [&](int count, std::ostreambuf_iterator<char>& it) {
        for (int i = 0; i < count; ++i) it = fill_char;
        return it;
    };

    // Case: Left Adjust (0x100) -> Content then Padding
    if (flags == 0x100) { // std::ios_base::left
        // Write Prefix
        current_it = write_chars(num_str, prefix_len, current_it);
        num_str += prefix_len;
        num_len -= prefix_len;
        
        // Write Digits (with grouping if applied)
        current_it = write_chars(num_str, num_len, current_it);
        
        // Write Padding (Fill)
        current_it = write_padding(pad_count, current_it);
    }
    // Case: Right (0x00/0x40) or Internal (0x80) -> Padding then Content
    // Nota: Original trata 0x40 e Default/Internal igual (Padding total antes).
    else { 
        // Write Padding (Fill)
        current_it = write_padding(pad_count, current_it);
        
        // Write Full Content (Prefix + Digits)
        // Se houve agrupamento, num_str já tem separadores.
        // Se não, num_str é original.
        current_it = write_chars(num_str, num_len, current_it);
    }

    // --- 6. Epilog ---
    *out_iter_ptr = current_it; // Save result to [EBP+8]
    FUN_10001fd0(1); // SEH Epilog
    return current_it;
}
```

---

### Observações Finais & Inferências Críticas
1.  **Buffer de Agrupamento**: O código usa `FUN_1009a1d0` (memmove) para inserir separadores *in-place* ou num buffer temporário (`EBP-0x30`). O ponteiro `pcVar11` (`EBP-0x30`) aponta para esse buffer modificado. **(Inferência: `num_str` original pode ser `const`, logo escrita ocorre em buffer temporário alocado em `FUN_1008dcbd`/`FUN_100980ef`)**.
2.  **Lógica de Agrupamento**: O loop `while` em `EBP-0x1C` processa a string de agrupamento (`grouping`). A condição `cVar2 != '\x7f' && '\0' < cVar2` confirma o formato padrão C++: tamanhos positivos, `CHAR_MAX` (127) termina a sequência.
3.  **Alinhamento `internal` (0x80)**: O código **não** trata explicitamente `internal` (sinal/prefixo à esquerda, padding no meio, dígitos à direita). Tanto `0x40` (right) quanto o `else` (que captura `0x80` e `0x00`) escrevem **todo o padding antes do conteúdo**. **(Inferência: Implementação incompleta ou simplificada para `internal`)**.
4.  **Iteradores**: Escrita char-a-char via `ostreambuf_iterator::operator=` é ineficiente mas correta para o modelo STL antigo.
5.  **Exceções**: Uso pesado de SEH (`FUN_10099a6c`, `FUN_10001fd0`, `FUN_10025aa0`) típico de MSVC STL para garantir iteradores válidos em exceção.