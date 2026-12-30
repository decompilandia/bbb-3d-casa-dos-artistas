# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `ParseUrlHostAndPort`
*   **Origem:** Executável de jogo Blitz3D (Casa dos Artistas/BBB3D).
*   **Endereço:** `0x100eebff`

## 2. Parâmetros
*   `param_1` (`const char*`): **URL de entrada**. Espera-se uma string começando com "http://".
*   `param_2` (`char*`): **Buffer de saída para o Host**.
*   `param_3` (`int`): **Tamanho do buffer do Host**.
*   `param_4` (`int*`): **Ponteiro de saída para a Porta**. Armazena o valor numérico da porta.
*   `param_5` (`char*`): **Buffer de saída para o Caminho/Recurso**.
*   `param_6` (`int`): **Tamanho do buffer do Caminho**.

## 3. Dependências e Globais
*   **Strings Globais:**
    *   `s_http____1011ba94`: "http://"
    *   `s_http____1011ba8c`: "https://" (ou variante maiúscula)
    *   `DAT_10123468`: String vazia (`""`) usada como fallback.
*   **Funções Auxiliares (Inferidas):**
    *   `FUN_100d1d6c(str1, str2, n)`: Provavelmente `strnicmp` (comparação de strings insensível a caso).
    *   `FUN_100d1c30(str)`: Provavelmente `strlen` (tamanho da string).
    *   `FUN_100d1c5b(dest, src, n)`: Provavelmente `strncpy` ou `memcpy`.
    *   `FUN_1009a91f(str)`: Provavelmente `atoi` (conversão de string para inteiro).
    *   `FUN_1009e11a(char, flags)`: Verificação de caractere (similar a `isspace` ou `isalnum`).
*   **Dados Globais:**
    *   `DAT_10114660`: Controle de versão/flag de execução.
    *   `PTR_DAT_1011466c`: Ponteiro para tabela de classificação de caracteres (ctype).

## 4. Passo a Passo da Execução
1.  **Validação de Protocolo:** Verifica se a URL começa com "http://" ou "https://". Se não for um destes, retorna 0 (falha).
    *   *Nota:* O código ignora o resultado da verificação de "https" na condição lógica original (devido a erro de descompilação ou lógica interna específica), assumindo apenas a remoção do prefixo.
2.  **Extração do Host:** Avança o ponteiro 7 caracteres (tamanho de "http://"). Percorre a string até encontrar `:`, `/` ou fim da string (`\0`) para isolar o nome do host.
3.  **Validação de Buffer:** Verifica se o host extraído cabe no buffer fornecido (`param_3`). Se não couber, retorna 0.
4.  **Cópia do Host:** Copia o nome do host para o buffer `param_2` e garante terminação nula.
5.  **Análise da Porta:**
    *   Se o caractere seguinte for fim de string ou `/`, define a porta padrão **80** (0x50 em hexadecimal).
    *   Se houver `:`, lê os dígitos numéricos seguintes, converte para inteiro (`atoi`) e armazena em `*param_4`.
6.  **Extração do Caminho (Path):**
    *   Se não houver mais caracteres, copia string vazia para `param_5` e retorna sucesso.
    *   Se houver caracteres (o bloco `if (uVar5 == 0)`), calcula o tamanho restante.
    *   Realiza uma varredura reversa (do fim para o início) para encontrar o último caractere válido (ignorando espaços ou quebras de linha no final da string).
    *   Copia o caminho "limpo" para `param_5`.

## 5. Pseudocódigo Limpo

```c
int ParseUrlHostAndPort(const char* url, char* out_host, int host_max_size, int* out_port, char* out_path, int path_max_size) {
    char buffer_numerico[256];
    char* cursor;
    char* fim_token;
    int tamanho;
    int porta;

    // 1. Verifica prefixo "http://" (ignora https na lógica original aparente)
    if (strnicmp(url, "http://", 7) != 0 && strnicmp(url, "https://", 7) != 0) {
        return 0; // URL inválida
    }

    // Pula o protocolo
    cursor = (char*)url + 7;

    // 2. Encontra o fim do Host (até :, / ou fim)
    fim_token = cursor;
    while (*fim_token != '\0' && *fim_token != ':' && *fim_token != '/') {
        fim_token++;
    }

    // Verifica espaço no buffer
    if ((fim_token - cursor) >= host_max_size) {
        return 0;
    }

    // Copia Host
    strncpy(out_host, cursor, fim_token - cursor);
    out_host[fim_token - cursor] = '\0';

    // 3. Processa Porta
    if (*fim_token == '\0' || *fim_token == '/') {
        *out_port = 80; // Porta padrão HTTP
    } else {
        // Pula os ':'
        fim_token++;
        
        // Lê dígitos da porta
        int i = 0;
        while (*fim_token >= '0' && *fim_token <= '9') {
            buffer_numerico[i++] = *fim_token++;
        }
        buffer_numerico[i] = '\0';
        
        *out_port = atoi(buffer_numerico);
    }

    // 4. Processa Caminho (Path)
    if (*fim_token == '\0') {
        strcpy(out_path, "");
        return 1;
    }

    // Se sobraram caracteres, processa o caminho
    // (Nota: A lógica original contém checagens complexas de caracteres válidos)
    
    // Calcula tamanho do caminho disponível
    tamanho = strlen(fim_token);
    if (path_max_size <= tamanho) {
        return 0; 
    }

    // Inferido: Copia o caminho, removendo caracteres inválidos do final (trim)
    // O código original itera de trás para frente para encontrar o fim válido
    char* inicio_path = fim_token;
    char* fim_path = fim_token + tamanho - 1;

    while (fim_path > inicio_path) {
        // Se for caractere de espaço/controle, para
        if (!isalnum(*fim_path)) break; // Simplificação de FUN_1009e11a
        fim_path--;
    }

    strncpy(out_path, inicio_path, fim_path - inicio_path + 1);
    out_path[fim_path - inicio_path + 1] = '\0';

    return 1; // Sucesso
}
```

## 6. Notas e Inferências
*   **Porta Padrão:** O valor `0x50` (80 decimal) confirma que se trata de uma função de parsing HTTP.
*   **Lógica Condicional:** Houve uma inferência sobre a estrutura `if (uVar5 == 0)`. Ghidra identificou uma verificação de tipo de caractere (ctype) que provavelmente serve para ignorar espaços em branco ou caracteres de controle no final da URL durante a extração do caminho.
*   **Buffer Overflow:** A função verifica os tamanhos dos buffers de saída (`param_3`, `param_6`), o que indica uma implementação relativamente segura para a época.