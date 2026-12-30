### Relatório de Análise de Função Descompilada

#### 1. Identificação
*   **Nome Provável:** `System_SetEnv` ou `SetEnvironmentVariable`.
*   **Motivo:** A função manipula uma string de entrada no formato `CHAVE=VALOR` (procura pelo caractere `=`), armazena ponteiros em uma lista global e seemingly atualiza o ambiente do sistema ou de uma máquina virtual interna do Blitz3D.

#### 2. Parâmetros
*   `param_1` (char*): String de entrada contendo a definição da variável (ex: "NOME_JOGO=Blitz").
*   `param_2` (int): Flag booleana. Quando verdadeiro (1), indica que a alteração deve ser propagada para o sistema host ou ambiente externo.

#### 3. Passo a Passo Lógico
1.  **Validação de Entrada:** Verifica se `param_1` é nulo. Retorna erro (`-1`) se for.
2.  **Parsing:** Procura o caractere separador `'='` (hex `0x3D`) na string.
    *   Se não encontrar, ou se o separador estiver no início da string (sem chave), retorna erro (`-1`).
3.  **Verificação de Lista Global:** Verifica se a lista global de variáveis (`DAT_101333e8`) está inicializada.
    *   Caso não esteja, tenta inicializá-la.
    *   Se `param_2` for falso e a lista de chaves (`DAT_101333f0`) não existir, cria as estruturas iniciais via `_malloc`.
4.  **Busca/Inserção:**
    *   Calcula um hash ou índice baseado na chave (texto antes do `=`).
    *   Se a entrada já existe:
        *   Se tiver valor (não é apenas uma chave vazia), sobrescreve o ponteiro.
        *   Se `bVar7` for verdadeiro (indicando remoção/liberação), limpa a memória antiga e remove a entrada da lista (realocando/movendo os ponteiros seguintes).
    *   Se a entrada é nova:
        *   Realoca a lista global para aumentar a capacidade.
        *   Insere o ponteiro da nova string na lista.
5.  **Propagação Externa:** Se `param_2` (flag de update) for verdadeiro:
    *   Aloca uma nova string para o valor.
    *   Chama uma função de callback apontada por `DAT_1010021c` (provavelmente `putenv` ou similar).
    *   Libera a memória temporária.

#### 4. Globais e Estruturas
*   `DAT_101333e8` (int**): Ponteiro global para a lista de strings de ambiente (Vetor dinâmico de `char*`). Representa o "Ambiente" do script BBB.
*   `DAT_101333f0` (undefined4*): Segunda lista global, possivelmente uma lista de chaves ou tabela de símbolos auxiliar.
*   `DAT_1010021c` (Func Pointer): Ponteiro para função externa. **Inferência:** Provavelmente aponta para uma função como `_putenv` ou um callback da engine Blitz (`bbSetEnv`).
*   **Offsets:**
    *   A lista trata-se de um array simples.
    *   `piVar3[iVar2]` acessa o elemento no índice calculado.
    *   `iVar2 * 4 + 8` sugere o cálculo de tamanho para alocação: `(índice * sizeof(int)) + overhead`.

#### 5. Chamadas Importantes
*   `FUN_100a9845`: Equivalente a `strchr` (encontra caractere).
*   `FUN_100a7e50`: Calcula o índice/hash da chave na lista.
*   `FUN_1009d748`: Equivalente a `realloc` (redimensiona memória).
*   `FUN_1009a7ab`: Equivalente a `free` (libera memória).
*   `FUN_100a41f0`: Equivalente a `strcpy` (copia string).
*   `(*DAT_1010021c)(...)`: Chamada de função externa para setar variável no sistema.

#### 6. Pseudocódigo Limpo
```c
int SetEnvironmentVariable(char* command_str, int update_system) {
    char* separator;
    int index;
    int** env_list_ptr = &GLOBAL_ENV_LIST; // DAT_101333e8
    bool is_empty_value;

    // Validação básica
    if (command_str == NULL) return -1;

    // Procura por '=' (0x3D)
    separator = strchr(command_str, '=');
    if (separator == NULL || separator == command_str) return -1;

    // Verifica se o valor está vazio (ex: "CHAVE=")
    is_empty_value = (separator[1] == '\0');

    // Inicialização preguiçosa da lista global
    if (*env_list_ptr == NULL) {
        if (update_system == 0 && GLOBAL_KEY_LIST == NULL) {
             // Aloca vetores iniciais
             *env_list_ptr = malloc(4);
             GLOBAL_KEY_LIST = malloc(4);
             if (!*env_list_ptr) return -1;
        } else {
             // Verifica erro de sistema
             if (CheckSystemError() != 0) return -1;
        }
    }

    // Busca o índice da variável baseado na chave
    index = GetKeyIndex(command_str, (int)(separator - command_str));

    // Lógica de Inserção/Remoção
    if (index < 0 || (*env_list_ptr)[index] == 0) {
        // Inserir novo
        if (!is_empty_value) {
            *env_list_ptr = realloc(*env_list_ptr, index * 4 + 8);
            (*env_list_ptr)[index] = (int)command_str; // Armazena ponteiro
        }
    } else {
        // Atualizar ou Remover
        if (is_empty_value) {
            free((*env_list_ptr)[index]);
            // Shift na lista para remover buraco
            for (int* ptr = &(*env_list_ptr)[index]; *ptr != 0; ptr++) {
                *ptr = *(ptr + 1);
            }
            realloc(*env_list_ptr, ...);
        } else {
            (*env_list_ptr)[index] = (int)command_str;
        }
    }

    // Propaga para o sistema host se requisitado
    if (update_system != 0) {
        char* val_buffer = malloc(strlen(command_str) + 2);
        if (val_buffer) {
            strcpy(val_buffer, command_str);
            // Ajusta terminador nulo pós igual
            // ...
            // Chama putenv ou callback externo
            EXTERNAL_FUNC_PTR(val_buffer, ...);
            free(val_buffer);
        }
    }

    return 0;
}
```