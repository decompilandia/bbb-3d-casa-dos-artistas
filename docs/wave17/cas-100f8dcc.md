# Relatório de Análise de Função Decompilada

### 1. Identificação
*   **Nome Provável:** `bbReadString` ou `FileReadString`.
*   **Contexto:** Motor Blitz3D (Runtime). Manipulação de entrada de dados (I/O) de arquivos ou streams de rede, lidando com strings ASCII/UTF-8 e buffers de memória.

### 2. Assinatura e Parâmetros
*   **Tipo de Retorno:** `uint` (Tamanho da string lida ou código de erro).
*   **Parâmetros:**
    1.  `int param_1`: **Ponteiro de Destino** (`char*`). Endereço do buffer onde a string será armazenada. Se for 0, calcula apenas o tamanho.
    2.  `ushort *param_2`: **Ponteiro de Origem** (`wchar_t*` ou fonte de dados). Buffer contendo os dados a serem lidos.
    3.  `uint param_3`: **Tamanho Máximo** (`max_len`). Capacidade do buffer de destino.

### 3. Variáveis Globais e Estruturas (Offsets Inferidos)
*   `DAT_10100140`: Ponteiro para função de syscall de baixo nível (ex: `ReadFile` ou similar do kernel).
*   `DAT_101333a8`: Flag de estado (ex: `IsUnicode` ou `FileFormat`). Se 0, o sistema opera em modo de compatibilidade ANSI/ASCII.
*   `DAT_101333b8`: Handle do arquivo/dispositivo atual.
*   `DAT_10100188`: Função de verificação de erro/caractere (analisador léxico).
*   `DAT_10114660`: Flag de configuração (ex: `BytesPerChar` ou modo de tradução).

### 4. Passo a Passo da Execução
1.  **Verificação de Destino (`param_1 == 0`):**
    *   Se o destino for nulo, a função opera em modo de "contagem". Chama a rotina de leitura mas não armazena, retornando apenas o tamanho necessário.
    *   Se o modo for compatível (`DAT_101333a8 == 0`), delega para uma função auxiliar simples.
2.  **Verificação de Tamanho (`param_3 == 0`):**
    *   Se o buffer de destino tem tamanho 0, retorna 0 imediatamente (falha segura).
3.  **Caminho de Leitura Simples (Modo Ansi/Compat):**
    *   Se `DAT_101333a8 == 0`: Entra em um loop para copiar caracteres da origem para o destino um a um.
    *   O loop para se encontrar um caractere nulo (`\0`) ou se atinge o tamanho máximo (`param_3`).
    *   Trata os caracteres como bytes simples (`< 0x100`).
4.  **Caminho de Leitura Complexo (Modo Nativo/Especial):**
    *   Se `DAT_10114660 == 1`: Tenta ler string fixa ou realiza conversão. Usa `FUN_100f8f7b` para pré-processar o buffer.
    *   Caso contrário: Tenta ler diretamente via syscall ponteiro (`DAT_10100140`).
5.  **Tratamento de Erros e Buffer Cheio:**
    *   Se a leitura falhar ou retornar 0, verifica se é um caso especial (ex: tradução de caracteres especiais como vírgula ou fim de linha via código `0x7a`).
    *   Possui um loop de fallback para ler byte a byte em caso de falha da leitura em bloco.
6.  **Finalização:**
    *   Em caso de erro grave, chama `FUN_1009dd1d` (provavelmente `RuntimeError`) com código `0x2a` (Buffer Overflow ou Unexpected EOF) e retorna -1 (`0xffffffff`).

### 5. Chamadas Importantes
*   `(*DAT_10100140)(...)`: Chamada principal de leitura de sistema (Read).
*   `FUN_1009dd1d()`: Obtém estrutura de erro atual do runtime.
*   `FUN_100f8f7b()`: Função auxiliar de transformação de string (possivelmente Trim ou conversão).
*   `FUN_1009ded9()`: Função auxiliar para cálculo de tamanho de string.

### 6. Pseudocódigo Limpo

```c
// Inferência: Estrutura de erro do Blitz3D
struct RuntimeErrorCtx { int code; ... };

uint ReadString(char* dest_buffer, ushort* src_stream, uint max_size) {
    uint bytes_read = 0;
    int status = 0;
    char temp_buffer[2]; // local_6

    // Modo: Calcular tamanho apenas
    if (dest_buffer == NULL) {
        if (IS_ANSI_MODE == 0) { // DAT_101333a8
            return GetStringSize(src_stream);
        }
        // Simula leitura para obter tamanho
        bytes_read = SysRead(FileHandle, 0x220, src_stream, -1, 0, 0, 0, &status);
        if (bytes_read != 0 && status == 0) {
            return bytes_read - 1; // Ajuste para null terminator
        }
    } 
    else {
        if (max_size == 0) return 0;

        // Modo: Compatibilidade ANSI (Cópia direta)
        if (IS_ANSI_MODE == 0) {
            while (bytes_read < max_size) {
                ushort char_code = *src_stream;
                if (char_code >= 0x100) break; // Ignora não-ASCII
                dest_buffer[bytes_read] = (char)char_code;
                if (char_code == 0) return bytes_read;
                bytes_read++;
                src_stream++;
            }
            return bytes_read;
        }
        
        // Modo: Leitura Formatada (Flag 1)
        else if (FORMAT_FLAG == 1) {
            if (max_size > 0) {
                max_size = PreprocessString(src_stream, max_size); // FUN_100f8f7b
            }
            bytes_read = SysRead(FileHandle, 0x220, src_stream, max_size, dest_buffer, max_size, 0, &status);
            // Verifica se string vazia retornou
            if ((bytes_read != 0 && status == 0) && dest_buffer[bytes_read-1] == '\0') {
                 return bytes_read - 1;
            }
        }
        
        // Modo: Leitura Padrão com fallback
        else {
            bytes_read = SysRead(FileHandle, 0x220, src_stream, -1, dest_buffer, max_size, 0, &status);
            
            // Fallback: Se SysRead falhou, lê byte-a-byte
            if (bytes_read == 0 && status == 0) {
                if (CheckSpecialChar() == 0x7a) { // DAT_10100188
                    while (bytes_read < max_size) {
                        int block_read = SysRead(FileHandle, 0, src_stream, 1, temp_buffer, CHAR_SIZE, 0, &status);
                        if (block_read == 0 || status != 0) break;
                        
                        char c = temp_buffer[0];
                        dest_buffer[bytes_read] = c;
                        if (c == '\0') return bytes_read;
                        
                        bytes_read++;
                        src_stream++;
                    }
                }
            } else if (status == 0) {
                return bytes_read - 1;
            }
        }
    }

    // Erro Crítico
    RuntimeErrorCtx* err = GetRuntimeError(); // FUN_1009dd1d
    if (err) err->code = 0x2A; // Erro: Buffer overflow ou I/O
    return -1;
}
```