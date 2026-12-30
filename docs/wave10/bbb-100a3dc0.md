# Relatório de decompilação — `FUN_100a3dc0`

## Nome provável (inferência)

`AplicarSkinningPorOsso` / `AtualizarVerticesSkin` — função de aplicação de pesos/coeficientes de skinning a blocos de floats de vértices.  
Inferência baseada em: tabelas por osso (`bone * 0x120` bytes), índices de osso vindos de `param_2`, valor sentinela `7` (“sem osso”), e operação `v = v * coefA; outroBuffer = v_original * coefB`.

## Parâmetros (inferência de tipos)

| Parâmetro | Tipo visto | Uso provável |
|---|---|---|
| `param_1` | `int`/endereço de bytes | Buffer de floats de vértices/atributos. É tratado como endereço em bytes. |
| `param_2` | `int *` | Tabela de índices de osso/grupos. |
| `param_3` | `struct *` | Descritor do cluster/skin, com campos em offsets `0x0c`, `0x10`, `0x14`, `0x30`, `0x3c`. |
| `param_4` | originalmente `undefined4 *`, mas usado como `int` | ID do osso/malha. Seu valor original é salvo em `boneId`; depois a variável é reatribuída a tabelas de coeficientes. |
| `param_5` | `undefined4 *` | Usado apenas como flag de seleção de conjunto de coeficientes (`NULL` ou não). |
| `param_6` | `int *` | Flag de seleção de modo/tabelas alternativas (`NULL` ou não). |

## Visão geral do fluxo

1. Salva `boneId = (int)param_4`.
2. Seleciona duas tabelas de coeficientes `coefA` e `coefB` conforme `param_5` e `param_6`.
3. Se `param_3->mode == 2` (`+0x10`), executa caminho com 3 grupos principais e, opcionalmente, um bloco final (“tail”).
4. Caso contrário, executa caminho linear com grupos de `param_3->startGroup` (`+0x3c`) até 21, mais um grupo extra.
5. Em cada grupo, para cada osso diferente de `7`, multiplica floats do buffer por `coefA[osso]` e grava o valor original multiplicado por `coefB[osso]` em `buffer + 0x240` floats.

## Seleção de coeficientes

- `param_6 == NULL`:
  - `param_5 == NULL`: `coefA = DAT_1010e2f8`, `coefB = DAT_1010e378`
  - `param_5 != NULL`: `coefA = DAT_1010e338`, `coefB = DAT_1010e3b8`
- `param_6 != NULL`:
  - `bit = param_3->flags & 1` (`+0x0c`)
  - `param_5 == NULL`: `coefA = DAT_1010e478 + bit*0x10`, `coefB = DAT_1010e578 + bit*0x10`
  - `param_5 != NULL`: `coefA = DAT_1010e3f8 + bit*0x10`, `coefB = DAT_1010e4f8 + bit*0x10`

As tabelas globais acima são inferidas como arrays de floats.

## Estruturas e offsets

### `param_3` — descritor de cluster (inferência)

| Offset | Tipo | Nome provável |
|---|---|---|
| `+0x0c` | `uint` | flags; bit 0 seleciona subconjunto de coeficientes |
| `+0x10` | `int` | modo: `2` = caminho especial; outro = caminho linear |
| `+0x14` | `int` | deslocamento usado em índices de `param_2` |
| `+0x30` | `int[3]` | grupos principais no modo 2 |
| `+0x3c` | `int` | grupo inicial no modo linear / grupo tail no modo 2 |

### Tabelas globais por osso

Stride inferido: `72 inteiros = 0x120 bytes` por `boneId`.

| Global | Uso |
|---|---|
| `DAT_100eb540` | índice inicial de float para um grupo |
| `DAT_100eb59c` | quantidade de floats de um grupo |
| `DAT_100eb5f4` | índice inicial de subgroup; count em `+14` inteiros dentro da mesma linha |
| `DAT_100eb5f0` | quantidade do grupo extra no caminho linear |
| `DAT_100eb624` | índice inicial do grupo extra no modo 2 |
| `DAT_100eb65c` | quantidade do grupo extra no modo 2 |

### Buffer `param_1`

- Tratado como endereço em bytes.
- `p[0x240]` acessa float em offset `0x240` floats a partir da posição atual.
- Em blocos com `p += 3`, processa componentes espaçadas de 3 floats.
- Em blocos com `p += 1`, processa floats contíguos.

## Caminho modo 2 (`param_3->mode == 2`)

1. `tailEnabled = (param_3->offset14 != 0)`.
2. Para `outer = 0..2`:
   - `g = param_3->groups[outer]`.
   - Se `g > 3`, desabilita tail.
   - Se `g < 12`:
     - Para `k = g*3; k < 36; k += 3`:
       - `boneIndex = param_2[k - offset14 + outer]`.
       - Se `boneIndex != 7`:
         - `count = tabelaSubgroup[ROW(boneId) + g + (k/3 - g?)][14]` (inferência: subgroup correspondente).
         - `start = tabelaSubgroup[ROW(boneId) + ...]`.
         - Para `count` vezes: `old=*p; *p=old*coefA[boneIndex]; p[0x240]=old*coefB[boneIndex]; p+=3`.
   - `boneIndex2 = param_2[33 + outer - offset14]` (offset `0x84` bytes).
   - Se `boneIndex2 != 7`, aplica coeficientes usando `DAT_100eb624` e `DAT_100eb65c`, com `p += 3`.
3. Se `tailEnabled`:
   - `group0 = param_3->startGroup` (`+0x3c`).
   - `cursor = DAT_100eb540[ROW(boneId)+group0]`.
   - Se `group0 < 8`:
     - Para 8 grupos a partir de `group0`:
       - `boneIndex = param_2[group0 + t]`.
       - `count = DAT_100eb59c[ROW(boneId)+group0+t]`.
       - Se `boneIndex == 7`: `cursor += count`.
       - Senão: aplica coeficientes em floats contíguos (`p += 1`), atualizando `cursor`.

## Caminho linear (`param_3->mode != 2`)

1. `group0 = param_3->startGroup` (`+0x3c`).
2. `cursor = DAT_100eb540[ROW(boneId)+group0]`.
3. Se `group0 < 21`:
   - Para 21 grupos a partir de `group0`:
     - `boneIndex = param_2[group0 + t]`.
     - `count = DAT_100eb59c[ROW(boneId)+group0+t]`.
     - Se `boneIndex == 7`: `cursor += count`.
     - Senão: aplica coeficientes em floats contíguos.
4. `boneIndex = param_2[20]` (offset `0x50` bytes).
5. Se `boneIndex != 7`:
   - `count = DAT_100eb5f0[ROW(boneId)]`.
   - Aplica coeficientes em floats contíguos a partir de `cursor`.

## Chamadas importantes

Nenhuma chamada de função explícita aparece no decompilado. A função realiza apenas leituras/escritas em tabelas globais e no buffer `param_1`.

## Pseudocódigo limpo

```c
#define ROW(b) ((b) * 72)

void FUN_100a3dc0(int param_1, int *param_2, Cluster *param_3,
                   int param_4, void *param_5, int *param_6)
{
    int boneId = (int)param_4;   // valor original salvo
    float *coefA, *coefB;

    /* selecao de tabelas de coeficientes */
    if (param_6 == NULL) {
        if (param_5 == NULL) {
            coefA = DAT_1010e2f8; coefB = DAT_1010e378;
        } else {
            coefA = DAT_1010e338; coefB = DAT_1010e3b8;
        }
    } else {
        uint bit = param_3->flags & 1;
        if (param_5 == NULL) {
            coefA = DAT_1010e478 + bit * 0x10;
            coefB = DAT_1010e578 + bit * 0x10;
        } else {
            coefA = DAT_1010e3f8 + bit * 0x10;
            coefB = DAT_1010e4f8 + bit * 0x10;
        }
    }

    if (param_3->mode == 2) {
        int offset14 = param_3->offset14;
        bool tailEnabled = (offset14 != 0);
        int *groups = param_3->groups; /* +0x30 */

        for (int outer = 0; outer < 3; outer++) {
            int g = groups[outer];
            if (g > 3) tailEnabled = false;

            if (g < 12) {
                int k = g * 3;
                int *sub = &DAT_100eb5f4[ROW(boneId) + g];

                while (k < 0x24) {
                    int boneIndex = param_2[k - offset14 + outer];
                    if (boneIndex != 7) {
                        int count = sub[14];
                        float fa = coefA[boneIndex];
                        float fb = coefB[boneIndex];
                        if (count > 0) {
                            float *p = (float *)(param_1 + (sub[0] + outer) * 4);
                            for (int i = 0; i < count; i++) {
                                float old = *p;
                                *p = old * fa;
                                p[0x240] = old * fb;
                                p += 3;
                            }
                        }
                    }
                    k += 3;
                    sub += 1;
                }
            }

            int boneIndex2 = param_2[33 + outer - offset14]; /* +0x84 bytes */
            if (boneIndex2 != 7) {
                float fa = coefA[boneIndex2];
                float fb = coefB[boneIndex2];
                int count2 = DAT_100eb65c[ROW(boneId)];
                if (count2 > 0) {
                    float *p = (float *)(param_1 +
                        (DAT_100eb624[ROW(boneId)] + outer) * 4);
                    for (int i = 0; i < count2; i++) {
                        float old = *p;
                        *p = old * fa;
                        p[0x240] = old * fb;
                        p += 3;
                    }
                }
            }
        }

        if (tailEnabled) {
            int group0 = param_3->startGroup; /* +0x3c */
            int cursor = DAT_100eb540[ROW(boneId) + group0];

            if (group0 < 8) {
                int remaining = 8 - group0;
                int *idx = &param_2[group0];
                int *cntTbl = &DAT_100eb59c[ROW(boneId) + group0];

                for (int t = 0; t < remaining; t++) {
                    int boneIndex = idx[t];
                    int count = cntTbl[t];
                    if (boneIndex == 7) {
                        cursor += count;
                    } else {
                        float fa = coefA[boneIndex];
                        float fb = coefB[boneIndex];
                        if (count > 0) {
                            int byteOff = cursor * 4;
                            cursor += count;
                            float *p = (float *)(param_1 + byteOff);
                            for (int i = 0; i < count; i++) {
                                float old = *p;
                                *p = old * fa;
                                p[0x240] = old * fb;
                                p += 1;
                            }
                        }
                    }
                }
            }
        }
    } else {
        int group0 = param_3->startGroup; /* +0x3c */
        int cursor = DAT_100eb540[ROW(boneId) + group0];

        if (group0 < 0x15) {
            int remaining = 0x15 - group0;
            int *idx = &param_2[group0];
            int *cntTbl = &DAT_100eb59c[ROW(boneId) + group0];

            for (int t = 0; t < remaining; t++) {
                int boneIndex = idx[t];
                int count = cntTbl[t];
                if (boneIndex == 7) {
                    cursor += count;
                } else {
                    float fa = coefA[boneIndex];
                    float fb = coefB[boneIndex];
                    if (count > 0) {
                        int byteOff = cursor * 4;
                        cursor += count;
                        float *p = (float *)(param_1 + byteOff);
                        for (int i = 0; i < count; i++) {
                            float old = *p;
                            *p = old * fa;
                            p[0x240] = old * fb;
                            p += 1;
                        }
                    }
                }
            }
        }

        int boneIndex = param_2[20]; /* +0x50 bytes */
        if (boneIndex != 7) {
            float fa = coefA[boneIndex];
            float fb = coefB[boneIndex];
            int count = DAT_100eb5f0[ROW(boneId)];
            if (count > 0) {
                float *p = (float *)(param_1 + cursor * 4);
                for (int i = 0; i < count; i++) {
                    float old = *p;
                    *p = old * fa;
                    p[0x240] = old * fb;
                    p += 1;
                }
            }
        }
    }
}
```