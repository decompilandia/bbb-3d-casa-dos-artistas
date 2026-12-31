# Relatório de Análise: `FUN_100beb17`

## 1. Nome Provável
**`ProcessarFrameParticulas_SistemaEuler`** (inferência)
*   **Justificativa:** A função itera sobre um sistema de partículas (`param_1 + 0x24` contagem), processa vértices em tiras (triangle strips) usando diferenças finitas (segundas/terceiras derivadas implícitas em `local_fc`, `local_ec`, `local_fa`, `local_108`), aplica forças/curvatura baseada em parâmetros por vértice (`local_8 + offsets`) e chama um callback de renderização/submissão (`local_88`) por segmento. O incremento de `param_1 + 0x88` (contador de frame/tick) e a verificação de limites sugerem o loop principal de simulação/renderização de um sistema de partículas do tipo "Blob" ou "Trail" com integração de Euler modificada.

## 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `pSistema` | Ponteiro para a estrutura principal do sistema de partículas (contexto global do efeito). |
| `param_2` | `int *` | `pArrayIndicesTextura` | Ponteiro para array de inteiros (provavelmente IDs de textura ou índices de material) consumidos sequencialmente por emissor ativo (`local_50`). |

## 3. Estruturas e Offsets Identificados (Base `pSistema`)

| Offset | Tipo | Nome Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int *` | `pVTableMotor` | Ponteiro para vtable do motor (Blitz3D `BBObject`/`Graphics`). Usado em `+0x20` (callback `LockVertexBuffer`/`GetVertexPtr`). |
| `+0x7c` | `int` | `frameAtual` | Frame/tick atual do sistema. |
| `+0x80` | `int` | `limiteFrames` | Limite máximo de frames/ticks para o sistema viver. |
| `+0x84` | `int` | `frameInicio` | Frame de início da simulação. |
| `+0x88` | `int` | `contadorTick` | Contador interno incrementado no final (`++`). Controla fase da animação. |
| `+0x8c` | `int` | `flagsSistema` | Verifica bit 0x11 (`*(char *)(... + 0x11)`). Pausa/para simulação se setado. |
| `+0x11c` | `int` | `duracaoTotalTicks` | Duração total em ticks. Usado para clamp em `local_8c = duracao - 1`. |
| `+0x16c` | `int` | `flagLoopOuEstado` | Verificado `== 0` na condição de parada. |
| `+0x188` | `int` | `pArrayEmissores` | Ponteiro base para array de estruturas de **Emissor** (stride `0x54`). |
| `+0x19c` | `int` | `pVTableRender` | Base para tabela de funções de callback de renderização por emissor (indexado por `local_14` relativo a `pArrayEmissores`). |

### Estrutura Emissor (Stride `0x54`, Base `pArrayEmissores[i]`)
| Offset | Tipo | Nome Sugerido | Uso |
| :--- | :--- | :--- | :--- |
| `+0x00` | `char` | `ativo` | `*(char *)(iVar4 + 0x30)` verifica se `!= 0` para processar. *(Nota: Ghidra mostra `iVar4` iniciando em `pSistema+0xc4`, mas loop incrementa `iVar4 += 0x54`. Offset `0x30` relativo a `iVar4`)*. |
| `+0x0c` | `int` | `numSegmentos` | `uVar9`. Número de segmentos (vértices - 1) na tira. |
| `+0x1c` | `int` | `numVertices` | `uVar9 + 1`. Usado no loop interno `uVar9 = numVertices - 1`. |
| `+0x20` | `int` | `offsetFase` | Usado no cálculo `local_c = % numSegmentos` quando `contadorTick >= duracao-1`. |
| `+0x24` | `int` | `strideVertice` | Incremento de `local_68` e `local_60` por vértice. Provavelmente tamanho do vértice em bytes ou float count. |
| `+0x4c` | `ushort *` | `pParamsCurvatura` | Ponteiro para 10 `ushorts` (índices 0,1,2,8,9,16 lidos). Coeficientes de curvatura/força. |

### Estrutura Contexto Vértice/Callback (`local_8` = `pArrayEmissores[i] + 0x70 + local_4c`)
*   `local_4c` incrementa `0x18` por emissor. `0x70 + 0x18*i` sugere array de 3 structs de `0x18` bytes por emissor? Ou `local_4c` é índice de "camada"/"passo".
*   Offsets relativos a `local_8`:
    *   `+0x04`: `int` `k1` (Coef. 1ª derivada X?) -> `local_10a`
    *   `+0x08`: `int` `k2` (Coef. 1ª derivada Y?) -> `local_fc`
    *   `+0x0c`: `int` `k3` (Coef. 2ª derivada?) -> `local_ec`
    *   `+0x10`: `int` `k4` (Coef. 3ª derivada?) -> `local_fa`
    *   `+0x14`: `int` `k5` (Coef. 3ª derivada alt?) -> `local_108`

### Variáveis Locais Principais (Pilha)
*   `local_10c [2]`: `short[2]` - Buffer temporário para vértice processado (passado para `FUN_100bb1db` e callback `local_88`).
*   `local_10a, local_fc, local_ec, local_fa, local_108`: `short` - Valores calculados de curvatura/deslocamento por vértice (resultados das fórmulas de diferenças finitas).
*   `local_34, local_74, local_70`: `short *` - Ponteiros para vértice Atual, Anterior, Próximo (dados brutos do buffer de vértices lockado).
*   `local_68`: `int` - Acumulador de offset no buffer de vértices (bytes).
*   `local_60`: `int` - Índice de textura/material atual (do `param_2`), incrementado por `strideVertice * 4` por segmento.

## 4. Passo a Passo (Algoritmo)

1.  **Pré-Condição / Loop de Espera (Linhas 1-15):**
    *   Carrega `pArrayEmissores` (`+0x188`) e calcula `ticksRestantes = duracaoTotal - 1`.
    *   Entra em `while(true)` aguardando condições de tempo:
        *   `frameAtual < frameInicio` OU
        *   Flag de pausa em `pVTableMotor[0] + 0x11` setada OU
        *   (`frameAtual == frameInicio` E (`flagLoop==0` + `contadorTick < limiteFrames`)).
    *   Chama `pVTableMotor[0](pSistema)` (provavelmente `ProcessEvents`/`UpdateClock`). Se retorna 0, aborta (`return 0`).

2.  **Inicialização do Frame (Linhas 17-22):**
    *   `iVar4 = pSistema + 0xC4` (Início do array de emissores ativos?).
    *   Zera contadores: `idxEmissor=0`, `pIdxTextura=param_2`, `pBaseCallback = pArrayEmissores + 0x48` (offset `0x48` dentro do emissor?), `offsetCallbackRel = -0x44 - pArrayEmissores`.

3.  **Loop Principal por Emissor (Linhas 24-180): `while (idxEmissor < numEmissores)`**
    *   **Checa Ativo:** Pula se `emissor[0x30] == 0`.
    *   **Calcula Janela de Processamento (`local_c`, `bVar3`):**
        *   Se `contadorTick < ticksRestantes`: Processa do início (`uVar1=0`) até `numSegmentos * 2` (inferência: `uVar5 = uVar9 * 2`). `bVar3=false`.
        *   Senão (Fim da vida): Calcula `local_c = offsetFase % numSegmentos` (wrap around). Processa janela circular de tamanho `local_c`. `bVar3=true`.
    *   **Lock Buffer Vértices (Callback `pVTableMotor[0] + 0x20`):**
        *   Se `contadorTick == 0`: Lock offset 0, count `uVar5`.
        *   Senão: Lock offset `(contadorTick-1)*numSegmentos`, count `uVar5 + numSegmentos`. Ajusta ponteiro base `local_48 += numSegmentos * 4`.
    *   **Setup Contexto Emissor:**
        *   `local_8 = pEmissor[0x70] + local_4c` (Ponteiro para params de curvatura desta "camada").
        *   Carrega 6 `ushort` de `emissor[0x4c]` para `local_10, 28, 20, 40, 18, 38` (Denominadores/Escalas das fórmulas).
        *   Resolve callback de render `local_88 = pVTableRender[offsetCallbackRel + pBaseCallback]`.
        *   `local_60 = *pIdxTextura` (ID Textura base).
    *   **Loop por Segmento (Linhas 55-130): `for (seg=0; seg < local_c; seg++)`**
        *   Pega ponteiros `short*` para vértices: `Atual (local_34)`, `Ant (local_74)`, `Prox (local_70)`. Trata bordas (início/fim da janela) com `bVar3`.
        *   Avança ponteiros `+0x40` (64 bytes = 16 shorts = vértice XYZ + UV + Normal?).
        *   **Loop por Vértice no Segmento (Linhas 70-165): `for (v=0; v <= numVertices-1; v++)`**
            *   Chama `FUN_100bb1db(local_34, local_10c, 1)` -> **Projetar/Transformar vértice atual para tela/espaço local?** (Escreve em `local_10c`).
            *   Se não último vértice: Pré-carrega próximos valores em `local_54, local_1c, local_5c` (lookahead).
            *   **Cálculo de 5 Componentes de Curvatura/Força (Diferenças Finitas):**
                *   **Comp 1 (`local_10a`):** `(atual_z - prox_z) * k1` -> Clamp/Shift por `denom1 (local_28)` e limite `2^exp`.
                *   **Comp 2 (`local_fc`):** `(atual_y - ant_y) * k2` -> Clamp/Shift por `denom2 (local_20)`.
                *   **Comp 3 (`local_ec`):** `(prox_y - 2*atual_y + ant_y) * k3` (2ª derivada Y) -> Clamp/Shift por `denom3 (local_40)`.
                *   **Comp 4 (`local_fa`):** `((prox_y - ant_y) - (prox2_y - ant2_y)) * k4` (3ª derivada Y?) -> Clamp/Shift por `denom4 (local_18)`.
                *   **Comp 5 (`local_108`):** `(prox_z - 2*atual_z + ant_z) * k5` (2ª derivada Z) -> Clamp/Shift por `denom5 (local_38)`.
                *   *Nota:* Só calcula se `param[local_8+offset] != 0` E `resultado_atual == 0` (One-shot por vértice?).
            *   **Callback Render/Submissão:** `local_88(pSistema, pEmissor, local_10c, local_60, local_68)`.
            *   Atualiza ponteiros vértice (`+0x40`), acumulador offset `local_68 += strideVertice`, contador vértice.
        *   Fim Loop Vértice.
        *   `local_60 += strideVertice * 4` (Avança índice textura/material).
    *   Fim Loop Segmento.
    *   Avança para próximo emissor: `idxEmissor++`, `local_4c += 0x18`, `pBaseCallback++`, `pIdxTextura++`, `iVar4 += 0x54`.

4.  **Finalização (Linhas 182-185):**
    *   Incrementa `pSistema[0x88]++` (`contadorTick`).
    *   Retorna `4` se `contadorTick >= duracaoTotal`, senão `3` (inferência: códigos de estado `SISTEMA_FIM` vs `SISTEMA_CONTINUA`).

## 5. Chamadas Importantes

| Endereço / Offset | Convenção | Descrição |
| :--- | :--- | :--- |
| `*(code **)(*(int *)(pSistema+4) + 0x20)` | `thiscall` | **Lock/Map Vertex Buffer** (Blitz3D `IDirect3DVertexBuffer7::Lock` wrapper). Args: `pSistema, ptrBase, offsetStart, count, flags`. Ret: `ptrDadosLockados`. |
| `*(code **)(*(int *)(pSistema+0x19c) + ...)` | `cdecl`/`stdcall` | **Callback Render Segmento** (`local_88`). Args: `pSistema, pEmissor, pVertProjetado (local_10c), idxTextura, offsetBuffer`. Submete triângulos para GPU. |
| `FUN_100bb1db` | `cdecl` | **Transforma/Projeta Vértice**. Args: `pVertOrigem (short*), pDest (short[2]), flag`. Provavelmente `WorldToScreen` ou `ApplyMatrix`. |
| `*(code **)(*(int *)(pSistema+4) + 0x0)` | `thiscall` | **Update/Process System** (no loop de espera). Args: `pSistema`. Ret: `bool` (continuar?). |

## 6. Pseudocódigo Limpo (C-Style)

```c
// Tipos inferidos
typedef struct { short x, y; } Vec2s; // local_10c
typedef struct { int vtable; /* ... */ } MotorContext;
typedef struct { ushort params[10]; } CurvatureParams;

typedef struct Emissor {
    char pad_0[0x30];
    char ativo;                 // +0x30
    char pad_31[0xB];
    int numSegmentos;           // +0x0C (uVar9)
    int pad_10[3];
    int offsetFase;             // +0x20
    int strideVertice;          // +0x24
    char pad_28[0x24];
    CurvatureParams *pCurva;    // +0x4C
    int pContextoCurvaBase;     // +0x70 (apontado por local_8 base)
    // Tamanho total 0x54
} Emissor;

typedef struct SistemaParticulas {
    MotorContext *pMotor;       // +0x04
    int frameAtual;             // +0x7C
    int limiteFrames;           // +0x80
    int frameInicio;            // +0x84
    int contadorTick;           // +0x88
    int flags;                  // +0x8C (bit 0x11 em pMotor[0]+0x11)
    int duracaoTotal;           // +0x11C
    int flagLoop;               // +0x16C
    Emissor *pEmissores;        // +0x188
    void **pRenderCallbacks;    // +0x19C (Base para local_88)
    int numEmissores;           // +0x24
    int pFirstEmissorData;      // +0xC4 (Alias para pEmissores[0]?)
} SistemaParticulas;

// Callback Assinaturas
typedef int  (*FnLockVB)(SistemaParticulas*, void*, int, int, int); // Offset 0x20 na vtable Motor
typedef void (*FnRenderSeg)(SistemaParticulas*, Emissor*, Vec2s*, int, int); // local_88
typedef void (*FnTransformVert)(short*, Vec2s*, int); // FUN_100bb1db
typedef int  (*FnUpdateMotor)(SistemaParticulas*); // Offset 0x0 na vtable Motor

// Constantes mágicas das fórmulas (Fixed Point 16.16 ou similar)
#define FIXED_SHIFT 8
#define FIXED_HALF  (1 << (FIXED_SHIFT - 1)) // 0x80
#define FIXED_SCALE 0x24 // 36.0? Usado na Comp 1 e 2
#define FIXED_SCALE_9 9    // Usado na Comp 3 e 5
#define FIXED_SCALE_5 5    // Usado na Comp 4

int ProcessarFrameParticulas_SistemaEuler(SistemaParticulas *sys, int *pTextureIndices) {
    Emissor *emissores = sys->pEmissores;
    int ticksRestantes = sys->duracaoTotal - 1;
    Emissor *e = (Emissor*)sys->pFirstEmissorData; // sys + 0xC4

    // 1. Loop de Sincronização / Espera
    while ( (sys->frameAtual < sys->frameInicio) ||
            (*(char*)((int)sys->pMotor + 0x11) != 0) || // Flag pausa no motor
            ( (sys->frameAtual == sys->frameInicio) &&
              ( (sys->flagLoop == 0) + sys->contadorTick < (uint)sys->limiteFrames ) )
          ) {
        FnUpdateMotor update = (FnUpdateMotor)sys->pMotor->vtable[0];
        if (update(sys) == 0) return 0; // Falha/Encerramento
    }

    // 2. Iteração Emissores
    int idxTexturaBase = 0;
    void **pCbRender = (void**)((int)emissores + 0x48); // Offset 0x48 no array base?
    int offsetCbRel = -0x44 - (int)emissores;
    int ctxCurvaOffset = 0; // local_4c

    for (int i = 0; i < sys->numEmissores; i++, e = (Emissor*)((int)e + 0x54)) {
        if (!e->ativo) continue;

        int tick = sys->contadorTick;
        int numSegs = e->numSegmentos;
        int numVerts = numSegs + 1; // inferido de +0x1C
        int processCount, startSeg;
        bool isWrapping = false;

        // Determina janela de segmentos a processar
        if (tick < ticksRestantes) {
            startSeg = 0;
            processCount = numSegs * 2; // Inferência: uVar5 = uVar9 * 2. Por que *2? Talvez double buffer ou 2 strips?
            // Nota: O código original faz uVar5 = uVar9 * 2 mas loop vai até local_c (== uVar9).
            // Lock pede uVar5 vértices. Loop itera local_c (==uVar9) segmentos.
            // Cada segmento usa 2 vértices (strip). Logo 2*uVar9 vértices. Correto.
        } else {
            startSeg = e->offsetFase % numSegs;
            if (startSeg == 0) startSeg = numSegs;
            processCount = startSeg;
            isWrapping = true;
        }

        // 3. Lock Vertex Buffer
        FnLockVB lockVB = (FnLockVB)sys->pMotor->vtable[0x20/4]; // Offset 0x20
        short *vbLocked;
        if (tick == 0) {
            vbLocked = (short*)lockVB(sys, *pCbRender, 0, processCount, 0);
        } else {
            vbLocked = (short*)lockVB(sys, *pCbRender, (tick - 1) * numSegs, processCount + numSegs, 0);
            vbLocked += numSegs * 4; // Avança ponteiro (short*) -> + numSegs * 4 bytes? Ou *4 shorts?
            // Original: local_48 += numSegmentos * 4. Como local_48 é int (ptr), +4 bytes por segmento?
            // Stride vértice parece 0x40 bytes (64). +4 bytes é estranho.
            // Inferência: Ajuste de índice no array de ponteiros para vértices (local_48 é array de ptrs?).
            // Ghidra: local_48 = lockVB(...); local_48 += numSegs * 4; local_34 = *(short**)(local_48 + seg*4).
            // => local_48 É UM ARRAY DE PONTEIROS (short**) para cada vértice/segmento.
        }

        // 4. Setup Contexto Curvatura e Callback
        int *ctxCurva = (int*)(e->pContextoCurvaBase + ctxCurvaOffset); // local_8
        CurvatureParams *cp = e->pCurva;
        
        // Carrega denominadores (ushort -> int)
        int denom1 = cp->params[0]; // local_10
        int denom2 = cp->params[1]; // local_28
        int denom3 = cp->params[8]; // local_20
        int denom4 = cp->params[16]; // local_40
        int denom5 = cp->params[9]; // local_18
        int denom6 = cp->params[2]; // local_38

        FnRenderSeg renderSeg = (FnRenderSeg)sys->pRenderCallbacks[offsetCbRel + (int)pCbRender];
        int texIdx = pTextureIndices[idxTexturaBase];
        int vbOffsetAccum = 0; // local_68

        // 5. Loop Segmentos (Strips)
        for (int seg = 0; seg < processCount; seg++) {
            // Resolve ponteiros vértice: Atual, Anterior, Próximo
            // vbLocked é array de short* [processCount + 1?]
            short *vAtual   = ((short**)vbLocked)[seg];
            short *vAnt     = (seg == 0 && !isWrapping) ? vAtual : ((short**)vbLocked)[seg - 1];
            short *vProx    = (seg == processCount - 1 && !isWrapping) ? vAtual : ((short**)vbLocked)[seg + 1];
            
            // Ponteiros para lookahead (v+1) - apontam para o próximo vértice DENTRO da strip (stride 0x40 shorts? bytes?)
            // Original: local_74 = vAtual + 0x40; local_70 = vProx + 0x40.
            // 0x40 = 64 bytes = 32 shorts. Stride vértice = 32 shorts (16 floats?).
            short *vAtual_Next = vAtual + 0x20; // 0x40 bytes / 2 = 0x20 shorts
            short *vAnt_Next   = vAnt   + 0x20;
            short *vProx_Next  = vProx  + 0x20;

            // 6. Loop Vértices na Strip
            for (int v = 0; v < numVerts; v++) {
                Vec2s vertProj;
                FnTransformVert transform = (FnTransformVert)FUN_100bb1db;
                transform(vAtual, &vertProj, 1); // Projeta vértice atual

                // Lookahead para próximo vértice na strip (se não for o último)
                short zProx=0, yProx=0, zProx2=0; // Variáveis temporárias para derivadas
                if (v < numVerts - 1) {
                    zProx  = vAtual_Next[0]; // Z do próximo
                    yProx  = vProx_Next[0];  // Y do próximo (vProx é v+1 no segmento, mas aqui é v+1 na strip?)
                    // Lógica original confusa com local_74/local_70.
                    // Original: local_30=*vAtual, local_78=*vAnt, local_6c=*vProx? Não.
                    // local_30 = *vAnt (local_74), local_78 = *vAtual (local_34), local_7c = *vProx (local_70).
                    // Derivadas usam: (atual - prox), (atual - ant), (prox - 2*atual + ant).
                    // Assumindo ordem: Ant (i-1), Atual (i), Prox (i+1).
                }

                // --- Cálculo Componentes Curvatura (Fixed Point Math) ---
                // Macro helper para a fórmula repetida: (delta * num) / denom com clamp por 2^exp
                // Fórmula: val = (delta * scale * 0x10000 + denom/2) / denom  -> aprox.
                // Original: (denom * 0x80 + delta * scale) / (denom << 8)
                // Clamp: if (exp > 0) max = (1 << exp) - 1.

                // Comp 1: Derivada Z (Atual - Prox) * Scale36 / Denom1
                if (ctxCurva[1] != 0 && vertProj.x == 0) { // local_10a == 0
                    int delta = (vAtual[0] - zProx) * denom1; // Wait. Original: (local_6c - local_1c) * local_10. local_10=denom1.
                    // local_6c = *vAtual (Z?), local_1c = *vAtual_Next (Z next).
                    // delta = (Z_atual - Z_prox) * denom1.
                    // iVar7 = delta * 0x24.
                    // div = (denom2 * 0x80 + iVar7) / (denom2 << 8). denom2 = local_28.
                    // Resultado em local_10a (short).
                    vertProj.x = CalcCurvatura(vAtual[0], zProx, denom1, 0x24, ctxCurva[1], denom2);
                }

                // Comp 2: Derivada Y (Atual - Ant) * Scale36 / Denom3
                if (ctxCurva[2] != 0 && vertProj.y == 0) { // local_fc == 0
                    // delta = (Y_atual - Y_ant) * denom1 (local_10)
                    // scale 0x24, denom = denom3 (local_20), exp = ctxCurva[2]
                    vertProj.y = CalcCurvatura(vAtual[1], vAnt[1], denom1, 0x24, ctxCurva[2], denom3);
                }

                // Comp 3: 2ª Derivada Y (Prox - 2*Atual + Ant) * Scale9 / Denom4
                if (ctxCurva[3] != 0 && local_ec == 0) { // local_ec
                    // delta = (Y_prox - 2*Y_atual + Y_ant) * denom1
                    // scale 9, denom = denom4 (local_40), exp = ctxCurva[3]
                }

                // Comp 4: 3ª Derivada Y? ((Prox - Ant) - (Prox2 - Ant2)) * Scale5 / Denom5
                if (ctxCurva[4] != 0 && local_fa == 0) { // local_fa
                    // delta = ((Y_prox - Y_ant) - (Y_prox2 - Y_ant2)) * denom1
                    // scale 5, denom = denom5 (local_18), exp = ctxCurva[4]
                }

                // Comp 5: 2ª Derivada Z (Prox - 2*Atual + Ant) * Scale9 / Denom6
                if (ctxCurva[5] != 0 && local_108 == 0) { // local_108
                    // delta = (Z_prox - 2*Z_atual + Z_ant) * denom1
                    // scale 9, denom = denom6 (local_38), exp = ctxCurva[5]
                }

                // 7. Submissão Render
                renderSeg(sys, e, &vertProj, texIdx, vbOffsetAccum);

                // Avança ponteiros vértice na strip (stride 0x40 bytes = 32 shorts)
                vAtual    += 0x20;
                vAnt      += 0x20;
                vProx     += 0x20;
                vAtual_Next += 0x20;
                vAnt_Next   += 0x20;
                vProx_Next  += 0x20;
                vbOffsetAccum += e->strideVertice;
            }
            texIdx += e->strideVertice * 4; // Avança textura por segmento
        }

        // Próximo Emissor
        ctxCurvaOffset += 0x18;
        pCbRender++;
        idxTexturaBase++;
    }

    sys->contadorTick++;
    return (sys->contadorTick >= sys->duracaoTotal) ? 4 : 3; // 4=Fim, 3=Continuar
}

// Helper inferido para a matemática fixa repetida
short CalcCurvatura(int valAtual, int valVizinho, int num, int scale, int expPtr, int denom) {
    int delta = (valAtual - valVizinho) * num;
    int scaled = delta * scale;
    int divisor = denom << 8;
    int half = denom * 0x80;
    int res;
    if (scaled < 0) {
        res = (half - scaled) / divisor; // Cuidado: original (half + delta*-scale) -> half - scaled
        res = -res;
    } else {
        res = (half + scaled) / divisor;
    }
    if (expPtr > 0) {
        int maxVal = (1 << expPtr) - 1;
        if (res > maxVal) res = maxVal;
        if (res < -maxVal) res = -maxVal; // Inferido para negativo
    }
    return (short)res;
}
```