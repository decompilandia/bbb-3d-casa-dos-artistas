# Relatório de função decompilada

## Nome provável
`DesempacotarPixels4BitsParaRGB` (inferência), localizada em `FUN_100abc34` (`0x100abc34`).

## Assinatura inferida
```c
void FUN_100abc34(uint8_t *dst, const uint8_t *src, int pixelCount, const uint8_t *palette4);
```

## Parâmetros
- `param_1` (`undefined1 *`): ponteiro de destino para pixels de saída, com stride de 4 bytes.
- `param_2` (`byte *`): ponteiro de origem com pixels empacotados em 4 bits, dois pixels por byte.
- `param_3` (`int`): quantidade de pixels de saída a processar (inferência).
- `param_4` (`int`): ponteiro para tabela/paleta de 16 entradas, cada entrada com 4 bytes; apenas os 3 primeiros bytes de cada entrada são usados.

## Passo a passo
1. Inicializa `bVar1 = false`.
2. Enquanto `param_3 > 0`:
   - Se `bVar1 == false`, usa o nibble alto do byte atual de `param_2` (`*param_2 >> 4`).
   - Se `bVar1 == true`, usa o nibble baixo do byte atual de `param_2` (`*param_2 & 0x0F`) e avança `param_2` em 1 byte.
   - Calcula o índice da paleta multiplicado por 4: `indice * 4`.
   - Copia 3 bytes da paleta para o destino:
     - `dst[0] = palette[indice*4 + 0]`
     - `dst[1] = palette[indice*4 + 1]`
     - `dst[2] = palette[indice*4 + 2]`
   - O byte em `dst[3]` não é alterado.
   - Inverte `bVar1`.
   - Avança `dst` em 4 bytes.
   - Decrementa `param_3`.
3. Retorna.

## Globais / estruturas e offsets
- Nenhuma variável global identificada no trecho.
- Estrutura acessada indiretamente via `param_4`:
  - Offset `+0`: primeiro componente de cor da entrada da paleta.
  - Offset `+1`: segundo componente de cor.
  - Offset `+2`: terceiro componente de cor.
  - Offset `+3`: não utilizado por esta função.
  - Stride entre entradas da paleta: `4` bytes.
- Índice da paleta: `0..15`, derivado de nibble alto ou baixo.

## Chamadas importantes
- Nenhuma chamada de função identificada no trecho.

## Pseudocódigo limpo
```c
void DesempacotarPixels4BitsParaRGB(uint8_t *dst,
                                    const uint8_t *src,
                                    int pixelCount,
                                    const uint8_t *palette4)
{
    bool usarNibbleBaixo = false;

    while (pixelCount > 0) {
        uint8_t indice;

        if (usarNibbleBaixo) {
            indice = *src & 0x0F;
            src++;
        } else {
            indice = *src >> 4;
        }

        dst[0] = palette4[indice * 4 + 0];
        dst[1] = palette4[indice * 4 + 1];
        dst[2] = palette4[indice * 4 + 2];
        /* dst[3] permanece inalterado */

        usarNibbleBaixo = !usarNibbleBaixo;
        dst += 4;
        pixelCount--;
    }
}
```

## Observações
- A função expande pixels empacotados em 4 bits para pixels de 4 bytes, copiando apenas 3 bytes de cor por pixel (inferência).
- Se `pixelCount` for ímpar, o último byte de origem pode ser consumido apenas parcialmente, sem avanço de `src` (inferência).