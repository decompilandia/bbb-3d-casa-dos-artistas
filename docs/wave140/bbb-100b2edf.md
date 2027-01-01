# Relatório de Análise: `FUN_100b2edf`

## 1. Nome Provável
**`ExpandBitmaskToColorArray`** ou **`Decode1bppToRgba`** (inferência)
*   Função que expande um bitmap de 1 bit por pixel (bitmask) em um array de cores de 4 bytes (provavelmente RGBA/BGRA), selecionando entre duas cores de uma paleta de 2 entradas baseada no estado de cada bit.

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined1 *` ( `byte*` / `uint32_t*` ) | `pDestBuffer` | Ponteiro para buffer de destino. Escrito em blocos de 4 bytes por iteração. |
| `param_2` | `int` | `pSrcBitmask` | Ponteiro para o buffer de origem contendo a máscara de bits (1bpp). |
| `param_3` | `int` | `pixelCount` | Número de pixels/bits a processar (contador de loop). |
| `param_4` | `int` | `pPalette` | Ponteiro para uma paleta de **2 cores** (cada cor com 4 bytes = 8 bytes total). |

## 3. Passo a Passo (Lógica Geral)
1.  Inicializa contador `i = 0`.
2.  Verifica se `pixelCount > 0`; se não, retorna imediatamente.
3.  **Loop Principal** (`i` de 0 até `pixelCount - 1`):
    a.  **Calcula índice do byte:** `byteIndex = i >> 3` (divide por 8).
    b.  **Calcula máscara do bit:** `bitMask = 0x80 >> (i & 7)` (bit mais significativo primeiro / Big-Endian bit order).
    c.  **Testa bit:** Lê `srcByte = pSrcBitmask[byteIndex]`. Verifica `(srcByte & bitMask) != 0`. Resultado é 0 ou 1.
    d.  **Seleciona cor:** `pColorEntry = pPalette + (bitResult * 4)`. Se bit=0, pega primeira cor (offset 0); se bit=1, pega segunda cor (offset 4).
    e.  **Copia cor:** Copia 4 bytes de `pColorEntry` para `pDestBuffer`.
    f.  **Avança:** Incrementa `pDestBuffer` em 4 bytes. Incrementa `i`.
4.  Retorna.

## 4. Globais / Estruturas (Offsets)
*Nenhuma variável global acessada diretamente.*
**Estrutura da Paleta (inferência baseada em `param_4`):**
```c
// Tamanho total: 8 bytes
struct Palette2Colors {
    uint8_t color0[4]; // Offset 0: Cor para bit = 0 (ex: Transparente / Background)
    uint8_t color1[4]; // Offset 4: Cor para bit = 1 (ex: Opaco / Foreground)
};
```
**Acesso à Memória:**
*   Leitura: `pSrcBitmask[i/8]` (1 byte por 8 pixels).
*   Leitura: `pPalette[bit * 4]` (4 bytes por pixel).
*   Escrita: `pDestBuffer[i * 4]` (4 bytes por pixel).

## 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo da função.* É uma rotina de manipulação de memória "leaf" (folha).

## 6. Pseudocódigo Limpo (C)

```c
#include <stdint.h>
#include <stddef.h>

/**
 * Expande uma máscara de bits (1bpp) em um buffer de cores de 32 bits (4 bytes/pixel).
 * 
 * @param pDestBuffer   Ponteiro para buffer de destino (deve ter espaço para pixelCount * 4 bytes).
 * @param pSrcBitmask   Ponteiro para dados da máscara de bits (1 bit por pixel, MSB first).
 * @param pixelCount    Número de pixels a decodificar.
 * @param pPalette      Ponteiro para paleta de 2 cores (8 bytes: cor0[4], cor1[4]).
 */
void ExpandBitmaskToColorArray(uint8_t *pDestBuffer, const uint8_t *pSrcBitmask, int pixelCount, const uint8_t *pPalette)
{
    // Retorno antecipado se contagem inválida
    if (pixelCount <= 0) return;

    for (int i = 0; i < pixelCount; i++)
    {
        // 1. Localiza o byte e o bit correspondente no bitmask (ordem MSB -> LSB)
        int byteIndex = i >> 3;             // i / 8
        int bitOffset = i & 7;              // i % 8
        uint8_t bitMask = 0x80 >> bitOffset; // 0x80, 0x40, 0x20... 0x01

        // 2. Testa o bit (resultado 0 ou 1)
        uint8_t srcByte = pSrcBitmask[byteIndex];
        int paletteIndex = (srcByte & bitMask) != 0; // 0 ou 1

        // 3. Seleciona a cor na paleta (cada entrada tem 4 bytes)
        const uint8_t *pColor = pPalette + (paletteIndex * 4);

        // 4. Copia 4 bytes (RGBA/BGRA) para o destino
        // Equivalente a: *(uint32_t*)pDestBuffer = *(uint32_t*)pColor;
        pDestBuffer[0] = pColor[0];
        pDestBuffer[1] = pColor[1];
        pDestBuffer[2] = pColor[2];
        pDestBuffer[3] = pColor[3];

        // 5. Avança ponteiro de destino (4 bytes por pixel)
        pDestBuffer += 4;
    }
}
```

## 7. Observações Adicionais (Inferências)
*   **Ordem dos Bits:** O uso de `0x80 >> (i & 7)` indica que o bit mais significativo (MSB, bit 7) do primeiro byte da máscara corresponde ao pixel 0. Isso é padrão em formatos de bitmap como **BMP (Windows)** ou texturas de fonte.
*   **Formato da Cor:** A cópia de 4 bytes sugere formato **RGBA8888**, **BGRA8888**, **ARGB8888** ou **ABGR8888**. A ordem exata dos canais depende do uso posterior no motor (Blitz3D costuma usar BGRA ou RGBA dependendo da versão/backend).
*   **Uso Típico (Inferência):** Renderização de **fontes (glyphs)**, **máscaras de colisão**, **sprites 1-bit** ou **decals** onde apenas duas cores (ex: cor sólida + transparência) são necessárias.
*   **Otimização:** A versão original faz acesso byte-a-byte no destino. Versões otimizadas modernas fariam carga/armazenamento de 32 bits (`uint32_t`) ou processariam 8 pixels por iteração (usando tabelas de expansão ou instruções SIMD).