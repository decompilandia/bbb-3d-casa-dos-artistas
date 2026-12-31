# Relatório de função decompilada

## Nome provável (inferência)
`UnpackPackedPixelsTo8Bit` — converte um buffer de pixels empacotados com profundidade menor que 8 bits para representação de 8 bits por elemento, atualizando os metadados da estrutura associada.

## Parâmetros
- `param_1`: ponteiro para estrutura de metadados do buffer/imagem (`int *`).
- `param_2`: ponteiro para o buffer de pixels empacotados; a conversão ocorre **in-place**, lendo da cauda do buffer empacotado e escrevendo a cauda do buffer desempacotado.

## Passo a passo
1. Lê o campo de profundidade em bits no offset `+9` da estrutura (`bVar2`).
2. Se a profundidade for maior ou igual a 8, não faz nada.
3. Lê a quantidade de elementos/pixels em `param_1[0]` (`iVar3`).
4. Se a profundidade for 1 bit:
   - Calcula o byte de origem correspondente ao último elemento.
   - Calcula a posição do bit dentro desse byte.
   - Percorre os elementos de trás para frente, extraindo 1 bit por elemento e gravando como byte.
   - Avança a posição do bit; ao terminar um byte de origem, move para o byte anterior.
5. Se a profundidade for 2 bits:
   - Faz o mesmo processo, extraindo 2 bits por elemento.
   - As posições de bit usadas são `6, 4, 2, 0` dentro de cada byte de origem.
6. Se a profundidade for 4 bits:
   - Faz o mesmo processo, extraindo 4 bits (nibble) por elemento.
   - As posições de bit usadas são `4` e `0` dentro de cada byte de origem.
7. Se a profundidade for outro valor menor que 8 (por exemplo 0, 3, 5, 6 ou 7), o código não executa desempacotamento específico, mas ainda atualiza os metadados como se a conversão tivesse ocorrido (inferência: casos não suportados ou não esperados).
8. Atualiza os metadados:
   - offset `+9`: profundidade em bits passa a 8.
   - offset `+11`: recebe `bytesPerPixel << 3`.
   - offset `+4`: recebe `bytesPerPixel * quantidadeDeElementos`.

## Globais / estrutura (offsets inferidos)
Estrutura apontada por `param_1`:

| Offset | Tipo | Nome provável | Observação |
|---|---:|---|---|
| `+0` | `int` | `pixelCount` / `elementCount` | Quantidade de elementos/pixels processados. |
| `+4` | `int` | `dataSize` / `bufferSize` | Atualizado para `bytesPerPixel * pixelCount`. |
| `+9` | `byte` | `bitsPerPixel` | Profundidade original; depois definida como 8. |
| `+10` | `byte` | `bytesPerPixel` | Usado no cálculo do novo tamanho e da profundidade em bits. |
| `+11` | `byte` | `bitsPerPixelAfter` / `bitDepth` | Atualizado para `bytesPerPixel << 3`. |

Buffer apontado por `param_2`:
- Buffer de bytes contendo os pixels empacotados na entrada e os pixels desempacotados na saída.

Não foram observadas variáveis globais acessadas diretamente nesta função.

## Chamadas importantes
- Nenhuma chamada de função é realizada.
- A função é uma rotina folha (leaf function), operando apenas por acesso direto à memória.

## Pseudocódigo limpo

```c
void UnpackPackedPixelsTo8Bit(PixelBufferMeta *meta, unsigned char *pixels)
{
    unsigned char bitsPerPixel = meta->bitsPerPixel; // +9

    if (bitsPerPixel >= 8)
        return;

    int count = meta->pixelCount; // +0

    if (bitsPerPixel == 1) {
        unsigned char *src = pixels + ((count - 1) >> 3);
        unsigned char *dst = pixels + (count - 1);
        int bitPos = 7 - ((count - 1) & 7);

        for (int i = count; i != 0; i--) {
            *dst = (*src >> bitPos) & 1;

            if (bitPos == 7) {
                bitPos = 0;
                src--;
            } else {
                bitPos++;
            }

            dst--;
        }
    }
    else if (bitsPerPixel == 2) {
        unsigned char *src = pixels + ((count - 1) >> 2);
        unsigned char *dst = pixels + (count - 1);
        int bitPos = ((count - 1) & 3) * -2 + 6;

        for (int i = count; i != 0; i--) {
            *dst = (*src >> bitPos) & 3;

            if (bitPos == 6) {
                bitPos = 0;
                src--;
            } else {
                bitPos += 2;
            }

            dst--;
        }
    }
    else if (bitsPerPixel == 4) {
        unsigned char *src = pixels + ((count - 1) >> 1);
        unsigned char *dst = pixels + (count - 1);
        int bitPos = ((count - 1) & 1) * -4 + 4;

        for (int i = count; i != 0; i--) {
            *dst = (*src >> bitPos) & 0x0F;

            if (bitPos == 4) {
                bitPos = 0;
                src--;
            } else {
                bitPos = 4;
            }

            dst--;
        }
    }

    meta->bitsPerPixel = 8;                 // +9
    meta->bitsPerPixelAfter = meta->bytesPerPixel << 3; // +11
    meta->dataSize = meta->bytesPerPixel * count;       // +4
}
```