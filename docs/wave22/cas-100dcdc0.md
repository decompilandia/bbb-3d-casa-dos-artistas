# Relatório de Análise de Função Descompilada

## 1. Identificação
- **Nome Provável**: `ParseAndSetupAudioHeader` (Processar e Configurar Cabeçalho de Áudio)
- **Origem**: Motor Blitz3D / Casa dos Artistas (arquivo `.bb` ou DLL do motor).
- **Objetivo**: Validar um cabeçalho de streaming de áudio (provavelmente MPEG), extrair parâmetros (taxa, canais, modo) e configurar o contexto de reprodução (`param_1`).

## 2. Parâmetros
1.  `param_1` (`int *`): **Contexto do Sistema de Áudio**. Estrutura principal mantida pelo motor.
2.  `param_2` (`char *`): **Buffer de Entrada**. Ponteiro para 4 bytes contendo o cabeçalho bruto do áudio.
3.  `param_3` (`undefined4 *`): **Saída (Opcional)**. Ponteiro para retornar a taxa de amostragem (Sample Rate).
4.  `param_4` (`int *`): **Saída (Opcional)**. Ponteiro para retornar o número de canais.
5.  `param_5` (`int *`): **Saída (Opcional)**. Ponteiro para retornar o tamanho do quadro (frame size) calculado.

## 3. Estruturas e Globais (Inferências)
### Estrutura de Contexto (`param_1`)
Offsets inferidos baseados no acesso `[índice]`:
- `[0x00]`: Tamanho do quadro final (Frame Size).
- `[0x03]`: Número de canais.
- `[0x04]`: Taxa de Bits (Bitrate) ou tamanho de quadro auxiliar.
- `[0x05]`: Campo auxiliar (usado em cálculo Layer II).
- `[0x06]`: Flag Mono/Stereo.
- `[0x07]`: Flag de ênfase ou extensão.
- `[0x08]` e `[0x09]`: Layer ID (1, 2 ou 3).
- `[0x0B]`: Índice de Taxa de Amostragem (Sampling Rate Index).
- `[0x0C]`: Índice de Taxa de Bits (Bitrate Index).
- `[0x0D]`: Padding activo.
- `[0x0E]`: Flag Private bit.
- `[0x0F]`: Mode Extension.
- `[0x10]`: Modo (Stereo, Joint, etc).
- `[0x11]`: Copyright.
- `[0x12]`: Original.
- `[0x13]`: Ênfase.
- `[0x14]`: Tamanho calculado para alocação.
- `[0xD97]`: Cabeçalho bruto armazenado.
- `[0x121F]`: Layer bloqueado/fixo do stream.

### Globais
- `DAT_1011f70c`: Tabela de Taxas de Bits (Bitrate Table).
- `DAT_1011f5cc`: Tabela de Sample Rates (Layer II).
- `DAT_1011f60c`: Tabela de Sample Rates (Layer III).

## 4. Passo a Passo da Execução
1.  **Leitura do Cabeçalho**: Lê 4 bytes de `param_2` e os une em um inteiro de 32 bits (`uVar6`).
2.  **Validação Sincronismo**: Verifica se os bytes correspondem a um quadro MPEG válido (sincronismo `0xFFE...`). Retorna falha se inválido.
3.  **Extração de Versão/Layer**: Extrai bits de versão e layer. Valida se é Layer II ou III (comum em jogos). Rejeita Layer I.
4.  **Cálculo de Canais**: Define se é Mono ou Stereo baseado nos flags do cabeçalho.
5.  **Índices de Taxa**: Extrai o índice de taxa de amostragem e taxa de bits (bitrate) do cabeçalho.
6.  **Lookup**: Busca os valores reais nas tabelas globais usando os índices extraídos.
7.  **Cálculo de Tamanho**: Aplica a fórmula padrão do MPEG Audio para calcular o tamanho do quadro: `FrameSize = (144 * Bitrate) / SampleRate + Padding`.
    - *Nota*: A constante `0x23280` (1440000) é usada para adequar a unidade (Bitrate está em kbps * 1000).
8.  **Atribuição**: Preenche a estrutura de contexto e os ponteiros de saída.

## 5. Chamadas Importantes
- `FUN_100ee910(param_1 + 2)`: Provavelmente **`ResetAudioBuffer`** ou **`FlushAudioQueue`**. Chamada antes de configurar novos parâmetros em streams contínuos.

## 6. Pseudocódigo Limpo
```c
int ParseAudioHeader(AudioContext* ctx, byte* header, int* outRate, int* outChannels, int* outFrameSize) {
    uint32 rawHeader = *((uint32*)header); // Little Endian
    ctx->raw_header = rawHeader;

    // Verifica sincronismo MPEG (0xFFEx)
    if ((header[0] != 0xFF) || ((header[1] & 0xE0) != 0xE0)) {
        return 0; // Falha
    }

    // Parsing de campos (MPEG1, Layer 2/3 inferido)
    // Offset processing simplified
    int versionID = (header[1] & 0x10) ? 0 : 1; // Inferência de versão
    int layerIndex = 4 - ((header[1] & 0x06) >> 1); // Extrai Layer
    
    if (layerIndex != 3 && layerIndex != 2) return 0; // Rejeita Layer 1

    // Consistência do Stream
    if (ctx->lock_layer == 0) ctx->lock_layer = layerIndex;
    if (ctx->lock_layer != layerIndex) return 0;

    // Extrai índices
    int bitrateIndex = (header[2] & 0xF0) >> 4;
    int sampleRateIndex = (header[2] & 0x0C) >> 2;
    
    // Preenche Contexto
    ctx->bitrate_index = bitrateIndex;
    ctx->padding = (header[2] & 0x02) >> 1;
    ctx->channel_mode = (header[3] & 0xC0) >> 6;
    
    // Calcula Canais
    int channels = (ctx->channel_mode == 3) ? 1 : 2;
    ctx->channels = channels;
    if (outChannels) *outChannels = channels;

    // Calcula Tamanho do Quadro (Frame Size)
    // Fórmula padrão MPEG: (144 * Bitrate) / SampleRate + Padding
    int frameSize = 0;
    int bitrateKbps = BitrateTable[layerIndex][bitrateIndex];
    int sampleRateHz = SampleRateTable[versionID][sampleRateIndex];

    if (outRate) *outRate = sampleRateHz;

    if (layerIndex == 2) { // Layer II
        // Lógica específica Layer II observada no código
        ResetBuffer(ctx->buffer_struct); // FUN_100ee910
        frameSize = (bitrateKbps * 144000) / sampleRateHz; // Ajuste de escala
        // ... (cálculo específico do offset 0x14)
    } else if (layerIndex == 3) { 
        // Layer III
        frameSize = (bitrateKbps * 144000) / sampleRateHz; 
    }

    if (frameSize < 16) return 0;

    ctx->frame_size = frameSize;
    if (outFrameSize) *outFrameSize = frameSize;

    return 1; // Sucesso
}
```