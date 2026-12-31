# Relatório de tradução — `FUN_100ba6b3`

## Nome provável (inferência)

Rotina interna de **redimensionamento horizontal por replicação de pixels** de um bitmap/imagem Blitz3D.  
Ela expande a largura da imagem por um fator inteiro obtido de uma tabela, mantendo a altura e o formato de bits por pixel.

## Parâmetros

| Parâmetro | Tipo | Papel |
|---|---|---|
| `param_1` | `int` / ponteiro para estrutura de imagem | Objeto/imagem cujos campos de largura, pitch, flags, bpp e dados são manipulados |

## Visão geral do funcionamento

1. Lê a largura atual em `*(uint *)(param_1 + 0x100)`.
2. Lê flags em `*(uint *)(param_1 + 0x70)`.
3. Lê bits por pixel (`bpp`) em `*(byte *)(param_1 + 0x10b)`.
4. Obtém um fator de escala em `DAT_10102948[*(byte *)(param_1 + 0x124)]`.
5. Calcula a nova largura: `nova_largura = largura_atual * fator`.
6. Usa `*(int *)(param_1 + 0xec) + 1` como base dos dados de pixels.
7. Processa a linha da direita para a esquerda, replicando cada pixel `fator` vezes.
8. Trata separadamente formatos empacotados em bits: `1`, `2` e `4` bpp.
9. Para `bpp >= 8`, usa cópia de blocos de bytes via `FUN_10099c40`.
10. Atualiza a largura e o pitch/bytes por linha ao final.

## Campos/estrutura inferidos (offsets)

| Offset | Tipo | Uso |
|---|---|---|
| `param_1 + 0x70` | `uint` | Flags; bit `0x10000` define ordem dos bits/pixels empacotados |
| `param_1 + 0xec` | `int` | Ponteiro base dos dados de pixels; código usa `+ 1` |
| `param_1 + 0x100` | `uint` | Largura atual em pixels; atualizada ao final |
| `param_1 + 0x104` | `uint` | Pitch/bytes por linha; atualizado ao final |
| `param_1 + 0x10b` | `byte` | Bits por pixel (`bpp`) |
| `param_1 + 0x124` | `byte` | Índice na tabela `DAT_10102948` para obter o fator de escala |

## Tabela global

| Símbolo | Uso |
|---|---|
| `DAT_10102948` | Array de `int`; fornece o fator de escala horizontal |

## Chamadas importantes

| Função | Uso |
|---|---|
| `FUN_10099c40(dest, src, tamanho)` | Cópia de bloco de bytes; usada no caso `bpp >= 8` para copiar pixel temporário e escrever no destino |

## Passo a passo detalhado

### Caso geral

- `largura_antiga = *(uint *)(param_1 + 0x100)`
- `flags = *(uint *)(param_1 + 0x70)`
- `bpp = *(byte *)(param_1 + 0x10b)`
- `fator = DAT_10102948[*(byte *)(param_1 + 0x124)]`
- `largura_nova = largura_antiga * fator`
- `base = *(int *)(param_1 + 0xec) + 1`

### `bpp == 1`

Formato de 1 bit por pixel.  
O código calcula posições de bits de origem e destino, considerando se `flags & 0x10000` está ativo.

- Origem começa no último byte da linha.
- Destino começa no último byte da nova linha.
- Cada bit de origem é replicado `fator` vezes no destino.
- Quando o índice de bit atinge o limite da direção, avança para o byte anterior.

### `bpp == 2`

Formato de 2 bits por pixel.  
Mesma lógica do caso de 1 bit, mas com máscara de 2 bits e passo de 2 posições de bit.

### `bpp == 4`

Formato de 4 bits por pixel (nibbles).  
Mesma lógica, com máscara de 4 bits e passo de 4 posições de bit.

### `bpp >= 8` (caso `else`)

Formato de bytes por pixel.

- `bytes_por_pixel = bpp >> 3`
- Ponteiro de origem começa no último pixel da linha.
- Ponteiro de destino começa no último pixel da nova linha.
- Para cada pixel de origem:
  - copia o pixel para um buffer temporário de 4 bytes (`local_2c`);
  - replica esse pixel `fator` vezes no destino, movendo o ponteiro de destino para a esquerda a cada cópia.
- Ao final, move o ponteiro de origem para o pixel anterior.

### Atualização final

- `*(uint *)(param_1 + 0x100) = largura_nova`
- `*(uint *)(param_1 + 0x104) = (bpp * largura_nova + 7) >> 3`

## Pseudocódigo limpo

```c
void redimensionar_horizontal(void *img)
{
    uint largura_antiga = *(uint *)((char *)img + 0x100);
    uint flags = *(uint *)((char *)img + 0x70);
    byte bpp = *(byte *)((char *)img + 0x10b);
    int fator = DAT_10102948[*(byte *)((char *)img + 0x124)];
    uint largura_nova = largura_antiga * fator;

    byte *base = (byte *)(*(int *)((char *)img + 0xec) + 1);

    if (largura_antiga == 0 || img == NULL)
        return;

    if (bpp == 1) {
        // replicação horizontal de bits, MSB/LSB conforme flags & 0x10000
    } else if (bpp == 2) {
        // replicação horizontal de campos de 2 bits
    } else if (bpp == 4) {
        // replicação horizontal de nibbles
    } else {
        uint bytes_por_pixel = bpp >> 3;
        byte *src = base + (largura_antiga - 1) * bytes_por_pixel;
        byte *dst = base + (largura_nova - 1) * bytes_por_pixel;

        for (uint i = 0; i < largura_antiga; i++) {
            byte temp[4];
            FUN_10099c40(temp, src, bytes_por_pixel);

            for (int k = 0; k < fator; k++) {
                FUN_10099c40(dst, temp, bytes_por_pixel);
                dst -= bytes_por_pixel;
            }

            src -= bytes_por_pixel;
        }
    }

    *(uint *)((char *)img + 0x100) = largura_nova;
    *(uint *)((char *)img + 0x104) = (bpp * largura_nova + 7) >> 3;
}
```

## Observações

- A função altera apenas a largura; não há evidência no código de alteração da altura.
- A direção de processamento é da direita para a esquerda.
- O bit `0x10000` em `param_1 + 0x70` controla a ordem de bits dentro dos bytes empacotados.
- Nomes como `redimensionar_horizontal`, `bpp`, `fator` e `pitch` são inferências; os offsets e símbolos usados são os do código decompilado.