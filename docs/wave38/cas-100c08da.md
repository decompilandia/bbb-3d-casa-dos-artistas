# Relatório de tradução — `FUN_100c08da`

## Nome provável (inferência)

**Inicializador de escalonador/redimensionador por frame (imagem ou textura)**.  
A função aloca uma estrutura de controle (`0xA0` bytes), inicializa dois ponteiros de função e, para cada frame/nível, escolhe uma rotina de escala conforme a relação entre dimensões calculadas e dimensões alvo.

## Parâmetros

- `param_1`: ponteiro para objeto principal (provável imagem/textura), contendo vtable, alocador, frames/níveis e dimensões.

## Passo a passo

1. Aloca `0xA0` bytes usando o alocador referenciado por `param_1[1]`.
2. Guarda o ponteiro alocado em `param_1[0x68]`.
3. Inicializa:
   - byte em `puVar4 + 2` com `0`;
   - `puVar4[0] = &LAB_100c0aa9`;
   - `puVar4[1] = FUN_100c0ac3`.
4. Se o byte em `(int)param_1 + 0x10a` for não zero, dispara erro de código `0x19`.
5. Calcula `bVar3`:
   - `true` se `(char)param_1[0x12] != 0` e `param_1[0x46] >= 2`;
   - caso contrário `false`.
6. Se `param_1[9] > 0`, percorre os frames/níveis:
   - `piVar9` inicia em `param_1[0x31] + 0x24` e avança `0x15` ints (`0x54` bytes) por item.
   - Calcula:
     - `iVar5 = (piVar9[-7] * *piVar9) / param_1[0x46]`
     - `iVar6 = (piVar9[-6] * *piVar9) / param_1[0x46]`
   - `iVar1 = param_1[0x44]`, `iVar2 = param_1[0x45]`.
   - Armazena `iVar6` em `puVar4[25 + i]`.
   - Se o frame estiver inativo (`(char)piVar9[3] == 0`), usa `&LAB_100c0b9b`.
   - Se `iVar5 == iVar1` e `iVar6 == iVar2`, usa `&LAB_100c0b90`.
   - Caso contrário, seleciona rotina conforme proporções:
     - se `iVar5 * 2 == iVar1`:
       - se `iVar6 == iVar2`: usa `FUN_100c0d57` se `bVar3` e `piVar9[1] > 2`, senão `FUN_100c0c8e`;
       - senão, se também `iVar6 * 2 == iVar2`: usa `FUN_100c0dfb` e seta byte `puVar4 + 2 = 1` se `bVar3` e `piVar9[1] > 2`, senão `FUN_100c0ce5`;
       - senão segue para o caso geral.
     - caso geral: se `iVar1 % iVar5 == 0` e `iVar2 % iVar6 == 0`, usa `FUN_100c0ba3` e grava fatores byte em `puVar4 + 0x8c + i` e `puVar4 + 0x96 + i`;
     - senão dispara erro `0x26`.
   - Nos casos que exigem escala (ramo `else`), aloca/obtém buffer via `FUN_100bb185(param_1[0x17], param_1[0x44], param_1[0x45])` e método em `param_1[1] + 8`, guardando em `puVar4[3 + i]`.
7. Retorna.

## Globais / estruturas e offsets

### Objeto principal (`param_1`)

| Offset | Índice int | Uso |
|---|---:|---|
| `0x00` | `[0]` | vtable; usada para disparo de erro |
| `0x04` | `[1]` | gerenciador de memória/allocator |
| `0x24` | `[9]` | quantidade de frames/níveis |
| `0x48` | `[0x12]` | byte/flag usado em `bVar3` |
| `0x5c` | `[0x17]` | objeto passado a `FUN_100bb185` |
| `0xc4` | `[0x31]` | ponteiro para array de frames/níveis |
| `0x10a` | byte | flag de estado; se não zero, erro `0x19` |
| `0x110` | `[0x44]` | largura alvo/base (`iVar1`) |
| `0x114` | `[0x45]` | altura alvo/base (`iVar2`) |
| `0x118` | `[0x46]` | denominador/limite numérico; `>= 2` habilita `bVar3` |
| `0x1a0` | `[0x68]` | ponteiro para estrutura alocada (`puVar4`) |

### Frame/nível (stride `0x54` bytes)

`piVar9` aponta para `frame + 0x24` bytes.

| Campo | Offset no frame | Uso |
|---|---:|---|
| `piVar9[-7]` | `+0x08` | inteiro usado no cálculo de `iVar5` |
| `piVar9[-6]` | `+0x0c` | inteiro usado no cálculo de `iVar6` |
| `*piVar9` | `+0x24` | multiplicador usado em `iVar5`/`iVar6` |
| `piVar9[1]` | `+0x28` | inteiro; comparado com `2` |
| `piVar9[3]` | `+0x30` | byte/flag de ativo/inativo |

### Estrutura alocada (`puVar4`, tamanho `0xA0`)

| Offset | Uso |
|---|---|
| `+0x00` | `&LAB_100c0aa9` |
| `+0x04` | `FUN_100c0ac3` |
| `+0x08` | byte flag; pode virar `1` no caminho 2x2 suavizado |
| `+0x0c + 4*i` | buffer/objeto retornado pelo alocador (`puVar8[-10]`) |
| `+0x34 + 4*i` | ponteiro de função de escala do frame (`*puVar8`) |
| `+0x64 + 4*i` | `iVar6` calculado para o frame |
| `+0x8c + i` | fator X byte, quando usa `FUN_100c0ba3` |
| `+0x96 + i` | fator Y byte, quando usa `FUN_100c0ba3` |

## Chamadas importantes

- Alocador: `(**(code **)param_1[1])(param_1, 1, 0xa0)`
- Erro: `*(vtable + 0x14) = código; (*vtable)(param_1)` com códigos `0x19` e `0x26`
- `FUN_100bb185(param_1[0x17], param_1[0x44], param_1[0x45])`
- Método do alocador em `+8`: `(**(code **)(param_1[1] + 8))(param_1, 1, uVar7)`
- Rotinas selecionáveis:
  - `&LAB_100c0aa9`
  - `FUN_100c0ac3`
  - `&LAB_100c0b9b`
  - `&LAB_100c0b90`
  - `FUN_100c0d57`
  - `FUN_100c0c8e`
  - `FUN_100c0dfb`
  - `FUN_100c0ce5`
  - `FUN_100c0ba3`

## Pseudocódigo limpo

```c
void FUN_100c08da(Objeto *obj)
{
    Scaler *sc = obj->alloc(obj, 1, 0xA0);
    obj->scaler = sc;

    sc->flag_byte = 0;
    sc->fn0 = &LAB_100c0aa9;
    sc->fn1 = FUN_100c0ac3;

    if (obj->byte_10a)
        obj->erro(0x19);

    int suavizado = (obj->byte_48 && obj->denom_118 >= 2);

    int n = obj->frame_count;          /* offset 0x24 */
    ScalerFrame *sf = &sc->frames[0];  /* offset 0x34 */
    Frame *f = (Frame *)(obj->frames + 0x24); /* stride 0x54 */

    for (int i = 0; i < n; i++) {
        int calcW = (f->campo_08 * f->campo_24) / obj->denom_118;
        int calcH = (f->campo_0c * f->campo_24) / obj->denom_118;

        int targetW = obj->campo_110;
        int targetH = obj->campo_114;

        sc->calcH[i] = calcH; /* offset 0x64 */

        if (f->ativo_30 == 0) {
            sc->scaleFn[i] = &LAB_100c0b9b;
        }
        else if (calcW == targetW && calcH == targetH) {
            sc->scaleFn[i] = &LAB_100c0b90;
        }
        else {
            if (calcW * 2 == targetW) {
                if (calcH == targetH) {
                    if (suavizado && f->campo_28 > 2)
                        sc->scaleFn[i] = FUN_100c0d57;
                    else
                        sc->scaleFn[i] = FUN_100c0c8e;
                }
                else if (calcW * 2 == targetW && calcH * 2 == targetH) {
                    if (suavizado && f->campo_28 > 2) {
                        sc->scaleFn[i] = FUN_100c0dfb;
                        sc->flag_byte = 1;
                    }
                    else {
                        sc->scaleFn[i] = FUN_100c0ce5;
                    }
                }
                else {
                    goto caso_geral;
                }
            }
            else {
            caso_geral:
                if (targetW % calcW == 0 && targetH % calcH == 0) {
                    sc->scaleFn[i] = FUN_100c0ba3;
                    sc->factorX[i] = (unsigned char)(targetW / calcW); /* 0x8c */
                    sc->factorY[i] = (unsigned char)(targetH / calcH); /* 0x96 */
                }
                else {
                    obj->erro(0x26);
                }
            }

            void *buf = FUN_100bb185(obj->campo_5c, targetW, targetH);
            buf = obj->alloc_method_8(obj, 1, buf);
            sc->buffer[i] = buf; /* offset 0x0c */
        }

        f = (Frame *)((char *)f + 0x54);
    }
}
```