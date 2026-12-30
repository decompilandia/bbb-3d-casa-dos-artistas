# Relatório de Análise de Função Descompilada

## Identificação
*   **Nome Provável:** `LoadSoundSample` (Inferido)
*   **Endereço:** `FUN_1008ad6c`
*   **Origem:** Biblioteca de áudio/mídia (provavelmente `b3dsound.dll` ou similar do ambiente Blitz3D).

## Parâmetros
1.  `param_1` (int): Identificador do dispositivo ou contexto de áudio (Sound Device).
2.  `param_2` (char *): Caminho do arquivo de som ou buffer de dados.
3.  `param_3` (uint): Flags de controle (ex: formato, modo de carga).
4.  `param_4` (uint): Tamanho dos dados (se carregando da memória).

## Passo a Passo da Execução
1.  **Verificação de Estado:** Verifica se o sistema de áudio está ativo (`PTR_DAT_100e885c`). Se inativo, define erro global `2` e falha.
2.  **Validação de Entrada:** Se `param_2` (arquivo) for nulo, define erro global `14` e falha.
3.  **Carregamento Inicial:** Tenta carregar o arquivo/dados via `FUN_10092077`. Falha define erro `9`.
4.  **Roteamento de Formato:**
    *   Verifica flags em `param_3` para determinar o formato.
    *   Tenta identificar o formato chamando funções de verificação (`FUN_10091380`, `FUN_100909f6`, etc.).
    *   Se identificado, processa e retorna o handle de som.
5.  **Tratamento de Formato Desconhecido (Fallback):**
    *   Se o formato não for reconhecido, assume dados brutos (RAW/PCM).
    *   Detecta a taxa de amostragem e canais.
    *   Cria um buffer de áudio default.
    *   Copia os dados do arquivo para o buffer.
    *   Configura parâmetros de replicação (loop, volume).
6.  **Finalização:** Retorna o ponteiro/handle para o objeto de som carregado ou 0 em caso de erro.

## Globais e Estruturas (Inferido)
*   **`DAT_100feaf4`**: Variável global de status do último erro (LastError).
    *   Erros mapeados: 2 (Sistema inativo), 9 (Falha carga), 10 (Formato desconhecido), 11 (Buffer inválido), 12 (Memória insuficiente), 14 (Parâmetro nulo).
*   **Estrutura de Som (Handle `iVar1`):**
    *   Offset `+0x13c`: Flags de formato (ex: bit 0x40 indica formato especial/comprimido).
    *   Offset `+0x10c`: Taxa de amostragem (Sample Rate).
    *   Offset `+0x142`: Flag de loop.
    *   Offset `+0x144`: Tamanho do buffer ou duração.

## Chamadas Importantes
*   `FUN_10092077`: Abertura do arquivo/stream.
*   `FUN_10091380`, `FUN_100909f6`, `FUN_100946a8`: Verificadores de formato (WAV, OGG, etc.).
*   `FUN_1008ab90`: Criação de objeto de som vazio.
*   `FUN_10076d50`: Leitura de dados para o buffer.
*   `FUN_10092475`: Configuração de parâmetros de amostra.

## Pseudocódigo Limpo

```c
int LoadSoundSample(int device, char *filepath, uint flags, uint size) {
    int sound_handle;
    uint stream_handle;
    
    // Verifica se o sistema está pronto
    if (!IsAudioSystemActive()) {
        GlobalErrorCode = 2;
        return 0;
    }
    
    // Verifica se o caminho foi fornecido
    if (filepath == NULL) {
        GlobalErrorCode = 14;
        return 0;
    }
    
    // Tenta abrir o stream do arquivo
    stream_handle = OpenStream(filepath, flags, size);
    
    if (stream_handle == 0) {
        GlobalErrorCode = 9; // Erro de abertura
        return 0;
    }
    
    GlobalErrorCode = 10; // Código inicial "Formato Desconhecido"
    
    // Tenta carregar reconhecendo o formato (WAV, OGG, etc)
    if ((flags & FLAG_FORCE_RAW) == 0) {
        sound_handle = TryLoadKnownFormat(device, stream_handle, flags);
        
        // Se conseguiu carregar formato identificado
        if (sound_handle != 0) {
            GlobalErrorCode = 0;
            
            // Tratamento especial para formatos comprimidos (Flag 0x40)
            if (IS_COMPRESSED_FORMAT(sound_handle)) {
                 if (flags & FLAG_SPECIAL_COMPRESSION) {
                     // Descomprime ou processa buffer especial
                     ProcessSpecialBuffer(sound_handle);
                     return sound_handle;
                 }
            }
            return sound_handle;
        }
    }
    
    // Se falhou ou formato não identificado, trata como RAW (PCM)
    SeekStream(stream_handle, 0, 2); // Seek End
    uint raw_size = GetStreamLength(stream_handle);
    SeekStream(stream_handle, 0, 0); // Seek Start
    
    if (raw_size == 0) {
        GlobalErrorCode = 11;
        CloseStream(stream_handle);
        return 0;
    }
    
    // Ajusta tamanho baseado em flags de canal
    uint sample_count = raw_size;
    if (flags & FLAG_STEREO) sample_count >>= 1;
    if (flags & FLAG_16BIT) sample_count >>= 1;
    
    // Cria buffer padrão (22KHz, 8-bit default inferido)
    sound_handle = CreateSoundBuffer(device, sample_count, flags, 44100);
    
    // Preenche o buffer com os dados do arquivo
    const char *source_name = (flags & FLAG_MEMORY_LOAD) ? "[Memory]" : filepath;
    ReadDataIntoBuffer(sound_handle, source_name);
    
    // Configura propriedades finais (Rate, Volume)
    ConfigureSample(sound_handle, stream_handle, sample_count);
    
    CloseStream(stream_handle);
    return sound_handle;
}
```