# Relatório de Análise: `FUN_100dbc3d` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Nome Provável
**`Stream_SeekAndPlay`** ou **`AudioStream_SeekToPosition`** (inferência)
*Função responsável por buscar (seek) uma posição específica em um stream de áudio/vídeo, preparar buffers e iniciar a reprodução a partir desse ponto.*

---

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (EBP+8) | `pStream` | `StreamContext*` | Ponteiro para a estrutura de controle do stream (contexto). |
| `param_2` (EBP+C) | `dwOffsetLow` | `uint32_t` | Parte baixa (32 bits) do offset de busca em bytes/amostras. |
| `param_3` (EBP+10h) | `dwOffsetHigh` | `int32_t` | Parte alta (32 bits, signed) do offset de busca. Juntos formam um offset de 64 bits. |

**Retorno:** `int32_t` (Código de erro `HRESULT` style ou status interno).
*   `0` = Sucesso.
*   `0xFFFFFF76` (-138) = Stream inválido ou não inicializado (ponteiro de dados nulo).
*   `0xFFFFFF7D` (-131) = Posição inválida ou stream não "seekable" (estado `< 2`).
*   `0xFFFFFFFE` (-2) = Erro genérico de I/O / Fim de arquivo inesperado.
*   `0xFFFFFF78` (-136) = Erro durante decodificação/processamento de chunk.
*   `0xFFFFFF7F` (-129) = Erro de posição inválida após seek (fora dos limites do chunk atual).

---

## 3. Estruturas e Globais (Offsets Inferidos)
**Estrutura Principal: `StreamContext` (aprox. 0x1E0+ bytes)**

| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void*` | `pVTable` / `pDevice` | Ponteiro para dispositivo ou vtable (Blitz3D). |
| `+0x04` | `void*` | `pDataSource` | Ponteiro para fonte de dados (arquivo/memória). **Se 0 -> Erro 0xFFFFFF76**. |
| `+0x08` | `uint64_t` | `qwTotalLength` | Tamanho total do stream (bytes). |
| `+0x10` | `uint64_t` | `qwCurrentPos` | Posição atual de leitura (bytes). |
| `+0x18` | `uint32_t` | `dwFlags` | Flags de estado. |
| `+0x34` | `int32_t` | `nChunkCount` | Número de entradas na tabela de chunks/índice. |
| `+0x38` | `ChunkIndex*` | `pChunkIndex` | Ponteiro para array de índices de chunks (tamanho 0x10 bytes/entrada). |
| `+0x44` | `ChunkEntry*` | `pChunkTable` | Ponteiro para tabela de chunks (tamanho 0x10 bytes/entrada). |
| `+0x50` | `uint32_t` | `dwCurrentChunkOffsetLow` | Offset relativo dentro do chunk atual (low). |
| `+0x54` | `int32_t` | `dwCurrentChunkOffsetHigh` | Offset relativo dentro do chunk atual (high). |
| `+0x58` | `int32_t` | `nState` | Estado do stream: `0`=Parado, `1`=Pausado, `2`=Buffering, `3`=Tocando. |
| `+0x5C` | `uint32_t` | `dwDecoderHandle` | Handle do decodificador (retorno de `FUN_100ef795`). |
| `+0x60` | `int32_t` | `nCurrentChunkIndex` | Índice do chunk atualmente ativo. |
| `+0x68` | `uint32_t` | `dwBytesBuffered` | Bytes já bufferizados/processados no chunk atual. |
| `+0x70` | `DecoderCtx` | `decoderCtx` | Contexto do decodificador (sub-estrutura, ~0x20 bytes). |
| `+0x1D8` | `EventObj` | `hEvent` | Handle de evento/sincronização (usado em `FUN_100f0ba7`). |

**Entrada da Tabela de Chunks (`ChunkEntry` @ `pChunkTable` + `index * 0x10`):**
| Offset | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `uint32_t` | `dwChunkStartLow` | Início do chunk (absoluto, low). |
| `+0x04` | `int32_t` | `dwChunkStartHigh` | Início do chunk (absoluto, high). |
| `+0x08` | `uint32_t` | `dwChunkSizeLow` | Tamanho do chunk (low). |
| `+0x0C` | `int32_t` | `dwChunkSizeHigh` | Tamanho do chunk (high). |

**Entrada do Índice de Chunks (`ChunkIndex` @ `pChunkIndex` + `index * 8`):**
| Offset | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `uint32_t` | `dwFileOffsetLow` | Offset no arquivo/fonte (low). |
| `+0x04` | `int32_t` | `dwFileOffsetHigh` | Offset no arquivo/fonte (high). |
| `+0x08` | `uint32_t` | `dwChunkIdx` | Índice do chunk referenciado? |
| `+0x0C` | `int32_t` | `dwFlags` | Flags do chunk (keyframe, etc). |

---

## 4. Passo a Passo (Lógica Principal)

1.  **Validação Inicial:**
    *   Verifica se `pStream->nState > 1` (precisa estar "Buffering" ou "Tocando"). Se não, retorna `0xFFFFFF7D`.
    *   Verifica se `pStream->pDataSource != NULL`. Se nulo, retorna `0xFFFFFF76`.
    *   Verifica se offset solicitado (`param_3:param_2`) <= `pStream->qwTotalLength` (obtido via `FUN_100db878`). Se maior, retorna `0xFFFFFF7D`.

2.  **Busca Binária/Linear Reversa na Tabela de Chunks (`pChunkTable`):**
    *   Inicia do último chunk (`nChunkCount - 1`) e anda para trás.
    *   Procura o **primeiro chunk cujo início (`dwChunkStart`) seja <= offset alvo**.
    *   Calcula `qwTargetRelOffset = qwTargetOffset - qwChunkStart` (posição relativa dentro do chunk encontrado).
    *   Índice encontrado salvo em `local_8` (var `param_1` reutilizado).

3.  **Leitura de Metadados do Chunk Alvo (`pChunkIndex`):**
    *   Lê `qwFileOffset` (offset físico no arquivo), `dwChunkIdx`, `dwFlags` da `pChunkIndex[foundIndex]`.
    *   Lê `qwChunkStart` (início lógico) e `qwChunkEnd` (fim lógico = início + tamanho) da `pChunkTable[foundIndex]`.

4.  **Cálculo de Posição Física no Arquivo (`qwPhysicalPos`):**
    *   `qwPhysicalPos = qwFileOffset + qwTargetRelOffset`.
    *   Ajuste fino: Se `qwPhysicalPos` estiver muito além do fim do chunk (`> 0x2134` bytes / 8500 decimal), interpola linearmente a posição no arquivo baseada na duração/tamanho do chunk (`__allmul`, `__alldiv`). **(Inferência: Chunks têm taxa de bits variável ou headers; busca aproximada refinada).**

5.  **Seek na Fonte de Dados (`FUN_100db346`):**
    *   Chama `FUN_100db346(pStream, qwPhysicalPos)` para reposicionar o ponteiro do arquivo/handle.

6.  **Loop de Sincronização / Decodificação Inicial (Preroll):**
    *   Loop `do-while` lendo packets (`FUN_100db063`) e decodificando (`FUN_100ef6d6`).
    *   **Objetivo:** Avançar o decodificador até atingir o `qwTargetOffset` exato (comparando `qwCurrentDecodedPos` com `qwTargetOffset`).
    *   **Lógica de Ajuste:**
        *   Se decodificou *passado* o alvo (`lVar17 < qwTargetRelOffset`): Volta um packet (`-0x2134`), re-seek, tenta novamente.
        *   Se erro de decodificação (`FUN_100ef6d6 == -1`): Tenta pular packet.
        *   Se `FUN_100db063` retorna `-0x80` (EOF/Erro): Falha.
    *   Condição de saída: `qwChunkStart <= qwCurrentDecodedPos` (atingiu ou passou o início do chunk alvo) E posição decodificada >= alvo.

7.  **Finalização do Seek:**
    *   Chama `FUN_100db346` com `qwChunkStart` (garante alinhamento final?).
    *   Reseta `dwCurrentChunkOffset` para `-1` (inválido/desconhecido).
    *   Chama `FUN_100db063` com `-1, -1` (flush/reset decoder?).

8.  **Troca de Chunk / Inicialização do Decodificador:**
    *   Se `foundIndex != pStream->nCurrentChunkIndex`:
        *   Chama `FUN_100dbc15` (Cleanup do chunk anterior).
        *   Atualiza `nCurrentChunkIndex`.
        *   Chama `FUN_100ef795` (Cria/Inicializa Decodificador para novo formato).
        *   Seta `nState = 3` (Tocando).
    *   Senão (mesmo chunk): Chama `FUN_100dbc15` (Reset parcial?).

9.  **Configuração do Decodificador:**
    *   `FUN_100efeb7` (Set Position/Config).
    *   `FUN_100efb78` (Set Buffer/Input).

10. **Loop de Preenchimento Inicial (Priming):**
    *   Loop `FUN_100efff1` (Process/Decode Loop).
    *   Se erro (`iVar12 < 0`): Retorna `0xFFFFFF78`.
    *   Se dados válidos (`local_74 & local_70 != -1`):
        *   Atualiza `dwCurrentChunkOffset` (posição relativa no chunk).
        *   Verifica se já bufferizou o suficiente para cobrir o offset solicitado (`param_3:param_2`). Se sim, **Sucesso (Retorna 0)**.
    *   `FUN_100efed1` (Flush/Next).

11. **Fallback / Loop de Reprodução Contínua (Se seek exato falhou ou priming incompleto):**
    *   Reseta offset para `qwChunkStart`.
    *   Loop `FUN_100db265` (Read Packet) -> `FUN_100ef6d6` (Decode).
    *   Se `FUN_100ef6a9` (Check Sync/Header?) != 0: Atualiza `qwCurrentPos` e continua.
    *   Se decode OK: Chama `FUN_100db946` (Submit Buffer/Play) e retorna seu resultado.

---

## 5. Chamadas Importantes (APIs Internas)

| Endereço | Nome Sugerido | Função Presumida |
| :--- | :--- | :--- |
| `FUN_100db878` | `Stream_GetTotalLength` | Retorna tamanho total do stream (uint64 em EDX:EAX). |
| `FUN_100db346` | `Stream_SeekDataSource` | Reposiciona ponteiro de leitura na fonte (arquivo/memória). Args: `pStream, offsetLow, offsetHigh`. |
| `FUN_100db063` | `Stream_ReadPacket` | Lê um packet/chunk bruto da fonte para buffer interno (`local_64`/`local_54`). Args: `pStream, pBuffer, sizeLow, sizeHigh`. Ret: `int64` (bytes lidos ou código erro `-0x80`). |
| `FUN_100ef6d6` | `Decoder_Decode` | Decodifica buffer de entrada. Args: `pBuffer`. Ret: `int64` (bytes consumidos/produzidos ou `-1` erro). |
| `FUN_100ef795` | `Decoder_Create` | Cria instância do decodificador para formato específico. Args: `pBuffer` (header/init data). Ret: `Handle`. |
| `FUN_100dbc15` | `Stream_ResetChunkState` | Limpa estado do chunk atual (buffers, decodificador antigo). |
| `FUN_100f0ba7` | `Event_Signal` | Sinaliza evento de troca de stream/chunk. |
| `FUN_100efeb7` | `Decoder_SetPosition` | Configura posição inicial no decodificador. |
| `FUN_100efb78` | `Decoder_SetInputBuffer` | Anexa buffer de entrada ao decodificador. |
| `FUN_100efff1` | `Decoder_Process` | Processa loop de decodificação (pull). Args: `pDecoderCtx, pOutInfo`. Ret: `0` fim, `<0` erro, `>0` ok. |
| `FUN_100efed1` | `Decoder_Flush` | Limpa buffers internos do decodificador. |
| `FUN_100db265` | `Stream_ReadNextPacket` | Lê próximo packet bruto (loop de play normal). |
| `FUN_100ef6a9` | `Decoder_CheckSync` | Verifica se packet tem sync/header válido. |
| `FUN_100db946` | `Stream_SubmitDecodedData` | Envia dados decodificados para saída (DirectSound/Primary Buffer). Ret: Status final. |

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Tipos auxiliares (inferência)
typedef struct _UINT64 { uint32_t Low; int32_t High; } UINT64; // Signed high para facilitar comparações
typedef int32_t HRESULT; // Códigos de erro negativos

// Estruturas parciais (inferência)
typedef struct _ChunkEntry {
    UINT64 qwStartOffset;   // +0x00
    UINT64 qwSize;          // +0x08
} ChunkEntry;

typedef struct _ChunkIndex {
    UINT64 qwFileOffset;    // +0x00
    uint32_t dwChunkRef;    // +0x08
    int32_t  dwFlags;       // +0x0C
} ChunkIndex;

typedef struct _StreamContext {
    void*       pDevice;            // +0x00
    void*       pDataSource;        // +0x04
    UINT64      qwTotalLength;      // +0x08
    UINT64      qwCurrentPos;       // +0x10
    // ... gaps ...
    int32_t     nChunkCount;        // +0x34
    ChunkIndex* pChunkIndex;        // +0x38
    ChunkEntry* pChunkTable;        // +0x44
    UINT64      qwCurrentChunkRelPos; // +0x50 (Low, High)
    int32_t     nState;             // +0x58
    uint32_t    hDecoder;           // +0x5C
    int32_t     nCurrentChunkIdx;   // +0x60
    uint32_t    dwBytesBuffered;    // +0x68
    // DecoderCtx decoderCtx;        // +0x70
    // EventObj hEvent;              // +0x1D8
} StreamContext;

// Helpers de 64 bits (inferência de __allmul/__alldiv)
#define MAKE_QW(hi, lo) (((uint64_t)(hi) << 32) | (lo))
#define QW_CMP(a, b) ... // Comparação signed/unsigned conforme contexto

HRESULT Stream_SeekAndPlay(StreamContext* pStream, uint32_t dwOffsetLow, int32_t dwOffsetHigh)
{
    UINT64 qwTargetOffset = { dwOffsetLow, dwOffsetHigh };
    UINT64 qwTotalLength;
    ChunkEntry* pTable;
    ChunkIndex* pIndex;
    int32_t nChunks;
    int32_t i;
    UINT64 qwChunkStart, qwChunkEnd, qwFileOffset;
    UINT64 qwRelTarget, qwPhysicalPos;
    uint8_t localBuffer[0x100]; // local_64 / local_54
    int64_t llResult;

    // 1. Validações
    if (pStream->nState <= 1) return 0xFFFFFF7D; // Não seekable
    if (!pStream->pDataSource) return 0xFFFFFF76; // Fonte inválida

    qwTotalLength = Stream_GetTotalLength(pStream); // FUN_100db878
    if (QW_CMP(qwTargetOffset, qwTotalLength) > 0) return 0xFFFFFF7D; // Fora do fim

    // 2. Busca Chunk Alvo (Linear Reversa a partir do fim)
    nChunks = pStream->nChunkCount;
    pTable = pStream->pChunkTable;
    i = nChunks - 1;
    qwChunkStart = {0, 0}; // Default

    while (i >= 0) {
        qwChunkStart = pTable[i].qwStartOffset;
        if (QW_CMP(qwChunkStart, qwTargetOffset) <= 0) break; // Achou chunk <= target
        i--;
    }
    if (i < 0) i = 0; // Segurança (inferência)

    pStream->nCurrentChunkIdx = i; // Salva índice achado

    // 3. Calcula offset relativo dentro do chunk
    qwRelTarget = QW_SUB(qwTargetOffset, qwChunkStart); // Target - ChunkStart

    // 4. Lê metadados do índice (posição física no arquivo)
    pIndex = &pStream->pChunkIndex[i];
    qwFileOffset = pIndex->qwFileOffset;
    // qwChunkEnd = pTable[i].qwStartOffset + pTable[i].qwSize; // Usado no loop

    // 5. Calcula posição física inicial no arquivo
    qwPhysicalPos = QW_ADD(qwFileOffset, qwRelTarget);

    // 6. Refinamento Heurístico (Se muito adentro do chunk, interpola)
    // Constante 0x2134 (8500) bytes threshold (inferência: tamanho médio packet/frame)
    if (QW_CMP(QW_SUB(qwPhysicalPos, qwFileOffset), MAKE_QW(0, 0x2134)) > 0) {
        // Interpolação linear: (RelTarget * FileChunkSize) / LogicalChunkSize
        // __allmul / __alldiv usados aqui.
        // qwPhysicalPos = qwFileOffset + Interpolate(qwRelTarget, qwChunkSize, qwFileChunkSize);
        // Ajuste fino para não passar do buffer lógico
        // ... (código assembly complexo de ponto fixo 64b omitido, resultado em qwPhysicalPos) ...
    }

    // 7. Seek Físico
    Stream_SeekDataSource(pStream, qwPhysicalPos.Low, qwPhysicalPos.High); // FUN_100db346

    // 8. Loop de Preroll / Sincronização (Decode até atingir Target)
    UINT64 qwCurrentDecodedPos = qwChunkStart; // Início lógico do chunk
    UINT64 qwChunkLogicalEnd = QW_ADD(qwChunkStart, pTable[i].qwSize);

    do {
        // Lê packet bruto
        llResult = Stream_ReadPacket(pStream, localBuffer, 0xFFFFFFFF, 0xFFFFFFFF); // FUN_100db063
        if (llResult == -0x80) return 0xFFFFFF78; // Erro leitura/EOF

        qwCurrentDecodedPos = llResult; // Posição lógica após ler packet (inferência)

        // Decodifica
        llResult = Decoder_Decode(localBuffer); // FUN_100ef6d6
        if (llResult == -1) {
            // Erro decode: Tenta pular um packet (0x2134 bytes) e re-seek
            qwPhysicalPos = QW_SUB(qwPhysicalPos, MAKE_QW(0, 0x2134));
            // Ajusta para não voltar antes do início do chunk
            if (QW_CMP(qwPhysicalPos, qwFileOffset) <= 0) {
                qwPhysicalPos = QW_ADD(qwFileOffset, MAKE_QW(0, 1)); // +1 byte
            }
            Stream_SeekDataSource(pStream, qwPhysicalPos.Low, qwPhysicalPos.High);
            continue;
        }

        // Verifica se passou do alvo (overshoot)
        if (QW_CMP(llResult, QW_ADD(qwFileOffset, qwRelTarget)) < 0) { // llResult parece ser pos física aqui? Confuso no asm.
             // Lógica asm: if (decoded_physical < target_physical) -> overshoot check
             // Se decodificou pouco (antes do alvo), continua loop.
        } else {
             // Atingiu ou passou alvo.
             // Verifica se estamos no chunk correto (qwChunkStart <= qwCurrentDecodedPos)
             if (QW_CMP(qwChunkStart, qwCurrentDecodedPos) <= 0) break; // Sucesso no seek
        }

        // Lógica de ajuste fino se passou do alvo (backtrack)
        // ... (código omitido: volta 1 packet, re-seek) ...

    } while (QW_CMP(qwChunkStart, qwCurrentDecodedPos) > 0); // Enquanto não atingiu início do chunk

    // 9. Finalização Seek
    Stream_SeekDataSource(pStream, qwChunkStart.Low, qwChunkStart.High); // Alinha no início do chunk
    pStream->qwCurrentChunkRelPos = MAKE_QW(0xFFFFFFFF, 0xFFFFFFFF); // Reseta offset relativo
    Stream_ReadPacket(pStream, localBuffer, 0xFFFFFFFF, 0xFFFFFFFF); // Flush/Reset decoder state?

    // 10. Troca de Chunk / Init Decoder
    if (i != pStream->nCurrentChunkIdx) { // Sempre verdade aqui pois atualizamos acima? Asm checa param_1 original vs 0x60
        Stream_ResetChunkState(pStream); // FUN_100dbc15
        pStream->nCurrentChunkIdx = i;
        pStream->hDecoder = Decoder_Create(localBuffer); // FUN_100ef795 (usa header lido no flush?)
        pStream->nState = 3; // Playing
    } else {
        Stream_ResetChunkState(pStream); // Reset mesmo chunk
    }

    // 11. Config Decoder
    Decoder_SetPosition(&pStream->decoderCtx, pStream->hDecoder); // FUN_100efeb7
    Decoder_SetInputBuffer(&pStream->decoderCtx, localBuffer);    // FUN_100efb78

    // 12. Priming Loop (Preenche buffer de saída até cobrir offset pedido)
    while (true) {
        int32_t nProcessed = Decoder_Process(&pStream->decoderCtx, &outInfo); // FUN_100efff1 (local_84)
        if (nProcessed == 0) break; // Fim de stream?
        if (nProcessed < 0) return 0xFFFFFF78; // Erro decode

        // outInfo contém: local_74 (offsetLow), local_70 (offsetHigh) - posição do packet decodificado
        if ((outInfo.dwOffsetLow & outInfo.dwOffsetHigh) != 0xFFFFFFFF) { // Packet válido
            // Atualiza offset relativo no stream
            ChunkEntry* pCurEntry = &pTable[pStream->nCurrentChunkIdx];
            UINT64 qwRel = QW_SUB(outInfo.qwOffset, pCurEntry->qwStartOffset);
            pStream->qwCurrentChunkRelPos = qwRel;

            // Verifica se já cobrimos o seek target
            if (QW_CMP(pStream->qwCurrentChunkRelPos, qwTargetOffset) >= 0) { // >= target
                 // Ajusta para absolutos globais se necessário
                 pStream->qwCurrentChunkRelPos = QW_ADD(pStream->qwCurrentChunkRelPos, qwChunkStart);
                 // Verifica se passou do target original (param_2/3)
                 if (QW_CMP(pStream->qwCurrentChunkRelPos, qwTargetOffset) >= 0) {
                     return 0; // SUCESSO: Seek concluído e buffer primado
                 }
            }
        }
        Decoder_Flush(&pStream->decoderCtx, 0); // FUN_100efed1
    }

    // 13. Fallback: Loop de Play Normal (Se priming falhou/seek exato não achou)
    Stream_SeekDataSource(pStream, qwChunkStart.Low, qwChunkStart.High);
    while (true) {
        llResult = Stream_ReadNextPacket(pStream, localBuffer); // FUN_100db265
        if (llResult < 0) {
            pStream->qwCurrentChunkRelPos = MAKE_QW(0xFFFFFFFF, 0xFFFFFFFF);
            Stream_ResetChunkState(pStream);
            return (HRESULT)llResult; // Propaga erro
        }

        Decoder_Decode(localBuffer); // FUN_100ef6d6
        if (Decoder_CheckSync(localBuffer) == 0) { // FUN_100ef6a9
            // Packet válido/sync
            pStream->qwCurrentPos = llResult; // Atualiza pos global
            return Stream_SubmitDecodedData(pStream, llResult); // FUN_100db946
        }
        // Se não sync, loopa lendo próximo
    }
}
```

---

## 7. Observações Finais
*   **Arquitetura:** Código 32-bit x86 (uso intensivo de `EDX:EAX` para `int64`/`uint64`, chamadas a `__allmul`/`__alldiv`).
*   **Constante Mágica:** `0x2134` (8500 decimal) aparece como tamanho de "packet" ou "frame" médio para heurística de seek e backtrack.
*   **Complexidade:** A função mistura **Seek Físico (Arquivo)**, **Seek Lógico (Tabela de Chunks)**, **Decodificação (Preroll)** e **Gerenciamento de Estado do Decodificador**.
*   **Inferências Críticas:**
    *   A estrutura `StreamContext` é grande (> 0x1D8).
    *   `FUN_100db063` com `-1, -1` age como *Flush/Reset* do parser de container.
    *   `FUN_100ef795` recebe o buffer lido no *flush* (provavelmente headers de inicialização do codec).
    *   O loop final (`FUN_100db265` + `FUN_100ef6d6` + `FUN_100ef6a9`) é o **Game Loop de Áudio** padrão: Lê -> Decoda -> Checa Sync -> Joga no Buffer de Som.