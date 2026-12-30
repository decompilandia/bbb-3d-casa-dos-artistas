# Relatório de Análise de Função Descompilada

## 1. Nome Provável da Função
**Inferência:** `File_ReadLine` ou `Stream_ReadString`
**Justificativa:** A função lê dados de um fluxo (stream) para um buffer, gerencia caracteres de nova linha (`\n`, `\r\n` e `EOF` `\x1a`) e atualiza flags de estado do objeto de arquivo. O tratamento de `param_1` como um handle/inteiro de 32 bits com cálculo de offset de array sugere uma máquina virtual ou sistema deobjetos gerenciados característico do Blitz3D.

## 2. Parâmetros
*   `param_1` (uint): **Handle do Stream/Arquivo**. Dividido em índice de array (`>> 5`) e offset dentro da estrutura (`& 0x1f`).
*   `param_2` (char *): **Buffer de Destino**. Ponteiro para a string onde os dados lidos serão armazenados.
*   `param_3` (char *): **Parâmetro de Tamanho/Controle**. Originalmente o ponteiro para a variável de tamanho máximo de leitura ou string de formato.

## 3. Passo a Passo da Execução
1.  **Validação Inicial:** Verifica se `param_3` (buffer de tamanho/controle) é válido. Se nulo, retorna 0.
2.  **Resolução de Objeto:** Calcula o ponteiro da estrutura interna do arquivo (`piVar1` - DAT_1016a4a0) usando operações bit a bit em `param_1`.
3.  **Verificação de Estado:**
    *   Lê o byte de flags (`offset + 4`).
    *   Se a flag `0x02` (Indicando EOF/Fechado) estiver ativa, a função encerra imediatamente.
4.  **Flush de Caractere Pendente:**
    *   Verifica flags `0x48` (Estado de leitura anterior).
    *   Se houver um caractere pendente no buffer interno (`offset + 5`) diferente de `\n`, ele é escrito no buffer de saída.
    *   Limpa o buffer interno definindo-o como `10` (Lf).
5.  **Leitura de Dados:**
    *   Chama uma função externa (apontada por `DAT_101001ec`) para ler dados brutos do stream para `param_2`.
6.  **Tratamento de Erros:**
    *   Se a leitura falhar, verifica o código de erro (`DAT_10100188`).
    *   **Erro 5:** Define flag de erro "Input past end" (Erro clássico do Basic).
    *   **Erro 109 ('m'):** Retorna silenciosamente.
    *   **Outros erros:** Chama manipulador de exceção (`FUN_1009dcaa`).
7.  **Processamento de Buffer (Parsing de Nova Linha):**
    *   Varre o buffer lido caractere por caractere.
    *   **`EOF` (`\x1a`):** Marca a flag `0x02` (EOF) na estrutura do arquivo.
    *   **`CR` (`\r`):** Tenta detectar se é parte de um par `CRLF`.
        *   Verifica o próximo caractere.
        *   Se for `LF` (`\n`), converte para apenas `\n` no buffer (normalização Unix).
        *   Trata lógicas complexas de "put back" (retorno de caractere ao buffer) dependendo das flags `0x48`.
8.  **Finalização:** Retorna o número de bytes válidos processados no buffer.

## 4. Globais e Estruturas (Offsets Inferidos)
A estrutura do objeto Stream/File apontada indiretamente por `param_1` possui os seguintes campos inferidos:

| Offset | Tipo | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` | Ptr | `UnderlyingHandle` | Handle nativo passado para as funções de leitura do sistema. |
| `+4` | Byte | `StatusFlags` | Flags de estado. Valores推断: <br>`0x02`: EOF atingido.<br>`0x04`: Modo especial/CRLF detectado.<br>`0x08`: Modo Binário/Texto?<br>`0x40`: Flag de caminho/estado.<br>`0x80`: Flag de leitura ativa. |
| `+5` | Char | `LookaheadChar` | Buffer de caractere único para "putback" ou leitura antecipada (lookahead). |

**Ponteiros Globais:**
*   `DAT_1016a4a0`: Array global de estruturas de arquivos/streams do runtime.
*   `DAT_101001ec`: Ponteiro para função de leitura nativa (`read()`).
*   `DAT_10100188`: Ponteiro para função de obtenção de erro (`ferror()` ou `errno`).

## 5. Chamadas Importantes
*   `FUN_1009dd1d()`: Define o número de erro do sistema runtime (Provavelmente `SetErr`).
*   `FUN_1009dd26()`: Define o código de erro específico (ex: 5).
*   `FUN_1009dcaa()`: Lançador de exceções/tratador de erros fatal.
*   `FUN_100a402a()`: Função de manipulação de posição do arquivo (provavelmente `Seek` ou `Unget`).

## 6. Pseudocódigo Limpo (Reconstrução)

```c
int File_ReadLine(uint file_handle, char *out_buffer, char *size_or_ctrl) {
    FileStruct* file = GetFileObject(file_handle); // Acesso via DAT_1016a4a0
    if (size_or_ctrl == NULL) return 0;
    if (file == NULL) return 0;

    // Se flag EOF (0x02) ativa, não lê
    if ((file->StatusFlags & 0x02) != 0) return 0;

    // Gerenciamento de caractere pendente (Lookahead)
    if ((file->StatusFlags & 0x48) != 0 && file->LookaheadChar != '\n') {
        *(out_buffer++) = file->LookaheadChar;
        file->LookaheadChar = '\n'; // Limpa lookahead
        size_or_ctrl--; // Ajusta ponteiro/contador
    }

    // Chamada de leitura nativa
    int bytes_read = NativeRead(file->Handle, out_buffer, size_or_ctrl);

    if (bytes_read == 0) {
        int error = NativeGetError();
        if (error == 5) { // Erro "Input Past End"
            Runtime_SetError(9);
            Runtime_SetErrorValue(5);
        } else if (error != 0x6D) {
            ThrowRuntimeError(error);
        }
        return -1;
    }

    // Processamento de flags e parsing de newline
    char *cursor = out_buffer;
    char *end = out_buffer + bytes_read;

    // Lógica de normalização CR/CRLF
    while (cursor < end) {
        if (*cursor == '\r') {
            char next = *(cursor + 1);
            // Se for CR seguido de LF, remove CR
            if (next == '\n') {
                memmove(cursor, cursor + 1, end - cursor);
                end--;
            } else {
                // Lógica complexa de "putback" para CR isolado
                HandleIsolatedCR(file, cursor);
            }
        } else if (*cursor == '\x1a') { // EOF Marker
            file->StatusFlags |= 0x02; // Marca EOF
            break;
        }
        cursor++;
    }

    return (end - out_buffer);
}
```