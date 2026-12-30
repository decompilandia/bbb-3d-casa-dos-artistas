# Relatório de Análise de Função Descompilada

## 1. Identificação
- **Nome Provável:** `GetAssetInfo` (Obter Informação de Recurso) ou `ResolveAssetPath` (Resolver Caminho de Recurso).
- **Classe/Contexto:** Gerenciador de Arquivos ou Sistema de Cache de Recursos do motor Blitz3D.
- **Endereço:** `FUN_1009d4ec`.

## 2. Assinatura e Parâmetros
```c
char* GetAssetInfo(char* path_or_key, char* out_string_buffer, Vector3* out_vector, int* out_int_value)
```
- **`param_1` (Entrada):** String contendo o caminho do arquivo ou chave de pesquisa.
- **`param_2` (Saída):** Buffer de string (tamanho mínimo 2 bytes). Retorna a string resultante ou "C" em caso de cache.
- **`param_3` (Saída - Opcional):** Ponteiro para estrutura vetorial (provavelmente 3 floats/ints, 6 bytes). Retorna posição ou escala.
- **`param_4` (Saída - Opcional):** Ponteiro para inteiro (4 bytes). Retorna flags ou tipo de arquivo.

## 3. Passo a Passo da Execução
1.  **Verificação Nula:** Se `param_1` é nulo, retorna imediatamente `NULL`.
2.  **Checagem de Cache ("C"):** Verifica se a string de entrada é exatamente `"C"`.
    - Se verdadeiro: Escreve `"C"` no buffer de saída (`param_2`).
    - Zera as estruturas de saída `param_3` e `param_4`, se existirem.
    - Retorna o buffer de saída. (Inferência: "C" indica uma operação de *Cache* ou *Cancelamento*).
3.  **Verificação de Validade:** Usa `strcmp` para comparar a entrada com duas strings globais.
    - Se a entrada **não** for igual a nenhuma das duas strings de validação, entra em um bloco de processamento pesado:
        - Chama uma função recursiva/interna (`FUN_1009d629`) para processar o caminho.
        - Se falhar em encontrar o recurso, retorna `NULL`.
        - Atualiza uma referência global `_DAT_10133334`.
        - Copia o caminho processado para uma string global de contexto.
        - Se o caminho final estiver vazio, usa uma string padrão global.
4.  **Preenchimento de Saída:**
    - Se `param_3` (vetor) for válido, copia dados de uma global (`DAT_1013332c`, 6 bytes).
    - Se `param_4` (inteiro) for válido, copia dados de uma global (`DAT_10133334`, 4 bytes).
    - Copia a string resultante final para o buffer de saída (`param_2`).
5.  **Retorno:** Retorna o ponteiro da string resultante processada.

## 4. Globais e Estruturas (Offsets)
- **`DAT_10114320`**: String global estática (Inferência: Caminho base ou "string vazia" padrão do sistema).
- **`DAT_1011429c`**: String global de validação (Inferência: String vazia `""` ou caminho raiz do projeto).
- **`DAT_1013332c`**: Buffer global (6 bytes). Inferência: Estrutura `Vector3B` (coordenadas comprimidas ou short[3]).
- **`DAT_10133334`**: Inteiro global (4 bytes). Inferência: `LastResult` ou `AssetID`.
- **Estrutura `param_3`**: Tamanho real usado é 6 bytes (3 words), não o tamanho padrão de um float[3] (12 bytes).

## 5. Chamadas Importantes
- **`_strcmp`**: Comparação de strings para validação de estado.
- **`FUN_1009d629`**: (Inferência) `ParseAssetPath` ou `ValidatePath`. Processa a string de entrada.
- **`FUN_100a647a`**: (Inferência) `InitAssetContext` ou `PopulateAssetData`. Carrega dados para a estrutura global.
- **`FUN_10099c40`**: (Inferência) `MemCopy` ou `GetData`. Copia dados de estruturas globais para os ponteiros de saída.
- **`FUN_100a41f0`**: (Inferência) `StringCopy` ou `AssignString`. Atribui o valor final ao buffer de retorno.

## 6. Pseudocódigo Limpo
```c
char* GetAssetInfo(char* input_path, char* out_buffer, Vector3B* out_vector, int* out_value) {
    // Buffer local para processamento
    char local_buffer[136]; 

    // Caso 1: Entrada nula
    if (input_path == NULL) {
        return NULL;
    }

    // Caso 2: Verifica se é o token de Cache "C"
    if (input_path[0] == 'C' && input_path[1] == '\0') {
        out_buffer[0] = 'C';
        out_buffer[1] = '\0';
        
        if (out_vector != NULL) {
            memset(out_vector, 0, 6); // Zera vetor
        }
        if (out_value != NULL) {
            *out_value = 0; // Zera inteiro
        }
        return out_buffer;
    }

    // Caso 3: Processamento de caminho novo
    // Compara com strings globais de estado (ex: caminho vazio ou estado atual)
    if (strcmp(GLOBAL_EMPTY_STRING, input_path) != 0 && 
        strcmp(GLOBAL_ROOT_STRING, input_path) != 0) {
        
        // Tenta resolver o caminho
        if (ParsePath(local_buffer, input_path) == 0 || 
            LoadAssetData(local_buffer, &GLOBAL_ASSET_STRUCT, local_buffer) == 0) {
            return NULL; // Falha ao carregar
        }

        // Atualiza globais de contexto
        GLOBAL_LAST_RESULT = GLOBAL_ASSET_ID;
        UpdateGlobalPath(&GLOBAL_PATH, local_buffer);
        
        // Fallback para caminho vazio
        if (input_path[0] == '\0') {
            input_path = GLOBAL_PATH;
        }
        SetGlobalCurrentPath(input_path);
    }

    // Preenche estruturas de saída com dados das globais
    if (out_vector != NULL) {
        MemCopy(out_vector, &GLOBAL_ASSET_STRUCT, 6);
    }
    if (out_value != NULL) {
        MemCopy(out_value, &GLOBAL_LAST_RESULT, 4);
    }

    // Retorna string final
    StringCopy(out_buffer, &GLOBAL_PATH);
    return &GLOBAL_PATH;
}
```

## 7. Inferências e Observações
- A função parece centralized um sistema de recursos onde `"C"` serve como um marcador de estado (provavelmente "Cached" ou "Clear").
- O uso de uma variável local de 136 bytes (`local_8c`) sugere manipulação de caminhos de arquivo (limitados a ~128 caracteres + header).
- O tratamento de `param_3` como 6 bytes sugere uma estrutura específica do Blitz3D, possivelmente coordenadas de grid em inteiros curtos (short), e não floats convencionais.
- A função sobrescreve variáveis globais indicando que o sistema não é *thread-safe* e depende de um estado global ("Singleton") para passar dados entre funções.