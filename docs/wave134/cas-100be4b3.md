## Relatório de Análise: `FUN_100be4b3` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`Entity_UpdateAnimationState`** ou **`Actor_SetAnimFrameRange`** (inferência)
*   A função manipula offsets `0x14`, `0x18`, `0x1c` de uma subestrutura apontada por `param_1 + 0x188`, típicos de controle de animação (frame inicial, final, atual/velocidade). A lógica seleciona range de frames baseado em um contador/estado (`param_1 + 0x124`, `param_1 + 0x80`, `param_1 + 0x11c`).

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `Entity*` / `Actor*` | `this` | Ponteiro para a estrutura principal da entidade/ator. |

---

### 3. Análise Passo a Passo

1.  **Obtém Subestrutura de Animação**: Lê o ponteiro no offset `0x188` de `param_1` e armazena em `iVar1`. Esta subestrutura parece conter estado de animação (offsets `0x14`, `0x18`, `0x1c`).
2.  **Verifica Modo/Estado Principal (`offset 0x124`)**:
    *   Se `*(int*)(param_1 + 0x124) >= 2`: **Modo Especial/Forçado**.
        *   Define `anim->field_1c = 1` (provavelmente frame fixo ou velocidade 1.0).
        *   Pula para finalização.
    *   Se `< 2`: **Modo Normal/Sequencial**. Prossegue para seleção de range.
3.  **Seleção de Range de Animação (Modo Normal)**:
    *   Compara contador/frame atual (`offset 0x80`) com limite máximo (`offset 0x11c - 1`).
    *   **Caso A: Contador < Limite** (`*(uint*)(p+0x80) < *(int*)(p+0x11c) - 1`):
        *   Lê `DWORD` de `*(p+0x128) + 0xC` (provavelmente `AnimData->startFrame` ou `defaultRangeStart`).
        *   Escreve em `anim->field_1c`.
    *   **Caso B: Contador >= Limite** (Fim de sequência/Loop):
        *   Lê `DWORD` de `*(p+0x128) + 0x48` (provavelmente `AnimData->loopFrameStart` ou `endRangeStart`).
        *   Escreve em `anim->field_1c`.
4.  **Reset de Estado de Animação (Comum a ambos os ramos)**:
    *   Zera `anim->field_14` (offset `0x14`): Provavelmente **`currentFrame`** ou **`frameTimer`**.
    *   Zera `anim->field_18` (offset `0x18`): Provavelmente **`frameDelta`**, **`blendFactor`** ou **`animSpeed`** acumulado.

---

### 4. Globais, Estruturas e Offsets Mapeados

#### Estrutura Principal: `Entity` / `Actor` (`param_1`)
| Offset | Tipo | Nome Inferido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `0x80` | `int` / `uint` | `animFrameCounter` / `sequenceIndex` | Comparado com limite `0x11c`. |
| `0x11c` | `int` | `maxSequenceLength` / `totalFrames` | Limite superior (menos 1) para mudança de range. |
| `0x124` | `int` | `animMode` / `stateFlags` | Se `>= 2` força frame 1. Se `< 2` usa lógica de range. |
| `0x128` | `AnimData*` / `void*` | `pAnimData` | Ponteiro para dados de animação (tables de frames). |
| `0x188` | `AnimState*` / `void*` | `pAnimState` | **Saída**: Ponteiro para estado de runtime da animação. |

#### Subestrutura: `AnimData` (`*(param_1 + 0x128)`)
| Offset | Tipo | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x0C` | `int` / `float` | `startFrame` / `defaultRangeVal` | Valor escrito no `field_1c` se contador < limite. |
| `0x48` | `int` / `float` | `loopStartFrame` / `endRangeVal` | Valor escrito no `field_1c` se contador >= limite. |

#### Subestrutura: `AnimState` (`*(param_1 + 0x188)` = `iVar1`)
| Offset | Tipo | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x14` | `int` / `float` | `currentFrame` / `frameTime` | **Zerado** no final. |
| `0x18` | `int` / `float` | `animSpeed` / `blendWeight` / `nextFrame` | **Zerado** no final. |
| `0x1C` | `int` / `float` | `targetFrame` / `frameRangeStart` / `playbackRate` | **Definido** pela lógica condicional (1, `AnimData+0xC`, ou `AnimData+0x48`). |

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** identificada no corpo.
*   Acesso direto à memória (Load/Store) via offsets. Típico de *inline* de engine Blitz3D (BBB3D) para manipulação de *Entity* / *Mesh* / *AnimSeq*.

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Inferência: Estruturas baseadas em offsets observados
typedef struct AnimData_t {
    char pad_0[0xC];
    float startFrameVal;      // +0x0C
    char pad_1[0x3C];
    float loopStartFrameVal;  // +0x48
} AnimData;

typedef struct AnimState_t {
    char pad_0[0x14];
    float currentFrame;       // +0x14
    float frameDelta;         // +0x18 (inferência: speed/timer)
    float targetFrameOrRate;  // +0x1C
} AnimState;

typedef struct Entity_t {
    char pad_0[0x80];
    int   animFrameCounter;   // +0x80
    char pad_1[0x9C];
    int   animMode;           // +0x124
    char pad_2[0x4];
    AnimData* pAnimData;      // +0x128
    char pad_3[0x5C];
    AnimState* pAnimState;    // +0x188
    char pad_4[0x34];
    int   maxSequenceLength;  // +0x11C (Nota: offset 0x11C < 0x124, ordem real pode variar ou ser union)
} Entity;

void Entity_UpdateAnimationState(Entity* this)
{
    AnimState* animState = this->pAnimState; // offset 0x188
    float newTargetVal;

    // 1. Verifica Modo Especial (ex: Cutscene, Forced Pose, Death)
    if (this->animMode >= 2) { // offset 0x124
        newTargetVal = 1.0f; // Valor fixo (provavelmente frame 1 ou speed 1.0)
    }
    else {
        // 2. Lógica de Transição de Range (Loop vs Intro)
        // Se contador atual < (maxLength - 1) -> usa range inicial
        // Senão (último frame ou fim) -> usa range de loop/fim
        if ((unsigned int)this->animFrameCounter < (unsigned int)(this->maxSequenceLength - 1)) {
            newTargetVal = this->pAnimData->startFrameVal;      // +0xC
        } else {
            newTargetVal = this->pAnimData->loopStartFrameVal;  // +0x48
        }
    }

    // 3. Aplica valor alvo (frame inicial do range ou playback rate)
    animState->targetFrameOrRate = newTargetVal; // offset 0x1C

    // 4. Reseta estado de runtime da animação
    animState->currentFrame = 0.0f; // offset 0x14
    animState->frameDelta   = 0.0f; // offset 0x18
}
```

---

### 7. Observações Finais & Inferências Críticas
1.  **Tipos `float` vs `int`**: Blitz3D usa `float` para frames (permite interpolação). Offsets `0x14, 0x18, 0x1C` são quase certamente `float`. O valor `1` em `*(undefined4*)(iVar1 + 0x1c) = 1` é `1.0f` (IEEE 754 `0x3F800000`).
2.  **Offset `0x11C` vs `0x124`**: No layout da struct `Entity` acima, `0x11C` aparece *antes* de `0x124`. O código acessa ambos independentemente via `param_1`. A ordem no struct C acima foi ajustada para lógica, mas no binário real podem estar em ordem diferente ou em structs aninhadas distintas.
3.  **Semântica do `field_1C`**:
    *   Se `animMode >= 2`: Seta `1.0f`. Pode ser *playback speed* forçado ou *frame index* forçado.
    *   Se Normal: Seta valor vindo de `AnimData` (`+0xC` ou `+0x48`). Sugere **`startFrame`** (início do range de frames a tocar).
    *   Zera `currentFrame` (`0x14`) logo após: Forte indício de **reinício de animação** (seta frame inicial alvo e zera contador atual).
4.  **`animFrameCounter` (`0x80`)**: Conta execuções/loops da sequência atual. Quando atinge `maxSequenceLength - 1`, troca para range de loop (`+0x48`).