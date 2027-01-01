# Relatório de decompilação — `FUN_100c7ef1`

## Nome provável
**Duplicação/escala de imagem por fator 2 (horizontal e vertical)** — inferência.  
A função preenche linhas pares de destino duplicando cada byte de origem e depois copia cada linha par para a linha ímpar seguinte.

## Assinatura observada
```c
void FUN_100c7ef1(undefined4 *param_1,
                   undefined4 param_2,
                   undefined4 *param_3,
                   undefined4 *param_4)
```

## Parâmetros
| Parâmetro | Tipo observado | Papel inferido |
|---|---|---|
| `param_1` | `undefined4 *` / ponteiro para estrutura | Objeto/imagem de destino; contém largura em `+0x5c` e altura em `+0x114`. |
| `param_2` | `undefined4` | Não é usado no corpo da função; pode ser reservado/legado — inferência. |
| `param_3` | `undefined4 *` | Ponteiro para array de ponteiros de linhas de origem (`uint8_t **`). |
| `param_4` | `undefined4 *` | Ponteiro para variável que contém o ponteiro para array de linhas de destino (`uint8_t ***`); `puVar2 = *param_4`. |

## Estrutura/objeto em `param_1`
| Offset | Tipo | Campo inferido |
|---|---|---|
| `+0x5c` (`92`) | `int` | Largura da imagem de destino em bytes/pixels por linha. |
| `+0x114` (`276`) | `int` | Altura da imagem de destino em linhas. |

## Passo a passo
1. Guarda `iVar3 = (int)param_1`, ou seja, o ponteiro para a estrutura de imagem.
2. Obtém `puVar2 = *param_4`, interpretado como array de ponteiros de linhas de destino.
3. Inicializa `iVar6 = 0`, índice da linha de destino atual.
4. Se `*(int *)(param_1 + 0x114) > 0`, entra no laço principal.
5. Reatribui:
   - `param_4 = param_3`, passando a apontar para o array de linhas de origem;
   - `param_1 = puVar2`, passando a apontar para o array de linhas de destino.
6. Para cada iteração:
   - `puVar7 = *param_4`: ponteiro da linha de origem atual.
   - `puVar4 = *param_1`: ponteiro da linha de destino atual.
   - `puVar5 = puVar4 + *(int *)(iVar3 + 0x5c)`: fim da linha de destino.
   - Percorre a linha de destino de 2 em 2 bytes:
     - lê um byte da origem;
     - escreve esse byte duas vezes consecutivas no destino, duplicando horizontalmente.
   - Chama `FUN_100c23a9(puVar2, iVar6, puVar2, iVar6 + 1, 1, largura)`, inferida como cópia da linha `iVar6` para a linha `iVar6 + 1`, duplicando verticalmente.
   - Avança para a próxima linha de origem: `param_4++`.
   - Avança duas posições no array de linhas de destino: `param_1 += 2`.
   - Incrementa o índice de destino em 2: `iVar6 += 2`.
7. Repete enquanto `iVar6 < altura`.
8. Retorna.

## Chamadas importantes
| Chamada | Argumentos observados | Papel inferido |
|---|---|---|
| `FUN_100c23a9` | `(puVar2, iVar6, puVar2, iVar6 + 1, 1, *(iVar3 + 0x5c))` | Rotina auxiliar de cópia de scanline/linha; aqui usada para copiar a linha recém-preenchida para a linha seguinte, efetuando duplicação vertical. |

## Observações
- A função assume que a altura de destino é par, pois processa linhas em pares.
- A origem tem metade da largura e metade da altura do destino, inferência a partir do padrão de duplicação.
- `param_2` não participa da lógica visível.

## Pseudocódigo limpo
```c
typedef struct {
    /* ... */
    int width;   /* +0x5c */
    /* ... */
    int height;  /* +0x114 */
} ImageLike;

void FUN_100c7ef1(ImageLike *img,
                   unused_param,
                   uint8_t **srcRows,
                   uint8_t ***dstRowsHandle)
{
    uint8_t **dstRows = *dstRowsHandle;
    int height = img->height;   /* +0x114 */
    int width  = img->width;    /* +0x5c */

    for (int y = 0; y < height; y += 2) {
        uint8_t *src = srcRows[y / 2];   /* inferência de índice */
        uint8_t *dst = dstRows[y];
        uint8_t *end = dst + width;

        for (; dst < end; dst += 2) {
            uint8_t v = *src++;
            dst[0] = v;
            dst[1] = v;
        }

        /* copia linha y para linha y+1 */
        copy_scanline(dstRows, y, dstRows, y + 1, 1, width);
    }
}
```