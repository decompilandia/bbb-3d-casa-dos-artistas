# Relatório de Análise de Função Descompilada

### 1. Identificação
*   **Nome Provável:** `CreateAudioStream` ou `InitializeSoundChannel`
*   **Classe/Contexto:** Sistema de áudio FMOD (baseado nas strings de erro internas).
*   **Endereço:** `0x100EEE1F`

### 2. Parâmetros
*   **`param_1`**: Analisando o offset `puVar3[3]`, este parâmetro é armazenado diretamente na estrutura. Inferência: Trata-se de um identificador de som, buffer de dados ou *sample rate*.

### 3. Estruturas e Globais (Offsets)
A função aloca um bloco de memória de tamanho `0x3c` (60 bytes) e o preenche. Isso sugere uma estrutura de dados interna.

**Estrutura Inferida (`AudioChannel` ou `SoundInstance`):**
*   **Offset 0x00 (___):** Flag de Estado (iniciada como 0).
*   **Offset 0x04 (___):** Ponteiro/Dado 1 (Origem 1).
*   **Offset 0x08 (___):** Ponteiro/Dado 2 (Origem 2).
*   **Offset 0x0C (___):** Parâmetro de entrada (`param_1`).
*   **Offset 0x10 (___):** Dado Estático 1.
*   **Offset 0x14 (___):** Dado Estático 2.
*   **Offset 0x18 (___):** Handle do Canal / Ponteiro 1.
*   **Offset 0x1C (___):** Ponteiro de Buffer/Posição Atual.
*   **Offset 0x20-0x28 (___):** Variáveis de controle/buffer.
*   **Offset 0x2C (___):** Handle do Canal / Ponteiro 2.
*   **Offset 0x30-0x38 (___):** Variáveis de controle/buffer.
*   **Tamanho Total:** 60 bytes (0x3C).

**Globais Identificados:**
*   **`DAT_101586d4`**: Trata-se de um **Array Global de Ponteiros** (Lista de canais ativos). O loop final percorre este array procurando uma posição livre (valor 0) para inserir o novo ponteiro.
*   **`DAT_101234xx`**: Variáveis globais (provavelmente configurações ou ponteiros estáticos do sistema de áudio) copiadas para a estrutura.

### 4. Passo a Passo da Execução
1.  **Leitura de Globais:** Carrega valores de configuração globais (`DAT_10123428`, `DAT_10123424`).
2.  **Alocação:** Chama `FUN_100d25e1` (inferência: `AllocMem` ou `calloc`) para reservar 60 bytes. Se falhar, retorna nulo.
3.  **Inicialização da Estrutura:** Preenche os campos da estrutura com zeros, globais e o parâmetro recebido.
4.  **Validação de Dependência 1:** Chama `FUN_100d244c` com o primeiro dado global. Se falhar (retornar 0), pula para limpeza. Se sucesso, armazena o resultado e calcula ponteiros derivados.
5.  **Validação de Dependência 2:** Chama `FUN_100d244c` novamente com o segundo dado global. Se falhar, pula para limpeza.
6.  **Verificação de Sistema:** Chama `FUN_100ce9ae` (inferência: `IsSystemActive` ou `AcquireHardware`). Se falhar, limpa tudo.
7.  **Registro Global:** Executa um loop `do-while` varrendo o array global `DAT_101586d4` (início) até `0x10158754` (limite).
    *   Procura uma posição vazia (null).
    *   Insere o ponteiro da estrutura criada.
    *   Retorna o ponteiro.
8.  **Limpeza (Cleanup):** Se qualquer etapa falhar, chama `FUN_100eef07` (inferência: `FreeObject` ou `Destructor`) para liberar memória e retorna nulo.

### 5. Chamadas Importantes
*   **`FUN_100d25e1`**: Função de alocação de memória (`malloc`/`new`).
*   **`FUN_100d244c`**: Função de configuração ou validação (possivelmente abertura de stream FMOD ou verificação de handle).
*   **`FUN_100ce9ae`**: Verificação de disponibilidade ou inicialização de subsistema.
*   **`FUN_100eef07`**: Destrutor/Função de liberação de memória.

### 6. Pseudocódigo Limpo
```c
void* CreateAudioStream(int config_param) {
    // Estrutura interna de 60 bytes
    AudioStream* stream = AllocMemory(0x3C);

    if (stream == NULL) return NULL;

    // Inicialização básica
    stream->status = 0;
    stream->global_config_a = GLOBAL_AUDIO_CONFIG_A; // DAT_10123424
    stream->global_config_b = GLOBAL_AUDIO_CONFIG_B; // DAT_10123428
    stream->user_param = config_param;
    stream->static_val_1 = GLOBAL_STATIC_1; // DAT_1012342c
    stream->static_val_2 = GLOBAL_STATIC_2; // DAT_10123430

    // Primeira etapa de configuração
    int handle1 = InitializeAudioComponent(stream->global_config_a);
    stream->handle_1 = handle1;

    if (handle1) {
        stream->current_ptr_1 = stream->global_config_a + handle1;
        stream->field_1 = handle1;
        stream->field_2 = handle1;

        // Segunda etapa de configuração
        int handle2 = InitializeAudioComponent(stream->global_config_b);
        stream->handle_2 = handle2;

        if (handle2) {
            stream->current_ptr_2 = stream->global_config_b + handle2;
            stream->field_3 = handle2;
            stream->field_4 = handle2;

            // Validação final do sistema
            if (IsAudioSystemReady()) {
                // Tentativa de registrar na lista global
                for (int i = 0; i < MAX_CHANNELS; i++) {
                    if (Global_Channel_List[i] == NULL) {
                        Global_Channel_List[i] = stream;
                        return stream;
                    }
                }
                // Lista cheia, retorna o objeto mas não registrou (comportamento original)
                return stream;
            }
        }
    }

    // Falha: Limpeza e retorno nulo
    DestroyAudioStream(stream);
    return NULL;
}
```