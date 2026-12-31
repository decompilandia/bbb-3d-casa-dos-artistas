# Relatório de tradução — `FUN_1004ada0`

## Nome provável (inferência)
`AplicarAmostraAnimacaoAosOssos` / atualização de canais de animação por osso.

A função percorre uma lista de ossos/elementos associados a `param_1`, avalia se existem canais de posição, rotação e escala para o estado atual da animação e copia os valores encontrados para registros de 100 bytes.

## Parâmetros
- `param_1`: ponteiro para estrutura de controle de animação/objeto animado.

## Estruturas e offsets observados

### Estrutura apontada por `param_1`
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x14` | `ptr` | base do array de registros de ossos/elementos |
| `+0x24` | `ptr` | início da lista de elementos a processar |
| `+0x28` | `ptr` | fim da lista de elementos a processar |
| `+0x3c` | `ptr` | estrutura/matrix/transformação passada aos helpers de cálculo |

### Registro de osso/elemento, stride `0x64` (100 bytes) (inferência)
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x10` | `bool` | possui canal de posição |
| `+0x14..+0x1c` | `float[3]` | posição amostrada |
| `+0x20..+0x28` | `float[3]` | posição calculada/auxiliar |
| `+0x11` | `bool` | possui canal de rotação |
| `+0x2c..+0x34` | `float[3]` | rotação amostrada |
| `+0x38..+0x40` | `float[3]` | rotação calculada/auxiliar |
| `+0x12` | `bool` | possui canal de escala |
| `+0x44..+0x50` | `float[4]` | escala amostrada |
| `+0x54..+0x60` | `float[4]` | escala calculada/auxiliar |

Observação: os flags em `+0x10`, `+0x11` e `+0x12` são bytes independentes dentro do mesmo registro.

## Passo a passo
1. Inicializa `local_30 = 0`, usado como deslocamento dentro do array de registros.
2. Calcula a quantidade de elementos a processar a partir de `param_1 + 0x24` e `param_1 + 0x28`, tratando-os como ponteiros para array de 4 bytes.
3. Para cada elemento:
   - Calcula `iVar1 = baseRegistros + local_30`.
   - Testa se existe canal de posição com `FUN_100545f0()`.
   - Se existir:
     - obtém vetor de posição via `FUN_10045f00()`;
     - copia 3 floats para `iVar1 + 0x14`;
     - calcula vetor auxiliar via `FUN_10054740(local_28, param_1 + 0x3c)`;
     - copia 3 floats para `iVar1 + 0x20`.
   - Testa se existe canal de rotação com `FUN_100545d0()`.
   - Se existir:
     - obtém vetor de rotação via `FUN_10045f10()`;
     - copia 3 floats para `iVar1 + 0x2c`;
     - calcula vetor auxiliar via `FUN_10054600(local_1c, param_1 + 0x3c)`;
     - copia 3 floats para `iVar1 + 0x38`.
   - Testa se existe canal de escala com `FUN_100545e0()`.
   - Se existir:
     - obtém vetor de escala via `FUN_10045f20()`;
     - copia 4 floats para `iVar1 + 0x44`;
     - calcula vetor auxiliar via `FUN_10054870(local_10, param_1 + 0x3c)`;
     - copia 4 floats para `iVar1 + 0x54`.
   - Avança `local_30 += 100`.
4. Retorna.

## Chamadas importantes
- `FUN_100545f0()`: testa existência do canal de posição (inferência).
- `FUN_10045f00()`: retorna ponteiro para 3 floats de posição amostrada (inferência).
- `FUN_10054740(dest, param_1 + 0x3c)`: calcula posição auxiliar/transformada (inferência).
- `FUN_100545d0()`: testa existência do canal de rotação (inferência).
- `FUN_10045f10()`: retorna ponteiro para 3 floats de rotação amostrada (inferência).
- `FUN_10054600(dest, param_1 + 0x3c)`: calcula rotação auxiliar/transformada (inferência).
- `FUN_100545e0()`: testa existência do canal de escala (inferência).
- `FUN_10045f20()`: retorna ponteiro para 4 floats de escala amostrada (inferência).
- `FUN_10054870(dest, param_1 + 0x3c)`: calcula escala auxiliar/transformada (inferência).

## Pseudocódigo limpo

```c
void FUN_1004ada0(AnimController *ctrl)
{
    int offset = 0;
    uint count = 0;
    uint total = (ctrl->endList - ctrl->startList) >> 2;

    while (ctrl->startList != 0 && count < total) {
        BoneRecord *bone = (BoneRecord *)((char *)ctrl->boneRecords + offset);

        int hasPos = FUN_100545f0();
        bone->hasPosition = (hasPos != 0);
        if (hasPos != 0) {
            float *pos = FUN_10045f00();
            bone->position[0] = pos[0];
            bone->position[1] = pos[1];
            bone->position[2] = pos[2];

            float *posAux = FUN_10054740(localPos, ctrl->transformOrMatrix);
            bone->positionAux[0] = posAux[0];
            bone->positionAux[1] = posAux[1];
            bone->positionAux[2] = posAux[2];
        }

        int hasRot = FUN_100545d0();
        bone->hasRotation = (hasRot != 0);
        if (hasRot != 0) {
            float *rot = FUN_10045f10();
            bone->rotation[0] = rot[0];
            bone->rotation[1] = rot[1];
            bone->rotation[2] = rot[2];

            float *rotAux = FUN_10054600(localRot, ctrl->transformOrMatrix);
            bone->rotationAux[0] = rotAux[0];
            bone->rotationAux[1] = rotAux[1];
            bone->rotationAux[2] = rotAux[2];
        }

        int hasScale = FUN_100545e0();
        bone->hasScale = (hasScale != 0);
        if (hasScale != 0) {
            float *scale = FUN_10045f20();
            bone->scale[0] = scale[0];
            bone->scale[1] = scale[1];
            bone->scale[2] = scale[2];
            bone->scale[3] = scale[3];

            float *scaleAux = FUN_10054870(localScale, ctrl->transformOrMatrix);
            bone->scaleAux[0] = scaleAux[0];
            bone->scaleAux[1] = scaleAux[1];
            bone->scaleAux[2] = scaleAux[2];
            bone->scaleAux[3] = scaleAux[3];
        }

        offset += 100;
        count++;
    }
}
```