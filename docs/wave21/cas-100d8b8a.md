# Relatório de Análise: Função de Carregamento de Textura/Modelo (Blitz3D)

### 1. Nome Provável
`bbLoadTexture` ou `TextureLoader_Init`
**Justificativa:** A função lida com alocação de buffers, leitura de cabeçalhos de arquivo (possivelmente .bmp ou formato proprietário), cálculo de dimensões de superfície e extração de flags (possivelmente flags de textura do Blitz3D como `1` para cores, `2` para máscara, `4` para mipmap, etc.).

### 2. Parâmetros
*   `param_1` (int): **Handle do arquivo** já aberto.
*   `param_2` (uint*): **Ponteiro para Flags/Formato**. Retorna bits de status (ex: formato RGB, presença de alfa).
*   `param_3` (undefined4*): **Ponteiro para DeepBuffer**. Retorna o ponteiro para os dados de profundidade ou buffer de pixels.
*   `param_4` (undefined4*): **Ponteiro para Palette**. Retorna ponteiro para paleta de cores (se existir).
*   `param_5` (int*): **Ponteiro para Size/Width**. Retorna o tamanho calculado ou dimensão.
*   `param_6` (int*): **Ponteiro para Contexto**. Retorna o ponteiro da estrutura interna alocada (`iVar3`).
*   `param_7` (int*): **Ponteiro para Resultado Auxiliar**. Retorna algum cálculo derivado (ex: tamanho de linha alinhado).
*   `param_8` (int*): **Ponteiro para Offset**. Retorna o deslocamento inicial dos dados no arquivo.

### 3. Passo a Passo
1.  **Validação Inicial**: Verifica se o arquivo (`param_1`) é válido. Se não, define erro global `9` e retorna 0.
2.  ** Alocação da Estrutura Principal**: Aloca memória para uma estrutura interna (`iVar3`) de tamanho `0x38` (56 bytes). Se falhar, erro global `0xC`.
3.  **Leitura do Cabeçalho**: Lê `0x18` bytes do arquivo para a estrutura. Verifica se leu corretamente.
4.  **Verificação de Assinatura**: Verifica se o arquivo tem uma assinatura específica em `DAT_1011f474`. Se não tiver, zera partes da estrutura e tenta ler uma secundária.
5.  **Validação de Conteúdo**: Verifica se o count/quantidade (`*(iVar3 + 4)`) é maior que zero.
6.  **Alocação de Buffers de Dados**:
    *   Verifica flags (`(*(iVar3 + 0x14) & 2)`) para decidir qual buffer alocar (Buffer Principal em `+0x18` ou Buffer Secundário em `+0x1c`).
    *   Aloca um bloco de memória para o "Deep Buffer" (`+0x1c` ou similar).
    *   Lê o restante dos dados do arquivo para este buffer.
7.  **Processamento de Entradas (Loop)**:
    *   Itera sobre o número de entradas (`*(iVar3 + 4)`).
    *   Preenche uma tabela de offsets/ponteiros na estrutura.
    *   Calcula tamanhos e posições baseado em flags específicas (ex: `& 2`, `& 0x400000`).
8.  **Extração de Metadados**:
    *   Extrai ponteiro para paleta (`param_4`).
    *   Extrai dimensão inicial (`param_5`).
    *   Processa flags de formato (`param_2`) aplicando máscaras complexas para definir o formato final (RGB, Alfa, etc.).
9.  **Finalização**: Define o contexto final em `param_6` e retorna sucesso (1).

### 4. Globais e Estruturas (Offsets Inferidos)
**Estrutura Principal (`iVar3` - Tamanho 0x38):**
*   `+0x04`: Count / Quantidade de frames ou mipmaps.
*   `+0x08`: Tamanho do buffer de dados lido.
*   `+0x10`: Flag de versão/tipo (se 0, usa offset +0x10, senão +0x18).
*   `+0x14`: Flags de propriedades (Ex: bit 1 indica formato especial).
*   `+0x18`: Ponteiro para Buffer de Pixels Principal.
*   `+0x1C`: Ponteiro para Buffer de Pixels Secundário/Deep.
*   `+0x20`: Ponteiro para header base atual.
*   `+0x24`: Tabela de Offsets/Contexto.
*   `+0x28`: Reservado/Zero.

**Estrutura do Header do Arquivo (inferido no loop):**
*   `+0x12`: Tamanho da entrada/stride.
*   `+0x20`: Dimensão (Width).
*   `+0x24`: Ponteiro para Paleta ou dados extras.
*   `+0x30`: Flags do pixel format (Bits de máscara, alpha, etc).
*   `+0x34`: Ponteiro/Offset do próximo bloco.
*   `+0x3E`: Valor multiplicador (Height?).

**Globais:**
*   `DAT_101337d8`: Variável global de estado de erro (LastError).
*   `s_F__dev_fmodsrc...`: String de erro/alocação (hint de memória).

### 5. Chamadas Importantes
*   `FUN_100d25e1`: Função de alocação de memória (`malloc` wrapper).
*   `FUN_100d3156`: Função de posicionamento de arquivo (`seek` wrapper).
*   `FUN_100d2ed8`: Função de leitura de arquivo (`read` wrapper).
*   `FUN_100d1d07`: Função de comparação de strings/assinaturas (`memcmp` wrapper).
*   `FUN_100d8ebc`: Função de liberação de recursos (chamada em caso de erro para limpar `iVar3`).

### 6. Pseudocódigo Limpo

```c
int CarregarTextura(int fileHandle, uint* outFlags, void** outDeepBuffer, void** outPalette, 
                    int* outSize, int* outContext, int* outAuxSize, int* outDataOffset) {
    
    int context, bytesRead, entries, headerSize;
    void* bufferPtr;
    uint formatFlags;

    if (!fileHandle) {
        GlobalErrorCode = 9; // ERR_FILE_NOT_FOUND
        return 0;
    }

    // Aloca estrutura interna (56 bytes)
    context = AllocMemory(0x38);
    if (!context) {
        GlobalErrorCode = 12; // ERR_MEMORY
        return 0;
    }

    // Posiciona no início e lê cabeçalho principal
    Seek(fileHandle, 0, SEEK_SET);
    bytesRead = Read(fileHandle, context, 0x18); // Lê 24 bytes
    if (bytesRead != 0x18) goto FAIL_CLEANUP;

    *outDataOffset = 0;

    // Verifica assinatura do arquivo (ex: "B3D" ou "BM")
    if (CheckSignature(context, FILE_SIGNATURE_1, 4) == 0) {
        *(context + 0x10) = 0;
        *(context + 0x14) = 0;
        Seek(fileHandle, -8, SEEK_CUR); // Ajuste fino
    } else {
        if (CheckSignature(context, FILE_SIGNATURE_2, 4) != 0) {
            GlobalErrorCode = 10; // ERR_BAD_FORMAT
            return 0;
        }
    }

    entries = *(context + 4); // Número de entradas/mipmaps
    if (entries < 1) goto FAIL_CLEANUP;

    // Zera ponteiros auxiliares
    *(context + 0x18) = 0;
    *(context + 0x1C) = 0;

    // Aloca buffer baseado na flag bit 1
    if ((*(context + 0x14) & 2) == 0) {
        bufferPtr = AllocMemory(entries * 4);
        *(context + 0x18) = bufferPtr;
    } else {
        bufferPtr = AllocMemory(entries * 4);
        *(context + 0x1C) = bufferPtr;
    }

    // Aloca e lê bloco de dados principal
    if (!bufferPtr) goto FAIL_MEMORY;
    
    int dataSize = *(context + 8);
    void* dataBuffer = AllocMemory(dataSize);
    if (!dataBuffer) goto FAIL_MEMORY;
    
    bytesRead = Read(fileHandle, dataBuffer, dataSize);
    if (bytesRead != dataSize) goto FAIL_CLEANUP;

    // Calcula offset base
    if (*(context + 0x10) == 0)
        headerSize = dataSize + 0x10;
    else
        headerSize = dataSize + 0x18;

    *outDataOffset = headerSize;

    // Aloca tabela de referência
    *(context + 0x24) = AllocMemory(entries * 4);
    
    // Loop de processamento das entradas
    void* currentHeader = NULL;
    void* currentPtr = dataBuffer;
    int accumulator = headerSize;
    
    for (int i = 0; i < entries; i++) {
        if (i == 0) {
            currentHeader = currentPtr;
            *(context + 0x20) = currentHeader; // Salva primeiro header
        }

        // Preenche tabela de offsets
        *(context + 0x24)[i] = accumulator;
        accumulator += currentHeader->stride; // Simulação: +0x12

        // Lógica complexa de branching baseada em flags
        if (formatFlags & 2) {
             // Lógica para formato especial (compactado?)
             // Atualiza ponteiros internos...
             currentPtr += 8; 
        } else {
             // Lógica padrão
             currentPtr += headerSize;
        }
    }

    // Extrai informações para o chamador
    *outPalette = (currentHeader + 0x24);
    *outSize = (currentHeader + 0x20);
    formatFlags = (currentHeader + 0x30);

    // Verifica flags inválidas
    if ((formatFlags & 0x800000) || (formatFlags & 0x2000000)) {
         GlobalErrorCode = 10;
         goto FAIL_CLEANUP;
    }

    // Ajuste de tamanho baseado em flags (Alpha, Paleta, etc.)
    if (formatFlags & 0x400000) {
        *outSize *= 2;
        *outFlags &= ~0x40000; // Limpa flag
    } else if (formatFlags & 0x10) {
        *outSize *= 2;
    }

    // Cálculo final de tamanho
    if (formatFlags & 0x40)
        *outSize *= 2; // Pixel depth 16?
    else if (formatFlags & 0x4000000)
        *outSize *= width; // Planar?

    // Aplica máscara final às flags
    *outFlags = formatFlags;

    if (outAuxSize) {
        // Cálculo auxiliar
        *outAuxSize = (formatFlags & 0x400000) ? 0x24 : 0x10;
        *outAuxSize *= height;
    }

    *(context + 0x28) = 0;
    *outContext = context;
    return 1; // Sucesso

FAIL_MEMORY:
    GlobalErrorCode = 12;
FAIL_CLEANUP:
    FreeResources(context);
    return 0;
}
```

**Inferências:**
*   Os endereços `DAT_1011f474` e `DAT_1011f46c` referem-se a strings de assinatura de formato de arquivo (ex: "BB3D", "PNG", etc).
*   A lógica de bitwise em `uVar9` sugere um processamento agressivo de formatos de pixel (típico em engines gráficas da época), convertendo explícitos bits de formato para tamanhos de buffer.
*   O retorno em `param_6` (contexto) requer liberação posterior pelo chamador.