## Relatório de Análise: `FUN_100f0ed1` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`ProcessarFrameAnimacaoEntidade`** ou **`AtualizarEstadoSpriteAnimado`** (inferência)
*   A função manipula contadores de frame (`offset 0x40, 0x44`), ponteiros de dados de sprite/imagem (`param_1 + 8`, `param_1 + 0x68`), realiza blending/cópia de pixels entre buffers (loops internos com aritmética de ponteiros `float *`), e gerencia retângulos de região suja (*dirty rect*) para redesenho (`offsets 0x38, 0x3c, 0xB0, 0xB4`).

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `EntidadeAnimada *` | `this` / `entidade` | Ponteiro para a estrutura da entidade/objeto que possui estado de animação, buffers de imagem e contadores. |
| `param_2` | `FrameDados *` | `frameAtual` | Ponteiro para a estrutura do frame atual da animação (contém dimensões, offsets, dados de pixels, flags). |

**Retorno:** `int` (Código de erro `0xFFFFFF7D` = -131 se inválido, `0` se sucesso).

---

### 3. Estruturas e Offsets Principais (Inferência)

#### `EntidadeAnimada` (`param_1`)
| Offset | Tipo | Nome Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x04` | `SpriteRecurso *` | `pSpriteRecurso` | Ponteiro para recurso gráfico compartilhado (contém tabela de larguras/alturas em `+0x1C`). |
| `+0x08` | `int **` | `ppLinhasBufferDest` | Array de ponteiros para linhas do buffer de **destino** (backbuffer/textura alvo). |
| `+0x14` | `int` | `frameFim` / `limiteMax` | Limite superior de frame/linha (usado em clamp). |
| `+0x18` | `int` | `frameAtualIdx` / `posAtual` | Índice do frame/linha atual sendo processado. Inicializado com `-1`. |
| `+0x1C` | `int` | `frameInicio` / `limiteMin` | (Não lido diretamente, mas `0x18` comparado com `0x14`). |
| `+0x20` | `int` | `flagSujo` / `precisaRedesenhar` | Setado para `1` se `frameAtual[0xB] != 0`. |
| `+0x24` | `int` | `idxBufferSrcAtual` | Índice (0 ou 1) do buffer de origem ativo (double buffer). |
| `+0x28` | `int` | `idxBufferSrcProx` | Índice (0 ou 1) do buffer de origem próximo (recebe `frameAtual[7]`). |
| `+0x2C` | `int` | `campoDesconhecido_2C` | Setado para `-1`. |
| `+0x30` | `int` | `flagTrocaBuffer` / `toggle` | Alterna entre `0` e `larguraFrame/2` (usado para offset horizontal). |
| `+0x38` | `uint` | `dirtyRectLeft` (Low) | Parte baixa (ou X) do retângulo sujo acumulado (64-bit com `0x3C`). |
| `+0x3C` | `uint` | `dirtyRectLeft` (High) | Parte alta do retângulo sujo acumulado. Inicializado `-1`. |
| `+0x40` | `uint` | `frameContador` (Low) | Contador global de frames processados (64-bit com `0x44`). |
| `+0x44` | `uint` | `frameContador` (High) | |
| `+0x48` | `uint64` | `acumuladorX` (4 partes) | Acumuladores de posição/sub-pixel (X, Y, Z, W?) - 4 pares de 64-bit (`0x48/4C`, `0x50/54`, `0x58/5C`, `0x60/64`). |
| `+0x68` | `ContextoRender *` | `pContextoRender` | Ponteiro para contexto global de render (contém `dirtyRectGlobal` em `+0xB0/0xB4`). |

#### `SpriteRecurso` (`param_1 + 0x04`)
| Offset | Tipo | Nome Sugerido |
| :--- | :--- | :--- |
| `+0x04` | `int` | `numLinhas` / `alturaTextura` |
| `+0x1C` | `int *` | `pLargurasFrames` | Array com larguras (em pixels/2?) de cada frame. `pLargurasFrames[0]` = largura base. |

#### `FrameDados` (`param_2` / `piVar5`)
| Offset (Index) | Offset (Bytes) | Tipo | Nome Sugerido |
| :--- | :--- | :--- | :--- |
| `[0]` | `+0x00` | `float` | `fatorBlend` / `alpha` (Se `!= 0.0`, processa blending). |
| `[7]` | `+0x1C` | `int` | `idxBufferOrigem` (0 ou 1). |
| `[0xC]` | `+0x30` | `uint` | `frameID_Low` / `timestamp_Low`. |
| `[0xD]` | `+0x34` | `uint` | `frameID_High` / `timestamp_High`. |
| `[0xE]` | `+0x38` | `uint` | `proxFrameID_Low`. |
| `[0xF]` | `+0x3C` | `uint` | `proxFrameID_High`. |
| `[0x10]` | `+0x40` | `int *` | `pDadosFrame` (Ponteiro para array de offsets/linhas dos pixels do frame). |
| `[0x16]` | `+0x58` | `uint` | `deltaX_Low` (Para acumulador `0x48`). |
| `[0x17]` | `+0x5C` | `uint` | `deltaY_Low` (Para acumulador `0x50`). |
| `[0x18]` | `+0x60` | `uint` | `deltaZ_Low` (Para acumulador `0x58`). |
| `[0x19]` | `+0x64` | `uint` | `deltaW_Low` (Para acumulador `0x60`). |
| `[0xB]` | `+0x2C` | `int` | `flagForcaRedraw` (Se `!= 0`, seta `entidade+0x20 = 1`). |

#### `ContextoRender` (`param_1 + 0x68`)
| Offset | Tipo | Nome Sugerido |
| :--- | :--- | :--- |
| `+0x04` | `float *` | `pBufferDestBase` (Base do buffer destino). |
| `+0x08` | `float *` | `pBufferSrcBase` (Base do buffer origem/secundário). |
| `+0xB0` | `uint` | `globalDirty_Low` (Acumulador global de região suja). |
| `+0xB4` | `uint` | `globalDirty_High`. |

---

### 4. Passo a Passo (Lógica Principal)

1.  **Validação Inicial:**
    *   Retorna erro (`0xFFFFFF7D`) se `frameAtual` for nulo **OU** se `entidade->frameAtualIdx (0x18) < entidade->frameFim (0x14)` e `frameAtualIdx != -1`. (Parece checar se já passou do frame alvo ou estado inválido).

2.  **Atualização de Estado de Buffer (Double Buffering):**
    *   `idxBufferSrcAtual (0x24)` recebe `idxBufferSrcProx (0x28)`.
    *   `idxBufferSrcProx (0x28)` recebe `frameAtual[7]` (novo índice de buffer de origem).
    *   `campo_2C` setado para `-1`.

3.  **Detecção de Troca de Frame/Sequência:**
    *   Compara contadores globais (`0x40/0x44`) com IDs do frame (`frameAtual[0xE/0xF]`).
    *   Se **diferentes** (novo frame/sequência):
        *   Reseta retângulos sujos locais (`0x38/0x3C = -1`) e globais (`contexto+0xB0/0xB4 = -1`).
    *   Atualiza contadores globais (`0x40/0x44`) com IDs do frame atual (`frameAtual[0xE/0xF]`).

4.  **Processamento de Pixels (Blending/Cópia) - *Core Loop*:**
    *   **Condição:** Executa apenas se `frameAtual[0] (fatorBlend) != 0.0`.
    *   **Acumuladores:** Atualiza 4 acumuladores de 64-bit (`0x48` a `0x64`) com deltas do frame (`frameAtual[0x16]` a `0x19`). (Inferência: Posicionamento sub-pixel / rolagem / transformação).
    *   **Cálculo de Dimensões:**
        *   `larguraFrame = pLargurasFrames[idxBufferSrcProx] / 2`.
        *   `larguraBase = pLargurasFrames[0] / 2`.
        *   `alturaFrame = pLargurasFrames[1] / 2`.
    *   **Loop por Linha (`numLinhas` do SpriteRecurso):**
        *   Ponteiros: `pLinhaDest` (do `entidade+0x08`), `pDadosFrameLinha` (do `frameAtual[0x10]`).
        *   **Caso A: `flagTrocaBuffer (0x30) == 0` (Buffer 0 ativo?):**
            *   **Sub-caso A1: `idxBufferSrcProx == 0`:** Blending horizontal simples (loop reverso `larguraBase`). `Dest = Alpha * Dest + (1-Alpha?) * Src`. *Correção: Código faz `fVar2 * Dest + SrcPixel * SrcPixelPtr` (Aditivo/Modulado).*
            *   **Sub-caso A2: `idxBufferSrcProx != 0`:** Blending com offset horizontal centralizado (`(alturaFrame/2 - larguraBase/2)`). Copia resto da borda direita se necessário.
        *   **Caso B: `flagTrocaBuffer (0x30) != 0` (Buffer 1 ativo?):**
            *   **Sub-caso B1: `idxBufferSrcProx == 0`:** Blending com offset horizontal (baseado em `flagTrocaBuffer`).
            *   **Sub-caso B2: `idxBufferSrcProx != 0`:** Cópia direta (sem blend? `fVar2` vem do buffer destino base `+0x08`) da altura do frame (`alturaFrame`).
        *   **Pós-linha:** Copia `larguraFrame` pixels do buffer origem (`contexto+0x08`) para o buffer destino (`entidade+0x08`) a partir do offset `flagTrocaBuffer`. (Atualiza a "janela" visível).

5.  **Atualização Toggle (`0x30`):**
    *   `flagTrocaBuffer = ~-(flagTrocaBuffer != 0) & alturaFrame`. Alterna entre `0` e `alturaFrame`.

6.  **Atualização Limites Frame (`0x18`, `0x14`):**
    *   Se `frameAtualIdx == -1` (primeiro frame): Inicializa `0x18` e `0x14` com `flagTrocaBuffer` (offset inicial).
    *   Senão: `0x18 = offsetBase (uVar10)`. `0x14 = larguraFrame/4 + offsetBase + larguraBufferAtual/4`. (Calcula janela de frames válidos).

7.  **Acúmulo Região Suja (Dirty Rect) - Global (`contexto+0xB0/0xB4`):**
    *   Se global era `-1` (inicial): Zera.
    *   Senão: Soma `larguraFrame/4 + larguraBufferAtual/4` ao global (64-bit).

8.  **Acúmulo Região Suja - Local (`entidade+0x38/0x3C`):**
    *   Se local era `-1` (inicial):
        *   Carrega `frameAtual[0xC/0xD]` (ID frame base?).
        *   Se válido (`!= -1`): Salva em local.
        *   Compara com Global. Se Local < Global:
            *   Se `frameAtual[0xB] == 0`: Avança `frameAtualIdx (0x18)` para alcançar Global (clamp no `0x14`).
            *   Senão: Recua `frameFim (0x14)`.
    *   Senão (já inicializado):
        *   Soma `larguraFrame/4 + larguraBufferAtual/4` ao local (64-bit).
        *   Compara com `frameAtual[0xC/0xD]` (ID alvo).
        *   Se diferente e Alvo < Local e `frameAtual[0xB] != 0`: Recua `frameFim (0x14)`.
        *   Atualiza local para Alvo (`frameAtual[0xC/0xD]`).

9.  **Flag Final:**
    *   Se `frameAtual[0xB] != 0`: `entidade->flagSujo (0x20) = 1`.

10. **Retorno:** `0` (Sucesso).

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`) detectada no corpo.** Função puramente algorítmica/manipulação de memória (típico de *software rendering* ou *blitting* otimizado em C/C++ compilado para Blitz3D).

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Definições de tipos inferidos
typedef struct { uint low, high; } uint64_t;
typedef struct { float *linha; } BufferLinhas;

typedef struct SpriteRecurso {
    int numLinhas;           // +0x04
    int *pLargurasFrames;    // +0x1C (array de int)
} SpriteRecurso;

typedef struct ContextoRender {
    float *pBufferDestBase;  // +0x04
    float *pBufferSrcBase;   // +0x08
    uint64_t dirtyRectGlobal; // +0xB0, +0xB4
} ContextoRender;

typedef struct FrameDados {
    float fatorBlend;        // +0x00 [0]
    int idxBufferOrigem;     // +0x1C [7]
    uint64_t frameID_Base;   // +0x30 [0xC], +0x34 [0xD]
    uint64_t frameID_Prox;   // +0x38 [0xE], +0x3C [0xF]
    int *pLinhasFrame;       // +0x40 [0x10]
    uint64_t deltas[4];      // +0x58 [0x16..0x19] (X,Y,Z,W)
    int flagForcaRedraw;     // +0x2C [0xB]
} FrameDados;

typedef struct EntidadeAnimada {
    SpriteRecurso *pSprite;      // +0x04
    BufferLinhas *ppLinhasDest;  // +0x08 (Array de float*)
    int frameFim;                // +0x14
    int frameAtualIdx;           // +0x18
    int flagSujo;                // +0x20
    int idxBufSrcAtual;          // +0x24
    int idxBufSrcProx;           // +0x28
    int campo_2C;                // +0x2C
    int toggleOffset;            // +0x30 (0 ou alturaFrame/2)
    uint64_t dirtyRectLocal;     // +0x38, +0x3C
    uint64_t frameContadorGlobal;// +0x40, +0x44
    uint64_t acumuladores[4];    // +0x48 .. +0x64 (4x uint64)
    ContextoRender *pCtxRender;  // +0x68
} EntidadeAnimada;

// Helpers para aritmética 64-bit (CARRY4)
#define ADD64(dst, src) \
    do { \
        uint old_low = dst.low; \
        dst.low += src.low; \
        dst.high += src.high + (dst.low < old_low); \
    } while(0)

int ProcessarFrameAnimacaoEntidade(EntidadeAnimada *ent, FrameDados *frame) {
    // 1. Validação
    if (!frame || (ent->frameAtualIdx < ent->frameFim && ent->frameAtualIdx != -1))
        return -131; // 0xFFFFFF7D

    // 2. Troca Double Buffer
    ent->idxBufSrcAtual = ent->idxBufSrcProx;
    ent->idxBufSrcProx  = frame->idxBufferOrigem; // frame[7]
    ent->campo_2C = -1;

    // 3. Checa Troca de Frame/Sequência (IDs 64-bit)
    uint64_t *pContGlobal = &ent->frameContadorGlobal;
    uint64_t idProx = frame->frameID_Prox; // frame[0xE], frame[0xF]

    if ( (pContGlobal->low == 0xFFFFFFFF && pContGlobal->high == 0xFFFFFFFF) || // Inicial?
         !EQ64(*pContGlobal, idProx) ) {
        // Novo frame/sequência: Reseta Dirty Rects
        ent->dirtyRectLocal.low = ent->dirtyRectLocal.high = 0xFFFFFFFF;
        ent->pCtxRender->dirtyRectGlobal.low = ent->pCtxRender->dirtyRectGlobal.high = 0xFFFFFFFF;
    }
    *pContGlobal = idProx; // Atualiza contador global

    // 4. Processamento de Pixels (Blending/Cópia)
    if (frame->fatorBlend != 0.0f) {
        SpriteRecurso *spr = ent->pSprite;
        ContextoRender *ctx = ent->pCtxRender;
        int *pLarguras = spr->pLargurasFrames;
        int numLinhas = spr->numLinhas;

        // Dimensões (divididas por 2 no original - inferência: coordenadas centro ou half-size)
        int wFrame = pLarguras[ent->idxBufSrcProx] / 2;
        int wBase  = pLarguras[0] / 2;
        int hFrame = pLarguras[1] / 2; // Inferência: pLarguras[1] é altura do frame atual?

        // Atualiza Acumuladores (Sub-pixel / Scroll)
        for (int i=0; i<4; i++) ADD64(ent->acumuladores[i], frame->deltas[i]);

        int offsetToggle = ent->toggleOffset; // 0 ou hFrame/2
        int srcBufIdx = ent->idxBufSrcProx;

        // Loop Linhas (Y)
        for (int y = 0; y < numLinhas; y++) {
            float *pDestLine = ent->ppLinhasDest[y]; // *(ent->ppLinhasDest + y)
            int *pFrameLineData = (int*)frame->pLinhasFrame[y]; // frame[0x10][y]

            if (ent->toggleOffset == 0) { // Buffer 0 ativo na entidade
                if (srcBufIdx == 0) { // Origem Buffer 0
                    // Blend Reverso (Direita -> Esquerda) Largura Base
                    // Dest = Alpha * Dest + SrcPixel * Src
                    // pSrcBase = ctx->pBufferSrcBase + pFrameLineData
                    // Loop wBase vezes...
                    // (Código original usa ponteiros float e aritmética complexa de endereço)
                    BlendLineReverse(pDestLine, ctx->pBufferSrcBase, pFrameLineData, wBase, frame->fatorBlend);
                } else { // Origem Buffer 1 (Centralizado)
                    // Blend com offset horizontal (Centraliza wBase em wFrame/hFrame?)
                    // Copia borda direita restante
                    BlendLineCenteredCopyRest(pDestLine, ctx->pBufferSrcBase, pFrameLineData, wBase, wFrame, hFrame, frame->fatorBlend);
                }
            } else { // Buffer 1 ativo na entidade (Offset toggle != 0)
                if (srcBufIdx == 0) {
                    // Blend com offset horizontal (toggle)
                    BlendLineOffset(pDestLine, ctx->pBufferSrcBase, pFrameLineData, wBase, offsetToggle, frame->fatorBlend);
                } else {
                    // Cópia Direta (Sem blend? Usa alpha do dest base) Altura hFrame
                    // pSrc = ctx->pBufferSrcBase (+0x08 no original)
                    CopyLineDirect(pDestLine, ctx->pBufferSrcBase, pFrameLineData, hFrame, offsetToggle);
                }
            }

            // Copia janela visível (wFrame pixels) do Buffer Origem (ctx->pBufferSrcBase) 
            // para Buffer Destino (ent->ppLinhasDest) no offset 'toggleOffset'
            CopyWindow(ctx->pBufferSrcBase, pFrameLineData, pDestLine, wFrame, offsetToggle);
        }

        // 5. Atualiza Toggle (Alterna 0 <-> hFrame)
        ent->toggleOffset = (ent->toggleOffset != 0) ? 0 : hFrame; // Inferência baseada em ~-cond & val
    }

    // 6. Atualiza Limites de Frame (Janela de tempo/sequência)
    if (ent->frameAtualIdx == -1) {
        ent->frameAtualIdx = ent->toggleOffset;
        ent->frameFim      = ent->toggleOffset;
    } else {
        int wFrame4 = pLarguras[ent->idxBufSrcProx] / 4;
        int wAtual4 = pLarguras[ent->idxBufSrcAtual] / 4;
        ent->frameAtualIdx = ent->toggleOffset; // uVar10 era offset base (0 ou hFrame/2)
        ent->frameFim = wFrame4 + ent->toggleOffset + wAtual4;
    }

    // 7. Acumula Dirty Rect Global (Contexto)
    uint64_t *pGlobalDirty = &ent->pCtxRender->dirtyRectGlobal;
    uint64_t addVal = { (pLarguras[ent->idxBufSrcProx] / 4) + (pLarguras[ent->idxBufSrcAtual] / 4), 0 };
    if (pGlobalDirty->low == 0xFFFFFFFF && pGlobalDirty->high == 0xFFFFFFFF) {
        *pGlobalDirty = (uint64_t){0, 0};
    } else {
        ADD64(*pGlobalDirty, addVal);
    }

    // 8. Acumula Dirty Rect Local (Entidade) & Sincronismo
    uint64_t *pLocalDirty = &ent->dirtyRectLocal;
    uint64_t targetID = frame->frameID_Base; // frame[0xC], frame[0xD]

    if (pLocalDirty->low == 0xFFFFFFFF && pLocalDirty->high == 0xFFFFFFFF) {
        // Primeira vez
        if (targetID.low != 0xFFFFFFFF || targetID.high != 0xFFFFFFFF) {
            *pLocalDirty = targetID;
            // Se Local < Global -> Ajusta ponteiros de frame (Seek)
            if (CMP64(*pLocalDirty, *pGlobalDirty) < 0) {
                if (frame->flagForcaRedraw == 0) {
                    // Avança Início (Catch up)
                    int diff = pGlobalDirty->low - pLocalDirty->low; // Simplificado 32-bit
                    ent->frameAtualIdx += diff;
                    if (ent->frameAtualIdx > ent->frameFim) ent->frameAtualIdx = ent->frameFim;
                } else {
                    // Recua Fim (Slow down?)
                    ent->frameFim += (pLocalDirty->low - pGlobalDirty->low);
                }
            }
        }
    } else {
        // Acumula
        ADD64(*pLocalDirty, addVal);
        // Checa se atingiu Target ID
        if (!EQ64(*pLocalDirty, targetID)) {
            // Se Target < Local e FlagRedraw -> Recua Fim
            if (CMP64(targetID, *pLocalDirty) < 0 && frame->flagForcaRedraw != 0) {
                int diff = pLocalDirty->low - targetID.low; // Simplificado
                ent->frameFim -= diff;
            }
            *pLocalDirty = targetID; // Reseta para Target
        }
    }

    // 9. Flag Sujo Final
    if (frame->flagForcaRedraw != 0) {
        ent->flagSujo = 1;
    }

    return 0;
}

// --- Helpers Inferidos para Lógica de Pixel (Não compiláveis diretamente, apenas ilustrativos) ---

// Blend: Dest = Alpha * Dest + SrcVal * SrcPtr
void BlendLineReverse(float *dest, float *srcBase, int *frameData, int count, float alpha) {
    float *srcPtr = srcBase + frameData[0]; // Inferência: frameData aponta para offset
    dest += count - 1; srcPtr += count - 1; // Início do fim (loop reverso)
    for(int i=0; i<count; i++) {
        *dest = alpha * *dest + *srcPtr * *srcPtr; // Inferência: *srcPtr usado duas vezes? Original: *(float*)((int)pfVar11 + (iVar14 - iVar13)) * *pfVar11
        dest--; srcPtr--;
    }
}

// ... demais helpers omitidos por complexidade de ponteiros crus ...
```

---

### Observações Finais
*   **Arquitetura:** Motor de *software rendering* / *sprite blitting* com double/triple buffering manual (`idxBufSrcAtual`, `idxBufSrcProx`, `toggleOffset`).
*   **Fixed Point / 64-bit:** Uso extensivo de pares `uint` (Low/High) para contadores de frame, acumuladores de posição e coordenadas de *dirty rect*, simulando inteiros de 64 bits em código 32 bits.
*   **Blending:** A fórmula `Alpha * Dest + Src * Src` (ou similar) sugere blending aditivo/modulado customizado, não alpha padrão (`SrcAlpha * Src + (1-SrcAlpha) * Dest`).
*   **Blitz3D Specifics:** A estrutura `EntidadeAnimada` parece ser um `TAnimEntity` ou similar customizado, gerenciando sua própria superfície de textura (`ppLinhasDest`) e sincronizando com um `ContextoRender` global.