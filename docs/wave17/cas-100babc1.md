# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `ImageStreamDecoder_ProcessChunk` (ou similar, ex: `DecodeTextureBlock`).
*   **Classe Contexto:** `ImageStream` ou `TextureLoader` (inferido pelo acesso a offsets como `0xe4` e manipulação de fluxo de dados).
*   **Convenção:** `__thiscall` (Common em C++ com MSVC/Ghidra, onde `param_1` é `this` mas não usado, e `param_2` parece ser o objeto principal passado manualmente ou via otimização).

## 2. Parâmetros
*   **param_1:** `undefined4` (Possivelmente lixo ou parâmetro obsoleto, ignorado no corpo).
*   **param_2:** `uint` (Ponteiro para o objeto de contexto `this`).
*   **Variáveis Locais:**
    *   `uVar1`: Cópia do ponteiro do objeto.
    *   `local_8`: Variável temporária para manipulação de buffers.

## 3. Estruturas e Offsets (Inferidos)
Todos os offsets baseados em `param_2` (objeto principal):

| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x68` | `uint` (Flags) | `statusFlags` | Flags de estado (Ex: `0x08` = Processado). |
| `0x6c` | `uint` (Flags) | `controlFlags` | Flags de controle (Ex: `0x20` = Decompressão concluída). |
| `0x70` | `uint` | `imageFormatFlags` | Flags de formato (Testado bit 2). |
| `0x74` | `ptr` | `zStreamState` | Estado do fluxo de descompressão (zlib?). |
| `0x78` | `int` | `streamAvailableIn` | Bytes disponíveis no buffer de entrada. |
| `0xd0` | `int` | `chunkSize` ou `bufferLimit` | Limite de tamanho do bloco atual. |
| `0xe4` | `int` | `bytesProcessed` | Contador de bytes processados. |
| `0x124` | `byte` | `passIndex` | Índice de passagem atual (usado em imagens entrelaçadas). |
| `0x10c` | `int` | `compressedBufferSize` | Tamanho restante no buffer comprimido. |

## 4. Passo a Passo da Execução
1.  **Contador e Condição Inicial:**
    *   Incrementa `bytesProcessed` (+1).
    *   Verifica se ainda há dados a processar (`bytesProcessed < limit`). Se sim, retorna (fim prematuro do bloco).
2.  **Lógica de Entrelaçamento (Interlacing):**
    *   Se `passIndex` estiver ativo e menor que 7 (limite de passagens para Adam7 PNG).
    *   Reseta `bytesProcessed`.
    *   Chama `FUN_100b1b0c` (provável `StartNextPass`).
    *   Calcula dimensões e coordenadas baseando-se em tabelas globais (`DAT_1010292c`, etc.), sugerindo o padrão de entrelaçamento Adam7.
3.  **Decompressão (Loop Principal):**
    *   Se a flag `0x20` (Decompressão OK) não estiver setada:
        *   Prepara buffer de saída.
        *   **Loop:** Enquanto não houver dados disponíveis (`streamAvailableIn == 0`):
            *   Lê dados brutos (`FUN_100b8719` / `FUN_100b61c4`).
            *   Verifica cabeçalho mágico (memcmp com `DAT_1010288c`).
            *   Atualiza buffers de entrada (`streamAvailableIn`).
            *   Se erro de leitura, lança exceção (`Not enough image data`).
        *   Executa rotina de decompressão (`FUN_100b81d1`).
        *   Verifica erros (`Decompression Error` ou `Extra compressed data`).
4.  **Finalização:**
    *   Seta flags `0x08` e `0x20` indicando sucesso.
    *   Verifica se restaram dados no buffer (erro se sim).

## 5. Chamadas Importantes
*   `FUN_100b1b0c`: Provavelmente `InitializePass` (inicializa linha/contagem para passagem PNG Adam7).
*   `FUN_100b8719` / `FUN_100b61c4`: `ReadStreamData` (lê dados do arquivo para memória).
*   `FUN_100b86bf`: `AllocateBuffer` ou `GetBufferPointer`.
*   `_memcmp`: Comparação de cabeçalho (verificação de integridade).
*   `FUN_100b81d1`: `Inflate` ou `DecompressBlock` (core da descompressão).
*   `FUN_100b8534`: `ThrowError` (lança exceção/erro fatal).

## 6. Pseudocódigo Limpo

```c
void ImageStream_ProcessNextChunk(void* ignored_param, ImageStream* this) {
    this->bytesProcessed++; // Offset 0xE4

    // Se o bloco atual ainda não terminou, aguarda mais dados
    if (this->bytesProcessed < this->chunkLimit) return;

    // --- Gerenciamento de Entrelaçamento (Adam7 Inferido) ---
    if (this->passIndex != 0) { // Offset 0x123
        this->bytesProcessed = 0;
        
        // Chegou ao fim de uma passagem, prepara a próxima
        FUN_100b1b0c(this, this->currentHeight, 0, this->height + 1); 
        this->passIndex++;

        if (this->passIndex < 7) {
            // Lógica específica para calcular linhas da passagem atual
            // Usa tabelas globais para determinar "step" e "start"
            CalculatePassParameters(this, this->passIndex);
        }
        
        // Se ainda há passagens a processar, retorna
        if (this->passIndex < 7) return;
    }

    // --- Decompressão ---
    if ((this->controlFlags & FLAG_DECOMPRESSION_DONE) == 0) {
        this->outputBufferPtr = &this->bufferStart; // Offset 0x80
        this->outputBufferSize = 1; // Offset 0x84

        while (true) {
            // Se buffer de entrada vazio, recarrega
            if (this->streamAvailableIn == 0) {
                if (this->compressedBufferSize == 0) {
                    do {
                        ReadRawData(this);
                        // Verifica cabeçalho mágico
                        if (memcmp(this->tempBuffer, MAGIC_HEADER, 4) != 0) {
                            ThrowError(this, "Not enough image data");
                        }
                    } while (this->compressedBufferSize == 0);
                    
                    this->streamAvailableIn = this->dataLength;
                    // Ajusta ponteiros se buffer menor que expected
                }
            }

            // Tenta descomprimir
            int result = DecompressStream(this->zStreamState, 1);
            
            if (result == 1) break; // Fim do stream
            
            if (result != 0) ThrowError(this, "Decompression Error");
            
            if (this->outputBufferSize == 0) 
                ThrowError(this, "Extra compressed data");
        }

        // Validação final
        if (this->outputBufferSize != 0 || this->streamAvailableIn != 0)
            ThrowError(this, "Extra compressed data");

        this->statusFlags |= FLAG_PROCESSED; // 0x08
        this->controlFlags |= FLAG_DECOMPRESSION_DONE; // 0x20
    }

    // Sanity check final
    if (this->compressedBufferSize != 0 || this->streamAvailableIn != 0)
        ThrowError(this, "Extra compression data");

    CleanupStream(this->zStreamState);
    this->statusFlags |= FLAG_PROCESSED;
}
```