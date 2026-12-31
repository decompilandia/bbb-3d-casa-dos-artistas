# Relatório de decompilação — `FUN_1009ede4`

## Nome provável
Rotina de **cópia/blit de buffer de pixels com tratamento de segmentação/quebra (wrap)** entre fonte e destino (inferência).

## Assinatura
```c
void FUN_1009ede4(int param_1, int param_2);
```
- `param_1`: dimensão/quantidade inicial associada ao destino/fonte; pode ser alterada internamente pela rotina de travamento do destino (inferência).
- `param_2`: dimensão/quantidade inicial associada à fonte; é sobrescrita pela rotina de obtenção da fonte e passa a representar tamanho/segmento da fonte (inferência).

## Visão geral
A função obtém segmentos contíguos de uma fonte e de um destino, copia os bytes considerando possíveis quebras em buffers circulares/segmentados, libera ambos os lados e atualiza um contador/posição global do destino. Flags em `0x13c` podem dobrar dimensões/offsets antes da operação.

## Passo a passo
1. Lê o contexto global `PTR_DAT_100e885c`.
2. Obtém `iVar1 = ctx + 0x1520` (objeto/superfície de destino, inferência) e `iVar3 = ctx + 0x1514` (posição/offset atual no destino, inferência).
3. Inicializa `iVar2 = param_1`, `iVar4 = param_2`.
4. Se `iVar1->flags & 0x10`, dobra `iVar2`, `iVar3` e `iVar4`.
5. Se `iVar1->flags & 0x40`, dobra novamente `iVar2`, `iVar3` e `iVar4`.
6. Chama o método virtual do contexto em offset `0x60`, passando dimensões ajustadas e recebendo ponteiros/tamanhos da fonte:
   - `local_c`, `local_8`: segmentos da fonte;
   - `param_2`: tamanho/segmento principal da fonte (sobrescrito);
   - `local_1c`: tamanho do segundo segmento da fonte.
7. Chama `FUN_1008b13d` no destino, passando offset/tamanho ajustados, recebendo:
   - `local_14`, `local_10`: segmentos do destino;
   - `param_1`: tamanho/segmento principal do destino (possivelmente alterado);
   - `local_18`: tamanho do segundo segmento do destino.
8. Se existirem segmentos válidos em `local_14` e `local_c`, copia os dados:
   - Se `param_2 < param_1`: copia primeiro segmento da fonte e completa o primeiro segmento do destino com o segundo segmento da fonte; depois copia o restante para o segundo segmento do destino.
   - Caso contrário: copia o primeiro segmento do destino da fonte; copia o excedente da fonte para o segundo segmento do destino; depois copia o segundo segmento da fonte para a posição correspondente.
9. Chama `FUN_1008b305(iVar1)` para destravar/liberar o destino.
10. Chama o método virtual do contexto em offset `0x64`, liberando/commitando a fonte.
11. Chama `FUN_1008b1c7` para finalizar/commitar o destino.
12. Se `iVar1->flags & 0x10`, divide `param_1` por 2.
13. Se `iVar1->flags & 0x40`, divide `param_1` por 2.
14. Atualiza `ctx + 0x1514 += param_1`.
15. Se houver segundo segmento no destino (`local_18 != 0`) ou o contador atingir/exceder `iVar1 + 0x10c`, então:
    - se `ctx + 0x151c == 0`, zera `ctx + 0x150c`;
    - senão subtrai `iVar1 + 0x10c` de `ctx + 0x1514`.

## Globais, estruturas e offsets

### Contexto global
- `PTR_DAT_100e885c`: ponteiro para estrutura/contexto principal (inferência).

| Offset | Uso inferido |
|---|---|
| `+0x150c` | byte de estado/flag resetado ao fim em determinado modo |
| `+0x1514` | posição/offset acumulado no destino |
| `+0x151c` | byte de modo/flag de wrap ou buffer circular |
| `+0x1520` | ponteiro para objeto/superfície de destino (`iVar1`) |

### Objeto de destino (`iVar1`)
| Offset | Uso inferido |
|---|---|
| `+0x10c` | limite/tamanho usado para wrap/controle do buffer |
| `+0x13c` | flags de formato/escala; bits `0x10` e `0x40` dobram dimensões |

### Métodos virtuais do contexto
| Offset vtable | Chamada |
|---|---|
| `+0x60` | obtém segmentos/ponteiros da fonte |
| `+0x64` | libera/commita a fonte |

## Chamadas importantes
- `FUN_1008b13d`: trava/obtém segmentos do destino a partir de offset e tamanho.
- `FUN_1008b305`: destrava/libera o destino.
- `FUN_1008b1c7`: finaliza/commita o destino.
- `FUN_10076400`: cópia de memória (`memcpy`, inferência).
- Método virtual `+0x60` do contexto: obtém segmentos da fonte.
- Método virtual `+0x64` do contexto: libera/commita a fonte.

## Pseudocódigo limpo
```c
void FUN_1009ede4(int param_1, int param_2)
{
    ctx = PTR_DAT_100e885c;

    dstObj = ctx->field_1520;          // iVar1
    dstPos = ctx->field_1514;          // iVar3

    w = param_1;                      // iVar2
    h = param_2;                      // iVar4

    if (dstObj->flags & 0x10) {
        w *= 2;
        dstPos *= 2;
        h *= 2;
    }
    if (dstObj->flags & 0x40) {
        w *= 2;
        dstPos *= 2;
        h *= 2;
    }

    // Fonte: até dois segmentos contíguos
    ctx->vt[0x60](w, h,
                  &src1, &src2,
                  &srcSeg1Size, &srcSeg2Size);

    // Destino: até dois segmentos contíguos
    FUN_1008b13d(dstObj, dstPos, h,
                 &dst1, &dst2,
                 &dstSeg1Size, &dstSeg2Size);

    if (dst1 != 0 && src1 != 0) {
        if (srcSeg1Size < dstSeg1Size) {
            memcpy(dst1, src1, srcSeg1Size);
            if (src2 != 0) {
                memcpy(dst1 + srcSeg1Size, src2,
                       dstSeg1Size - srcSeg1Size);
            }
            if (dst2 != 0 && dstSeg2Size != 0) {
                memcpy(dst2,
                       src2 + (dstSeg1Size - srcSeg1Size),
                       dstSeg2Size);
            }
        } else {
            memcpy(dst1, src1, dstSeg1Size);
            if (dst2 != 0) {
                memcpy(dst2, src1 + dstSeg1Size,
                       srcSeg1Size - dstSeg1Size);
            }
            if (src2 != 0 && srcSeg2Size != 0) {
                memcpy(dst2 + (srcSeg1Size - dstSeg1Size),
                       src2, srcSeg2Size);
            }
        }
    }

    FUN_1008b305(dstObj);
    ctx->vt[0x64](src1, src2, srcSeg1Size, srcSeg2Size);
    FUN_1008b1c7(dstObj, dst1, dst2, dstSeg1Size, dstSeg2Size);

    if (dstObj->flags & 0x10) dstSeg1Size >>= 1;
    if (dstObj->flags & 0x40) dstSeg1Size >>= 1;

    ctx->field_1514 += dstSeg1Size;

    if (dstSeg2Size != 0 ||
        dstObj->field_10c <= ctx->field_1514) {
        if (ctx->field_151c == 0) {
            ctx->field_150c = 0;
        } else {
            ctx->field_1514 -= dstObj->field_10c;
        }
    }
}
```