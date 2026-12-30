# Relatório de Análise de Função Descompilada

### 1. Nome Provável
A função lida com a leitura de dados de um stream ou banco de dados interno (típico do formato BBB3D), convertendo números ou extraindo strings. Por sua estrutura e parâmetros, o nome provável é:
**`bbStream_ReadValue`** ou **`bbStream_GetProperty`**.

### 2. Parâmetros
*   **`param_1` (int)**: **Modo de Operação**.
    *   `0`: Modo Leitura Numérica (parser de inteiros).
    *   `1`: Modo Leitura de String (alocação dinâmica).
*   **`param_2` (undefined4)**: **Handle/Referência do Stream** ou Objeto.
*   **`param_3` (undefined4)**: Parâmetro auxiliar (possivelmente offset ou código do campo).
*   **`param_4` (char \*)**: **Buffer de Saída**.
    *   No Modo 0: Aponta para um único `char` (byte) onde o número será armazenado (sim, parece ser um byte).
    *   No Modo 1: Aponta para uma variável onde será armazenado o ponteiro da string alocada (`char**`).

### 3. Passo a Passo da Execução
1.  **Verificação de Modo**: A função verifica `param_1`.
2.  **Caminho Modo 0 (Numérico)**:
    *   Inicializa um ponteiro de leitura em `DAT_101336a0`.
    *   Chama `FUN_100aa04f` (provavelmente `Stream_Read` ou `Position_Check`).
    *   Se falhar, limpa o buffer (`*param_4 = 0`).
    *   Entra em loop para converter caracteres ASCII numéricos ('0'-'9') em valor inteiro.
    *   Realiza validação de caracteres através de uma tabela de consulta (`PTR_DAT_1011466c`) ou função auxiliar (`IsDigit`).
    *   Acumula o valor e armazena no buffer de saída.
3.  **Caminho Modo 1 (String)**:
    *   Tenta ler uma string curta (tamanho 128) em um buffer stack local (`local_84`).
    *   **Verificação de String Longa**: Se a leitura inicial falhar (possível indicação de que a string é maior), verifica um byte mágico `0x7A` (122 decimal) em `DAT_10100188` (possivelmente marcador de *string heap* ou *long string*).
    *   Busca o tamanho necessário chamando `FUN_100aa162` com buffer nulo.
    *   Aloca memória dinâmica (`_malloc`) para o tamanho exato.
    *   Lê os dados para o novo buffer.
    *   Copia o resultado para `param_4` (que age como ponteiro de saída).
4.  **Finalização**:
    *   Libera memória temporária, se alocada.
    *   Retorna `0` (Sucesso) ou `-1` (Falha/Erro Genérico).

### 4. Globais e Estruturas (Offsets)
*   **`DAT_101336a0`**: Buffer estático global ou offset base usado no parser numérico. Contém dígitos ASCII para validação/conversão.
*   **`PTR_DAT_1011466c`**: Tabela de consulta (Lookup Table) para validação de caracteres (possivelmente bitmap de tipos de caracteres: dígito, letra, etc).
*   **`DAT_10114660`**: Variável global de controle ou versão do engine que define qual metodo de validação usar (tabela ou função).
*   **`DAT_10100188`**: Ponteiro para função ou buffer de status que contém o "byte mágico" `0x7A` para strings longas.

### 5. Chamadas Importantes
*   **`FUN_100aa04f`**: **`Stream_Read`** ou **`Stream_Seek`**. Lê dados brutos do stream.
*   **`FUN_100aa162`**: **`Stream_ReadString`** ou **`GetStringLength`**. Obtém string ou tamanho.
*   **`FUN_1009a7ab`**: **`bbMemFree`** ou **`SafeFree`**. Wrapper de liberação de memória.
*   **`FUN_1009e11a`**: **`IsType`** ou **`CheckCharClass`**. Verifica o tipo do caractere.
*   **`_malloc` / `_strncpy`**: Funções padrão C para alocação e cópia.

### 6. Pseudocódigo Limpo
```c
// Inferência: Tipos de retorno e estruturas baseados no padrão Blitz3D
#define SUCCESS 0
#define ERROR -1

int bbStream_ReadValue(int mode, int stream, int field_info, void* output) {
    char stack_buffer[128];
    char* source_ptr;
    bool is_dynamic_alloc;
    size_t str_len;

    // --- MODO 0: Leitura de Número Inteiro ---
    if (mode == 0) {
        byte* parser_ptr = &GLOBAL_DAT_101336a0;
        
        // Tenta ler 4 bytes ou validar posição
        if (Stream_Read(stream, field_info, parser_ptr, 4, 0) != 0) {
            *(byte*)output = 0; // Limpa saída (inferido como byte)
            
            // Loop de parsing numérico
            while (true) {
                byte char_val = *parser_ptr;
                uint valid_mask;

                // Validação: É dígito?
                if (GLOBAL_Version < 2) {
                    valid_mask = GLOBAL_CharTable[char_val * 2] & 4; // Flag 'IsDigit'
                } else {
                    valid_mask = IsCharType(char_val, 4);
                }

                if (valid_mask == 0) break; // Parou de ser número

                parser_ptr += 2; // Avança ponteiro (padding ou step específico)
                
                // Acumula valor (converte ASCII para int)
                // Note: O código original atualiza output repetidamente, aqui simplificamos a lógica
                *(byte*)output = (*(byte*)output * 10) + (char_val - '0');

                if ((int)parser_ptr > 0x101336a7) break; // Limite do buffer global
            }
            return SUCCESS;
        }
        return ERROR;
    }

    // --- MODO 1: Leitura de String ---
    else if (mode == 1) {
        source_ptr = stack_buffer;
        is_dynamic_alloc = false;

        // Tenta ler para buffer estático primeiro
        str_len = Stream_ReadString(stream, field_info, stack_buffer, 128, 0);

        if (str_len == 0) {
            // Verifica se é string longa (Marcador mágico Inferido)
            if (GetErrorState() != 0x7A) return ERROR;

            // Descobre tamanho necessário
            str_len = Stream_ReadString(stream, field_info, NULL, 0, 0);
            if (str_len == 0) return ERROR;

            // Aloca buffer dinâmico
            source_ptr = malloc(str_len);
            if (!source_ptr) return ERROR;
            
            is_dynamic_alloc = true;
            
            // Lê para o buffer alocado
            str_len = Stream_ReadString(stream, field_info, source_ptr, str_len, 0);
            if (str_len == 0) {
                SafeFree(source_ptr);
                return ERROR;
            }
        }

        // Aloca buffer final para o usuário
        char* dest_ptr = malloc(str_len);
        *(char**)output = dest_ptr; // Retorna ponteiro

        if (dest_ptr) {
            strncpy(dest_ptr, source_ptr, str_len);
            if (is_dynamic_alloc) SafeFree(source_ptr);
            return SUCCESS;
        } else {
            if (is_dynamic_alloc) SafeFree(source_ptr);
            return ERROR;
        }
    }

    return ERROR;
}
```

### 7. Inferências
*   **Lógica do Param_4 (Modo 0)**: O código original desreferencia `param_4` como `char*` e depois usa `*param_4` na multiplicação. Isso sugere que o retorno esperado é um valor pequeno (byte ou char), provavelmente um ID, índice ou tipo de objeto, não um inteiro completo de 32 bits.
*   **Loop Numérico**: O incremento `pbVar6 = pbVar6 + 2` no loop de leitura numérica é peculiar. Sugere que `DAT_101336a0` não é uma string C padrão, mas um array de estruturas parity/valores (ex: `byte valor, byte padding`), ou que o descompilador interpretou erroneamente um incremento de ponteiro de 16-bit.
*   **Buffer 0x7A**: A verificação `iVar4 != 0x7a` sugere fortemente que o motor do jogo usa um byte específico para indicar estouro de buffer ou tipo de dado especial, comum em formatos binários proprietários.