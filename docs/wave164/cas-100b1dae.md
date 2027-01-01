# Relatório de Análise: `FUN_100b1dae`

## 1. Nome Provável
**`SwapBufferComponents16`** ou **`SwapBytePairsIfFormat16`** (inferência)

## 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `pTextureHeader` / `pSurfaceDesc` | Ponteiro para estrutura de descrição da textura/superfície (contém formato, stride, contagem). |
| `param_2` | `undefined1 *` | `pPixelData` | Ponteiro para o buffer de dados de pixels (bytes) a ser processado. |

## 3. Globais / Estruturas (Offsets)
Acesso via `param_1` (base do ponteiro):

| Offset | Tipo | Tamanho | Nome Sugerido | Valor Observado / Uso |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | `int` | 4 bytes | `width` / `pixelCount` / `stride` | Usado como multiplicador no loop (`*param_1`). |
| `+0x09` | `char` / `byte` | 1 byte | `format` / `bppCode` | Comparado com `0x10` (16 decimal). Indica formato de 16 bits / 2 bytes por pixel (inferência). |
| `+0x0A` | `byte` | 1 byte | `height` / `rowCount` / `channelCount` | Usado como multiplicador (`*(byte *)(param_1 + 0xA)`). |

**Estrutura Inferida (Tamanho mínimo: 0xB bytes):**
```c
struct TextureDesc { // (inferência)
    int   width_or_count;   // +0x00
    // ... possíveis campos em +0x04 a +0x08 ...
    char  format_code;      // +0x09  (0x10 = 16 bits / 2 bytes)
    byte  height_or_rows;   // +0x0A
};
```

## 4. Passo a Passo (Lógica)
1.  **Verificação de Formato**: Lê o byte no offset `+0x09` da estrutura `param_1`.
2.  **Guarda Condicional**: Se o formato **não for `0x10` (16 decimal)**, a função retorna imediatamente sem modificar o buffer.
3.  **Cálculo de Iterações**: Se o formato for `0x10`, calcula o total de iterações: `total_pairs = height_or_rows * width_or_count`.
    *   *Nota*: `width_or_count` vem do `int` em `+0x00`; `height_or_rows` vem do `byte` em `+0x0A`.
4.  **Loop de Troca (Byte Swap)**: Para cada iteração (`total_pairs` vezes):
    *   Troca o byte 0 com o byte 1 do ponteiro atual `param_2` (troca *endianness* de 16 bits).
    *   Avança o ponteiro `param_2` em 2 bytes (`param_2 += 2`).
5.  **Retorno**: Fim da função.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** Lógica puramente aritmética e de memória (inline).

## 6. Pseudocódigo Limpo

```c
void SwapBufferComponents16(TextureDesc *pDesc, byte *pPixelData)
{
    // Verifica se o formato da textura é 0x10 (ex: 16 bits / RGB565 / ARGB1555 / LUMINANCE_ALPHA)
    if (pDesc->format_code != 0x10) 
    {
        return; // Não processa outros formatos
    }

    // Calcula quantos pares de bytes (words de 16 bits) devem ser trocados
    // Inferência: pDesc->width_or_count * pDesc->height_or_rows
    int totalWords = pDesc->height_or_rows * pDesc->width_or_count;

    // Loop de troca de endianness (Byte Swap) para cada word de 16 bits
    for (int i = 0; i < totalWords; i++)
    {
        byte lowByte  = pPixelData[0];
        byte highByte = pPixelData[1];

        pPixelData[0] = highByte;
        pPixelData[1] = lowByte;

        pPixelData += 2; // Avança para o próximo word (16 bits)
    }
}
```

## 7. Observações Finais
*   **Propósito**: Converter endianness de dados de textura de 16 bits (ex: Little-Endian para Big-Endian ou vice-versa) antes de upload para GPU ou após leitura de arquivo, condicional ao formato `0x10`.
*   **Segurança**: Não há verificação de limites de buffer (`pPixelData`); assume-se que o chamador garante tamanho suficiente (`totalWords * 2` bytes).
*   **Contexto Blitz3D**: Comum em loaders de textura (`.tex`, `.dds`, `.bmp`) onde a ordem dos bytes precisa ser ajustada para a API gráfica (Direct3D/OpenGL) ou formato de arquivo específico. O código `0x10` mapeia tipicamente para formatos de 16 bits (ex: `D3DFMT_R5G6B5`, `D3DFMT_A1R5G5B5`, `D3DFMT_A4R4G4B4`).