## Relatório de Análise: `FUN_100de3ab` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`ProcessNetworkPacketStream`** ou **`HandleIncomingPacketLoop`** (inferência)
*   A função itera sobre um buffer circular (stream), lê cabeçalhos de pacotes (4 bytes), despacha para um handler (`FUN_100dcdc0`), verifica estado de conexão (`0x487c == 3`) e processa pacotes de confirmação/continuação.

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `char *` / `StreamContext *` | `pStream` | Ponteiro para estrutura de controle de stream (buffer circular, ponteiros read/write, contadores). |
| `param_2` | `undefined4` | `param_2` | Contexto passado para o handler do pacote (provavelmente `this` do gerente de rede ou socket ID). |
| `param_3` | `undefined4` | `param_3` | Parâmetro adicional para o handler (flags, timestamp, etc.). |
| `param_4` | `undefined4 *` | `pOutParam` | Ponteiro de saída usado pelo handler (`FUN_100dcdc0`) para retornar dados/estado (ex: ponteiro para próximo pacote ou objeto). |

---

### 3. Estruturas e Globais (Offsets)

#### `StreamContext` (apontado por `param_1` / `pcVar2`)
| Offset | Tipo | Nome Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void **` | `pVTable` / `pObject` | Passado para `FUN_100ef2ef` e `FUN_100ef32d`. |
| `+0x0C` | `int` | `pendingCount` | Contador de pacotes pendentes/esperados. Usado para pular lógica de busca se > 0. |
| `+0x10` | `int` | `remainingLength` / `bytesToProcess` | Inicializado em `local_1c`. Decrementado a cada iteração do loop principal. |
| `+0x24` | `int` / `NetworkContext *` | `pNetCtx` | Contexto de rede global/principal. Usado para acessar `state` em `+0x487c`. |

#### `NetworkContext` (apontado por `iVar8` / `pStream->pNetCtx`)
| Offset | Tipo | Nome Sugerido | Valor/Nota |
| :--- | :--- | :--- | :--- |
| `+0x487C` | `int` | `connectionState` | **Estado 3** = Conectado/Ativo (verificado múltiplas vezes). Zereado antes de chamar handler. |

#### Variáveis Locais (Buffer Circular)
| Variável | Origem | Função |
| :--- | :--- | :--- |
| `local_8` | `FUN_100ef2ef` | `bufferStart` (início do buffer circular). |
| `local_14` | `FUN_100ef2ef` | `bufferEnd` (fim da região válida/escrita). |
| `local_20` | `FUN_100ef2ef` | `bufferWrapLimit` / `bufferCapacityEnd` (limite físico do buffer para wrap-around). |
| `local_c` | `param_1` (atualizado) | `readPtr` (ponteiro de leitura atual). |

---

### 4. Chamadas Importantes

| Endereço | Nome Sugerido | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100ef2ef` | `Stream_GetReadPointers` | `bool (void *pObj, char **ppStart, char **ppEnd, char **ppWrapLimit, char **ppReadPtr)` | Inicializa ponteiros do buffer circular para leitura. Retorna `false` se vazio/erro. |
| `FUN_100dcdc0` | `Network_DispatchPacket` | `byte (NetworkContext *ctx, char *pHeader, p2, p3, pOutParam)` | Processa um pacote a partir do header (4 bytes: `local_10, local_f, local_e, local_d`). Retorna flags/status. Zera `ctx->connectionState` antes de chamar. |
| `FUN_100ef32d` | `Stream_CommitRead` / `Stream_Release` | `void (void *pObj)` | Finaliza/confirma consumo do buffer (atualiza ponteiros internos do stream). |
| `FUN_100de736` | `Stream_ReadRaw` / `ConsumeBytes` | `int (StreamContext *ctx, int offset, int count)` | Lê/consome `count` bytes do stream. Retorna bytes lidos. Usado para consumir payload extra (`local_18`). |

---

### 5. Passo a Passo (Lógica Geral)

1.  **Inicialização do Buffer**: Chama `Stream_GetReadPointers` para obter `bufferStart`, `bufferEnd`, `bufferWrapLimit` e `readPtr` inicial. Falha se retorno 0.
2.  **Loop Principal** (`while(true)`): Processa pacotes enquanto houver dados (`local_1c` > 0 ou `pendingCount` > 0).
3.  **Lógica de "Skip/Align" (`pendingCount`)**:
    *   Se `pendingCount > 0` e `remainingLength == 0`: Calcula salto (`readPtr + *readPtr * 16 + 1`). Navega pelo buffer circular (wrap-around) para pular dados de pacotes anteriores ou alinhar.
4.  **Leitura do Header (4 bytes)**: Lê 4 bytes sequenciais do buffer circular (`local_10`, `local_f`, `local_e`, `local_d`), lidando com wrap-around (`bufferEnd` -> `bufferStart`).
    *   Qualquer falha de limite (passar `bufferWrapLimit`) -> **Erro Fatal**: Marca stream com flag `0x2` (bit 1), libera buffer, retorna `0`.
5.  **Dispatch do Pacote**:
    *   Zera `pNetCtx->connectionState` (`+0x487C`).
    *   Chama `Network_DispatchPacket` com os 4 bytes do header.
    *   Verifica: `ret != 0` **E** `connectionState == 3` (Conectado).
6.  **Processamento de Continuação/ACK (Se Sucesso)**:
    *   Lê `*param_4` (provavelmente tamanho do payload extra ou próximo bloco).
    *   Avança `readPtr` por esse valor (loop de navegação circular).
    *   Lê **novo header de 4 bytes** (`local_10`..`local_d`).
    *   Chama `Network_DispatchPacket` novamente.
    *   Se sucesso (`ret != 0` E `state == 3`):
        *   Libera buffer (`Stream_CommitRead`).
        *   Se `local_18` (contador de iterações/payload size?) > 0: Chama `Stream_ReadRaw` para consumir exatamente `local_18` bytes. Verifica se leu tudo (`ret >= local_18`).
        *   Retorna `1` (Sucesso Total).
7.  **Avanço Padrão (Fim da Iteracao)**:
    *   Avança `readPtr` em 1 byte (loop de navegação circular).
    *   Incrementa `local_18` (contador de pacotes/bytes processados).
    *   Decrementa `local_1c` (`remainingLength`).
    *   Repete loop.

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Inferência de tipos baseada no uso
typedef struct StreamContext StreamContext;
typedef struct NetworkContext NetworkContext;

// Offsets conhecidos (inferência)
#define OFF_STREAM_VTABLE       0x00
#define OFF_STREAM_PENDING_CNT  0x0C
#define OFF_STREAM_REMAIN_LEN   0x10
#define OFF_STREAM_NETCTX       0x24

#define OFF_NET_STATE           0x487C
#define STATE_CONNECTED         3

// Protótipos das funções importadas (inferência)
bool Stream_GetReadPointers(void *pObj, char **ppStart, char **ppEnd, char **ppWrapLimit, char **ppReadPtr);
void Stream_CommitRead(void *pObj);
int  Stream_ReadRaw(StreamContext *ctx, int offset, int count);
byte Network_DispatchPacket(NetworkContext *ctx, char *pHeader4Bytes, void *p2, void *p3, void **ppOut);

int ProcessNetworkPacketStream(StreamContext *pStream, void *p2, void *p3, void **ppOutParam)
{
    char *bufferStart, *bufferEnd, *bufferWrapLimit, *readPtr;
    NetworkContext *pNetCtx;
    int remainingLen;
    int pendingCount;
    int packetsProcessed = 0; // local_18
    char header[4];           // local_10, local_f, local_e, local_d
    byte dispatchResult;

    // 1. Setup Buffer Circular
    if (!Stream_GetReadPointers(*(void**)pStream, &bufferStart, &bufferEnd, &bufferWrapLimit, &readPtr)) {
        return 0;
    }

    pNetCtx = *(NetworkContext**)((char*)pStream + OFF_STREAM_NETCTX);
    remainingLen = *(int*)((char*)pStream + OFF_STREAM_REMAIN_LEN);
    pendingCount = *(int*)((char*)pStream + OFF_STREAM_PENDING_CNT);

    while (true) 
    {
        // 2. Lógica de Skip/Align baseada em pendingCount
        if (pendingCount != 0 && remainingLen == 0) 
        {
            // Calcula salto: *readPtr * 16 + 1
            char *jumpTarget = readPtr + (*readPtr * 16 + 1);
            // Navegação circular complexa para encontrar jumpTarget...
            // (Código omitido por verbosidade: trata wrap em bufferEnd -> bufferStart, checa bufferWrapLimit)
            // Se falha limite -> goto ERROR_EXIT;
            readPtr = jumpTarget; // Resultado final da navegação
        }

        // Atualiza contadores do stream
        *(int*)((char*)pStream + OFF_STREAM_REMAIN_LEN) = remainingLen;
        *(char**)((char*)pStream + 0x???) = readPtr; // Inferência: stream guarda readPtr atualizado

        // 3. Leitura Header (4 bytes) com Wrap-around
        // Macro/Helper conceitual: READ_BYTE(dst) { ... wrap logic ... }
        if (!ReadByteCircular(&readPtr, &header[0], bufferStart, bufferEnd, bufferWrapLimit)) goto ERROR_EXIT;
        if (!ReadByteCircular(&readPtr, &header[1], bufferStart, bufferEnd, bufferWrapLimit)) goto ERROR_EXIT;
        if (!ReadByteCircular(&readPtr, &header[2], bufferStart, bufferEnd, bufferWrapLimit)) goto ERROR_EXIT;
        if (!ReadByteCircular(&readPtr, &header[3], bufferStart, bufferEnd, bufferWrapLimit)) goto ERROR_EXIT;

        // 4. Dispatch Principal
        pNetCtx->connectionState = 0; // Zera estado em +0x487C
        dispatchResult = Network_DispatchPacket(pNetCtx, header, p2, p3, ppOutParam);

        // Verifica Sucesso: (dispatchResult & state == 3) != 0  ->  (dispatchResult != 0 && state == 3)
        if (dispatchResult != 0 && pNetCtx->connectionState == STATE_CONNECTED) 
        {
            // 5. Processamento de Continuação (Payload/ACK)
            void *pNextBlock = *ppOutParam;
            
            // Avança readPtr pelo valor em pNextBlock (loop circular)
            if (!AdvanceCircular(&readPtr, (int)pNextBlock, bufferStart, bufferEnd, bufferWrapLimit)) goto ERROR_EXIT;

            // Lê Header de Continuação (4 bytes)
            if (!ReadByteCircular(&readPtr, &header[0], ...)) goto ERROR_EXIT;
            if (!ReadByteCircular(&readPtr, &header[1], ...)) goto ERROR_EXIT;
            if (!ReadByteCircular(&readPtr, &header[2], ...)) goto ERROR_EXIT;
            if (!ReadByteCircular(&readPtr, &header[3], ...)) goto ERROR_EXIT;

            // Dispatch Continuação
            int ret2 = Network_DispatchPacket(pNetCtx, header, p2, p3, ppOutParam);
            if (ret2 != 0 && pNetCtx->connectionState == STATE_CONNECTED) 
            {
                Stream_CommitRead(*(void**)pStream); // Libera buffer

                // 6. Consumo Final de Payload (local_18)
                if (packetsProcessed != 0) 
                {
                    int bytesRead = Stream_ReadRaw(pStream, 0, packetsProcessed);
                    if (bytesRead < 1 || bytesRead < packetsProcessed) {
                        return 0; // Falha leitura payload
                    }
                }
                return 1; // SUCESSO TOTAL
            }
        }

        // 7. Avanço Padrão (1 byte) para próxima iteração
        if (!AdvanceCircular(&readPtr, 1, bufferStart, bufferEnd, bufferWrapLimit)) goto ERROR_EXIT;

        packetsProcessed++;
        remainingLen--;
        
        // Atualiza stream para próxima iteração
        // *(int*)((char*)pStream + OFF_STREAM_REMAIN_LEN) = remainingLen; // Feito no topo do loop
    }

ERROR_EXIT:
    Stream_CommitRead(*(void**)pStream);
    // Marca flag de erro no objeto do stream (bit 1 = 0x2)
    **(uint**)(pStream) |= 0x2; 
    return 0;
}

// Helpers conceituais para navegação circular (inferência da lógica repetida)
bool ReadByteCircular(char **ppReadPtr, char *pOut, char *pStart, char *pEnd, char *pWrapLimit) {
    char *next = *ppReadPtr + 1;
    if (pStart < pWrapLimit) { // Lógica original confusa: if (param_1 < local_20) ...
        // A lógica original checa 'param_1' (stream base?) vs 'local_20' (wrap limit)
        // Assumindo checagem de overflow físico:
        if (next >= pWrapLimit) return false; 
        *ppReadPtr = next;
    } else {
        if (next >= pEnd) {
            next = pStart + (next - pEnd); // Wrap
            if (pWrapLimit <= pStart) return false; // Checagem estranha original: if (local_20 <= local_8)
        }
        *ppReadPtr = next;
    }
    *pOut = **ppReadPtr;
    return true;
}

bool AdvanceCircular(char **ppReadPtr, int count, char *pStart, char *pEnd, char *pWrapLimit) {
    // Loop while(count--) { ReadByteCircular dummy } ...
    return true; // Simplificado
}
```

---

### 7. Observações Finais & Inferências Críticas

1.  **Buffer Circular "Estranho"**: A lógica de navegação (`if (param_1 < local_20) ... else ...`) usa `param_1` (base do stream) comparado com `local_20` (wrap limit) para decidir estratégia de wrap. Isso sugere que a estrutura do stream (`param_1`) contém o ponteiro base do buffer, e a navegação muda se o `readPtr` está na primeira ou segunda metade física do buffer alocado. **(Inferência forte)**.
2.  **`local_18` (packetsProcessed)**: Usado no final como tamanho para `Stream_ReadRaw`. Isso implica que o loop principal conta **bytes de header processados** (ou pacotes) e, ao final, consome o **payload** correspondente de uma vez. **(Inferência)**.
3.  **`pendingCount` (offset 0xC)**: Parece indicar "pacotes fragmentados aguardando remontagem". Se > 0, a função pula a leitura de header padrão e busca o próximo bloco via cálculo `*readPtr * 16 + 1` (tamanho de bloco fixo 16 bytes + 1 byte header/tamanho?). **(Inferência)**.
4.  **`connectionState == 3`**: Estado "Conectado/Autenticado". O handler (`FUN_100dcdc0`) é responsável por setar esse estado no contexto de rede (`+0x487C`) se o pacote for válido (ex: keep-alive, handshake success). **(Inferência)**.
5.  **Flag `0x2` no VTable/Objeto**: Marcado em erro de buffer (overflow/underflow). Provavelmente `STREAM_FLAG_CORRUPT` ou `STREAM_FLAG_OVERFLOW`. **(Inferência)**.