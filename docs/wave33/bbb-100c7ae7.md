# Relatório de tradução — `FUN_100c7ae7`

## Nome provável
**Preparação de escalonamento/conversão de frames para dimensões-alvo** (inferência).  
A função aloca uma estrutura de controle, calcula dimensões escaladas de cada frame/elemento e escolhe uma rotina de cópia/escala adequada, criando buffers de destino quando necessário.

## Parâmetros
- `int *param_1` — ponteiro para a estrutura principal do objeto/contexto (inferência: imagem/textura ou descritor equivalente).

## Passo a passo
1. Aloca um bloco de `0xA0` bytes usando a rotina apontada por `param_1[1]`.
2. Armazena o bloco em `param_1[0x68]`.
3. Inicializa:
   - byte em `bloco + 2` como `0`;
   - `bloco[0] = &LAB_100c7cb6`;
   - `bloco[1] = FUN_100c7cd0`.
4. Se o byte em `(int)param_1 + 0x10a` for não zero, sinaliza erro interno `0x19`.
5. Define `bVar3` como verdadeiro somente se:
   - o byte em `param_1[0x12]` for não zero; e
   - `param_1[0x46] >= 2`.
   - Inferência: condição para uso de rotinas de escala com tratamento de transparência/alpha.
6. Itera `param_1[9]` vezes, uma por frame/elemento:
   - `piVar9` aponta para o elemento atual, com stride de `0x15` inteiros, partindo de `param_1[0x31] + 0x24`.
   - Calcula:
     - `iVar5 = (piVar9[-7] * (*piVar9)) / param_1[0x46]`
     - `iVar6 = (piVar9[-6] * (*piVar9)) / param_1[0x46]`
   - Obtém dimensões-alvo:
     - `iVar1 = param_1[0x44]`
     - `iVar2 = param_1[0x45]`
   - Armazena `iVar6` em `puVar8[0xc]`.
   - Se `piVar9[3]` for byte zero, usa `LAB_100c7da8` (inferência: cópia direta).
   - Senão, se `iVar5 == iVar1` e `iVar6 == iVar2`, usa `LAB_100c7d9d` (inferência: cópia 1:1).
   - Senão, tenta casos de dobro de dimensão:
     - se `iVar5 * 2 == iVar1`:
       - se `iVar6 == iVar2`, escolhe scaler de dobro em largura, com variante alpha se `bVar3` e `piVar9[1] > 2`;
       - senão, se ambas as dimensões calculadas dobradas coincidirem com o alvo, escolhe scaler de dobro em ambas as dimensões, podendo marcar `bloco[2] = 1`;
       - caso contrário, segue para verificação de divisibilidade.
   - Se não houve caso de dobro, verifica se as dimensões-alvo são múltiplas das calculadas:
     - se sim, usa `FUN_100c7db0` e grava fatores de escala em bytes do bloco;
     - se não, sinaliza erro interno `0x26`.
   - Nos casos que não são cópia direta/1:1, cria um buffer/superfície via `FUN_100c2391(param_1[0x17], param_1[0x44], param_1[0x45])` e registra/aloca via `param_1[1] + 8`, armazenando o resultado em `puVar8[-10]`.
7. Avança os ponteiros e repete até processar todos os elementos.

## Globais/estruturas e offsets

### Estrutura principal (`param_1`, `int *`)
| Offset (int) | Offset (bytes) | Uso |
|---|---:|---|
| `param_1[0]` | `0x00` | Ponteiro usado para sinalização/erro (inferência: vtable ou handler). |
| `param_1[1]` | `0x04` | Ponteiro para rotinas de alocação. |
| `param_1[9]` | `0x24` | Quantidade de frames/elementos. |
| `param_1[0x12]` | `0x48` | Byte de flag (inferência: alpha/transparência ou modo). |
| `param_1[0x17]` | `0x5C` | Argumento para `FUN_100c2391` (inferência: contexto/formato). |
| `param_1[0x31]` | `0xC4` | Ponteiro para array/base de frames/elementos. |
| `param_1[0x44]` | `0x110` | Largura alvo. |
| `param_1[0x45]` | `0x114` | Altura alvo. |
| `param_1[0x46]` | `0x118` | Divisor/fator base do cálculo de dimensões. |
| `param_1[0x68]` | `0x1A0` | Ponteiro para o bloco alocado de `0xA0`. |
| byte em `(int)param_1 + 0x10A` | `0x10A` | Flag de validação/erro. |

### Bloco alocado (`puVar4`, tamanho `0xA0`)
| Posição | Uso |
|---|---|
| `bloco[0]` | `&LAB_100c7cb6` |
| `bloco[1]` | `FUN_100c7cd0` |
| byte em `bloco + 2` | Flag de uso de scaler 2x2 (inferência). |
| a partir de `bloco + 0x34` (`bloco + 13`) | Array de ponteiros de função por frame (`puVar8`). |
| `puVar8[0xC]` | Armazena `iVar6` (inferência: altura calculada). |
| `puVar8[-10]` | Armazena buffer/superfície criado. |
| bytes em `bloco + 0x8C + índice` | Fator de escala horizontal. |
| bytes em `bloco + 0x96 + índice` | Fator de escala vertical. |

### Frame/elemento (stride `0x54` bytes; `piVar9` inicia em `base + 0x24`)
| Campo | Inferência |
|---|---|
| `piVar9[-7]` | Largura de origem. |
| `piVar9[-6]` | Altura de origem. |
| `*piVar9` | Numerador/fator de escala. |
| `piVar9[1]` | Valor comparado com `2` (inferência: flags/formato/contagem). |
| `piVar9[3]` | Byte de flag; se zero, caminho direto. |

## Chamadas importantes
- Alocação do bloco: `(**(code **)param_1[1])(param_1, 1, 0xA0)`
- Sinalização de erro `0x19`: `*(...)=0x19; (**param_1)(param_1)`
- Sinalização de erro `0x26`: `*(...)=0x26; (**param_1)(param_1)`
- Criação de buffer/superfície: `FUN_100c2391(param_1[0x17], param_1[0x44], param_1[0x45])`
- Registro/alocação secundária: `(**(code **)(param_1[1] + 8))(param_1, 1, uVar7)`
- Rotinas de cópia/escala atribuídas:
  - `LAB_100c7da8`
  - `LAB_100c7d9d`
  - `FUN_100c7e9a`
  - `FUN_100c7f63`
  - `FUN_100c7ef1`
  - `FUN_100c8006`
  - `FUN_100c7db0`
- Rotinas armazenadas no bloco:
  - `LAB_100c7cb6`
  - `FUN_100c7cd0`

## Pseudocódigo limpo

```c
void FUN_100c7ae7(int *ctx)
{
    ScaleInfo *si = alloc(ctx, 1, 0xA0);
    ctx[0x68] = (int)si;

    si->flag2x2 = 0;
    si->fn0 = LAB_100c7cb6;
    si->fn1 = FUN_100c7cd0;

    if (byte_at(ctx, 0x10A) != 0) {
        error(ctx, 0x19);
    }

    int useAlphaScaler = (byte_at(ctx, 0x48) != 0) && (ctx[0x46] >= 2);

    int count = ctx[9];
    ScaleEntry *entry = &si->entries[0];          /* inferência: si + 13 ints */
    FrameElem *frame = (FrameElem *)(ctx[0x31] + 0x24);

    for (int i = 0; i < count; i++) {
        int scaledW = (frame[-7] * frame[0]) / ctx[0x46];
        int scaledH = (frame[-6] * frame[0]) / ctx[0x46];

        int targetW = ctx[0x44];
        int targetH = ctx[0x45];

        entry[12] = scaledH;                     /* puVar8[0xC] */

        if (frame[3] == 0) {
            entry[0] = LAB_100c7da8;
        }
        else if (scaledW == targetW && scaledH == targetH) {
            entry[0] = LAB_100c7d9d;
        }
        else if (scaledW * 2 == targetW) {
            if (scaledH == targetH) {
                if (useAlphaScaler && frame[1] > 2) {
                    entry[0] = FUN_100c7f63;
                } else {
                    entry[0] = FUN_100c7e9a;
                }
            } else {
                if (scaledW * 2 != targetW || scaledH * 2 != targetH) {
                    goto check_divisible;
                }
                if (useAlphaScaler && frame[1] > 2) {
                    entry[0] = FUN_100c8006;
                    si->flag2x2 = 1;
                } else {
                    entry[0] = FUN_100c7ef1;
                }
            }
        } else {
        check_divisible:
            if (targetW % scaledW == 0 && targetH % scaledH == 0) {
                entry[0] = FUN_100c7db0;
                si->scaleX[i] = (char)(targetW / scaledW);
                si->scaleY[i] = (char)(targetH / scaledH);
            } else {
                error(ctx, 0x26);
                /* Em caso de erro, não cria buffer para este elemento. */
                goto next;
            }
        }

        /* Criação de buffer ocorre nos casos que não são cópia direta/1:1. */
        if (entry[0] != LAB_100c7da8 && entry[0] != LAB_100c7d9d) {
            uVar7 = FUN_100c2391(ctx[0x17], targetW, targetH);
            entry[-10] = alloc2(ctx, 1, uVar7);
        }

    next:
        i_unused: (void)0;
        entry++;
        frame += 0x15;
    }
}
```