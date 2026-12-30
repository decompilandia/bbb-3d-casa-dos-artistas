# Relatório de Análise: Função de Renderização/Captura Blitz3D

## 1. Nome Provável
**`RenderEntityListToTarget`** ou **`ProcessEntityCapture`**
*A função itera sobre uma lista de entidades, processa temporizadores/sequências de animação e renderiza (blit) dados de imagem para um buffer de destino.*

## 2. Parâmetros
*   `param_1`: **Não utilizado** (Resíduo de convenção de chamada `__cdecl` ou `__thiscall`).
*   `param_2`: **`pDestBuffer`** (Ponteiro para o buffer de pixels de destino).
*   `param_3`: **`dataSize`** (Tamanho total dos dados a serem copiados/renderizados).

## 3. Passo a Passo
1.  **Cálculo de Dimensões**: Calcula a altura do frame atual (`frameHeight`) baseado em variáveis globais.
2.  **Iteração Principal**: Acessa uma lista encadeada global de entidades (offset `0x157c`) e percorre todas.
3.  **Filtro de Entidade**: Para cada entidade, verifica:
    *   Se está ativa/visível.
    *   Se o tempo atual (`_DAT_10100498`) é diferente do tempo anterior gravado.
    *   Se NÃO está pausada (`0x5ca` == 0).
    *   Se possui uma função de renderização válida.
4.  **Processamento de Timers (Trigger Lists)**:
    *   Processa duas listas de "triggers" ou eventos temporizados (provavelmente para animação ou sons).
    *   Verifica se o tempo atual (`_DAT_10100498`) está dentro de um intervalo (`< tempo_atual` e `< tempo_max`).
    *   Se correto, executa um callback na entidade e reseta/incrementa o índice do timer (wrap-around em 255/0xFF).
5.  **Renderização (Memcpy/Blit)**:
    *   Calcula o strides e offsets.
    *   Entra em um loop para copiar blocos de dados da entidade para o buffer de destino (`param_2`), respeitando limites de tamanho e "chunk" (fragmentação).
    *   Invoca uma função provavelmente responsável por Unlock/Update de textura/superfície (`FUN_100cea24`/`FUN_100cea36`).
6.  **Atualização de Pós-Frame**:
    *   Atualiza índices de frame (`0x17e`).
    *   Atualiza o tempo acumulado (`0x17d`).
    *   Atualiza histórico de timestamps (`0x184`).
    *   Reseta contadores se o limite de frames (`local_18`) for atingido.

## 4. Globais e Estruturas (Offsets Inferidos)

### Variáveis Globais (`PTR_DAT_1011b8c4`)
*   `+0x30`: Ponteiro para estrutura de Superfície/Textura de destino.
*   `+0x40`, `+0x48`: Dimensões usadas para calcular `local_18` (provavelmente TotalHeight / FrameHeight).
*   `+0x157c`: **Ponteiro Head** para a lista de entidades.
*   `_DAT_10100498`: **Tempo atual** do jogo (`currentTime`).
*   `_DAT_101004d0`: Constante de tempo (provavelmente DECREMENTO ou delta t, ou valor de reset).

### Estrutura: Entidade (`puVar5`)
*   `+0x00`: Ponteiro `prev` (Lista encadeada).
*   `+0x04`: Ponteiro `next` (Lista encadeada).
*   `+0x5ca`: Flag Pausado (`isPaused`).
*   `+0x5cb`: Flag Ativo (`isActive`).
*   `+0x51` (`+0x144 da struct interna?`): Contador de bytes remanescentes ou offset atual.
*   `+0x17d`: Tempo acumulado da entidade (`entityTime`).
*   `+0x17e`: Índice do Frame atual (`frameIndex`).
*   `+0x183`: Ponteiro para função de callback de renderização/atualização.
*   `+0x184`: Ponteiro para buffer de histórico de frames.
*   `+0x188`: Início de um array de ponteiros (lista de triggers secundária).
*   `+0x144` (Nested Struct): Índice de trigger atual.
*   `+0x43` (Nested Struct): Timestamp de trigger.

### Estrutura: Destino/Textura (`iVar2`)
*   `+0x10`: Ponteiro para função de cópia (ex: `memcpy` ou driver blit).
*   `+0x18`: Bytes Per Pixel (BPP).
*   `+0x1c`: Pitch/Largura da superfície.

## 5. Chamadas Importantes
*   `(*(code *)*puVar3)(...)`: Despacho de evento/trigger de animação.
*   `FUN_100cea24(...)`: Inferido como **UnlockSurface** ou preparação de escrita.
*   `FUN_100cea36(...)`: Inferido como **LockSurface** ou finalização de escrita.
*   `(**(code **)(iVar2 + 0x10))(...)`: Execução da cópia de memória (Blit) real.

## 6. Pseudocódigo Limpo

```c
void RenderEntityListToTarget(void* unused, BYTE* pDestBuffer, int dataSize) {
    int frameHeight = GlobalContext->TotalHeight / GlobalContext->FrameDivisor;
    TextureStruct* pTex = GlobalContext->RenderTarget;
    Entity* pEntity = GlobalContext->EntityListHead;
    float currentTime = GlobalTime;

    if (pEntity == NULL) return;

    do {
        // Filtro de processamento
        if (pEntity->isActive && pEntity->lastTime != currentTime && !pEntity->isPaused && pEntity->RenderFunc) {
            
            // Processar Listas de Triggers/Eventos (Timers)
            // Existem duas listas: uma em +0x1C (tamanho 3) e uma em +0x188 (tamanho 256)
            ProcessEntityTimers(pEntity, currentTime);

            // Renderização/Cópia de Dados
            int bytesRemaining = pEntity->dataOffset;
            int bytesCopied = 0;
            BYTE* pCurrentDest = pDestBuffer;

            while (bytesCopied < dataSize) {
                if (bytesRemaining == 0) {
                    // Chama callback para reabastecer buffer ou resetar
                    pEntity->RenderFunc(pEntity);
                    bytesRemaining = pEntity->chunkSize;
                }

                int chunk = bytesRemaining;
                if (bytesCopied + chunk > dataSize) {
                    chunk = dataSize - bytesCopied;
                }

                UnlockSurface(pTex);
                // Executa Blit: pTex->CopyFunc(pCurrentDest, pEntity->pixels, chunk, flags)
                pTex->BlitFunc(pCurrentDest, pEntity->pixels, chunk, 0);
                LockSurface(pTex);

                bytesCopied += chunk;
                bytesRemaining -= chunk;
                pCurrentDest += pTex->Pitch * chunk; // Avança ponteiro de destino
            }

            // Atualização de Histórico de Frame
            if (pEntity->frameHistory) {
                UpdateFrameHistory(pEntity);
            }

            pEntity->dataOffset = bytesRemaining;
            pEntity->frameIndex++;
            pEntity->accumulatedTime = GlobalContext->TimerIncrement + pEntity->accumulatedTime;

            // Loop circular de frames
            if (pEntity->frameIndex >= frameHeight) {
                pEntity->frameIndex = 0;
            }
        }
        
        // Navegação da lista encadeada
        Entity* next = pEntity->next;
        // Lógica de desvio para controlar loops (MK).
        // Se o 'prev' do próximo for o atual, avança normal, senão usa ponteiro direto.
        pEntity = (next->prev == pEntity) ? next : (Entity*)pEntity->prev; // Inferência lógica.ptr_next;

    } while (pEntity != GlobalContext->EntityListHead);
}
```