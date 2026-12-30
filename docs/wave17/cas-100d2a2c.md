# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `CreateAudioChannel` (ou `AllocSoundChannel`)
*   **Código Original (Inferido):** Função responsável por criar e inicializar uma estrutura de canal de áudio, alocando memória e configurando diferentes tipos de fonte sonora (arquivo, memória, streaming).

## 2. Parâmetros
*   `param_1` (int): Identificador da fonte sonora (Handle/Filename Pointer). Pode ser um handle de arquivo aberto ou um ponteiro para dados em memória.
*   `param_2` (char): **Tipo de Carregamento**.
    *   `0`: Carregar de arquivo (padrão Blitz3D).
    *   `1`: Carregar de memória (buffer estático).
    *   `2`: Carregar via CallBack (streaming customizado).
    *   `3`: Carregar de arquivo com buffer maior (Streaming/MP3).
*   `param_3` (int): Tamanho dos dados (usado apenas no modo 1).

## 3. Passo a Passo da Execução
1.  **Validação Inicial**: Verifica se `param_1` (fonte) é válido. Se não, retorna nulo.
2.  **Alocação**: Tenta alocar um bloco de memória de tamanho `0x38` (56 bytes) para a estrutura do canal. Falha se retornar nulo.
3.  **Inicialização Padrão**: Define o estado inicial da estrutura (`loop` inativo, flags padrão, ponteiros nulos).
4.  **Desvio por Tipo (`param_2`)**:
    *   **Caso 0 (Arquivo)**: Abre o arquivo (`FUN_1009cc11`), obtém o tamanho total (`FUN_1009c946`), posiciona o cursor no início e define o modo como "arquivo padrão".
    *   **Caso 1 (Memória)**: Valida se o tamanho (`param_3`) é maior que 0. Atribui o ponteiro dos dados e o tamanho diretamente à estrutura.
    *   **Caso 2 (CallBack)**: Verifica se os ponteiros de função globais de callback estão definidos. Executa a rotina de abertura e obtenção de tamanho através dos callbacks virtuais.
    *   **Caso 3 (Streaming)**: Abre o arquivo, aloca um buffer extra grande (`0x800` bytes), configura flags de streaming e retorna.
5.  **Tratamento de Erros**: Se a alocação ou abertura falhar em algum modo, chama uma função de limpeza/erro (`FUN_100d2588`) passando um código de erro específico (`uVar3`).

## 4. Globais e Estruturas (Inferido)
**Estrutura do Canal (Tamanho: 0x38 bytes / 14 ints)**

| Offset (Hex) | Offset (Array) | Tipo Provável | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 0x00 | [0] | int | `source_type` | Tipo da fonte (0=File, 1=Mem, 2=CB, 3=Str). |
| 0x04 | [1] | int* | `file_handle` | Handle do arquivo aberto (se aplicável). |
| 0x08 | [2] | void* | `data_ptr` | Ponteiro para dados ou buffer de stream. |
| 0x0C | [3] | int | `status` | Status atual (0 = Pronto/Parado). |
| 0x10 | [4] | int | `callback_handle` | Handle específico para callbacks (Modo 2). |
| 0x14 | [5] | int | `data_size` | Tamanho total dos dados de áudio. |
| 0x18 | [6] | int | `stream_read_pos` | Posição de leitura (Streaming). |
| 0x1C | [7] | int | `is_streaming` | Flag (1 se for streaming/encadeado). |
| 0x20 | [8] | int | `flag_1` | Flag de estado (Setado para 1). |
| 0x24 | [9] | int | `unk_24` | Variável de controle (Streaming). |
| 0x28 | [10] | int | `unk_28` | Variável de controle. |
| 0x2C | [11] | int | `unk_2C` | Reservado/Padding. |
| 0x30 | [12] | int | `unk_30` | Reservado/Padding. |
| 0x34 | [13] | int | `unk_34` | Inicializado como -1. |

## 5. Chamadas Importantes
*   `FUN_100d25e1`: **`MemoryAlloc`** (Alocador de memória do sistema).
*   `FUN_1009cc11`: **`FileOpen`** (Abertura de arquivo do sistema Blitz).
*   `FUN_1009c946`: **`FileLength`** (Obtenção do tamanho do arquivo).
*   `FUN_1009b2b5`: **`FileSeek`** (Posicionamento do cursor do arquivo).
*   `DAT_1013a870`/`DAT_1013a87c`: Funções de callback registradas para drivers customizados.
*   `FUN_100d2588`: **`RaiseError`** ou `FreeAndReportError` (Libera memória e registra erro).

## 6. Pseudocódigo Limpo

```c
struct AudioChannel {
    int type;
    FILE* file;
    void* buffer;
    int status;
    void* callback_obj;
    int length;
    int stream_pos;
    int is_stream;
    int flags;
    // ... padding ...
};

AudioChannel* CreateAudioChannel(int source_id, char type, int size) {
    if (source_id == 0) return NULL;

    // Aloca estrutura do canal (56 bytes)
    AudioChannel* channel = AllocMemory(sizeof(AudioChannel));
    
    if (channel == NULL) {
        SetError(12); // Erro de memória
        return NULL;
    }

    // Inicialização padrão
    channel->unk_34 = -1;
    channel->type = type;
    channel->is_stream = 0;
    channel->flags = 1;
    channel->status = READY;
    // Zera outros campos...

    switch (type) {
        case TYPE_FILE: // 0
            channel->file = OpenFile(source_id, "rb");
            if (channel->file) {
                FileSeek(channel->file, 0, SEEK_END);
                channel->length = FileLength(channel->file);
                FileSeek(channel->file, 0, SEEK_SET);
                return channel;
            }
            // Erro 0x108 (264) - Falha ao abrir arquivo
            ReportError(channel, 0x108);
            break;

        case TYPE_MEMORY: // 1
            if (size > 0) {
                channel->buffer = (void*)source_id; //source_id é o ponteiro
                channel->status = 0;
                channel->length = size;
                return channel;
            }
            // Erro 0x130 (304) - Tamanho inválido
            ReportError(channel, 0x130);
            break;

        case TYPE_CALLBACK: // 2
            if (OpenCallback != NULL) {
                channel->callback_obj = OpenCallback(source_id);
                if (channel->callback_obj) {
                    SeekCallback(channel->callback_obj, 0, 2);
                    channel->length = GetLenCallback(channel->callback_obj);
                    SeekCallback(channel->callback_obj, 0, 0);
                    return channel;
                }
            }
            // Erro 0x142 (322) - Falha no callback
            ReportError(channel, 0x142);
            break;

        case TYPE_STREAMING: // 3
            channel->file = OpenFile(source_id, "rb");
            if (channel->file) {
                // Aloca buffer interno de stream (2048 bytes)
                channel->buffer = AllocMemory(0x800); 
                channel->stream_pos = 0;
                channel->status = 0;
                channel->is_stream = 1;
                
                // Calcula tamanho total
                FileSeek(channel->file, 0, 2);
                channel->length = FileLength(channel->file);
                FileSeek(channel->file, 0, 0);
                return channel;
            }
            // Erro 0x11a (282)
            ReportError(channel, 0x11a);
            break;

        default:
            return channel; // Tipo desconhecido retorna estrutura vazia?
    }

    return NULL;
}
```