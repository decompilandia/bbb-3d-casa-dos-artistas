# Relatório de Análise: `FUN_100abcf5`

## 1. Nome Provável
**`Convert16BitTo32BitBuffer`** ou **`ExpandRGB555ToRGBA`** (inferência)

## 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined1 *` (byte*) | `dstBuffer` | Ponteiro para buffer de destino (formato 32-bit, 4 bytes por pixel). |
| `param_2` | `ushort *` | `srcBuffer` | Ponteiro para buffer de origem (formato 16-bit, 2 bytes por pixel). |
| `param_3` | `int` | `pixelCount` | Número de pixels a converter. |

## 3. Passo a Passo (Lógica da Função)
1.  **Verificação de Contagem**: Verifica se `pixelCount` (`param_3`) é maior que zero. Se não, retorna imediatamente.
2.  **Loop de Conversão**: Executa um loop `do-while` enquanto `pixelCount > 0`:
    *   **Extração Componente Vermelho (R)**:
        *   Máscara `0x7C00` (bits 10-15) aplicada ao `ushort` de origem.
        *   Shift right 10 bits para normalizar para 0-31 (5 bits).
        *   Escala para 0-255 (8 bits): `valor * 255 / 31`.
        *   Armazena em `dstBuffer[2]` (terceiro byte do pixel destino).
    *   **Extração Componente Verde (G)**:
        *   Máscara `0x03E0` (bits 5-9) aplicada.
        *   Shift right 5 bits para normalizar para 0-31.
        *   Escala para 0-255: `valor * 255 / 31`.
        *   Armazena em `dstBuffer[1]` (segundo byte do pixel destino).
    *   **Extração Componente Azul (B)**:
        *   Máscara `0x001F` (bits 0-4) aplicada (cast para `byte` antes da máscara no código original, mas efetivamente pega os 5 bits menos significativos).
        *   Normalizado para 0-31.
        *   Escala para 0-255: `valor * 255 / 31`.
        *   Armazena em `dstBuffer[0]` (primeiro byte do pixel destino).
    *   **Avanço Ponteiros**:
        *   `dstBuffer` avança 4 bytes (1 pixel de 32 bits).
        *   `srcBuffer` avança 2 bytes (1 `ushort` / 1 pixel de 16 bits).
        *   Decrementa `pixelCount`.
3.  **Retorno**: Fim da função.

## 4. Globais / Estruturas (Offsets)
*Nenhuma variável global ou estrutura complexa acessada diretamente. A função opera puramente sobre ponteiros de buffer passados por parâmetro.*

**Layout de Dados Inferido (inferência):**
*   **Origem (16-bit/px)**: Formato **RGB555** (ou XRGB1555 ignorando bit 15).
    *   Bits 10-14: Vermelho (5 bits)
    *   Bits 5-9: Verde (5 bits)
    *   Bits 0-4: Azul (5 bits)
    *   Bit 15: Não utilizado (provavelmente 0 ou Alpha 1-bit ignorado).
*   **Destino (32-bit/px)**: Formato **BGRX8888** ou **BGRA8888** (Little Endian).
    *   Offset `+0`: Blue (8 bits)
    *   Offset `+1`: Green (8 bits)
    *   Offset `+2`: Red (8 bits)
    *   Offset `+3`: **Não escrito** (mantém valor anterior/lixo/Alpha=0). *Observação: O código escreve apenas 3 bytes (R, G, B nos offsets 2, 1, 0), pulando o 4º byte.*

## 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo da função. Operação puramente aritmética e de memória (intrínseca).*

## 6. Pseudocódigo Limpo

```c
/**
 * Converte um array de pixels RGB555 (16-bit) para buffer BGR (24-bit empacotado em 32-bit).
 * 
 * @param dstBuffer Ponteiro para buffer de destino (bytes). Espera-se stride de 4 bytes/pixel.
 * @param srcBuffer Ponteiro para buffer de origem (uint16_t). Formato RGB555.
 * @param pixelCount Número de pixels a processar.
 */
void ConvertRGB555_to_BGR8888(byte* dstBuffer, const ushort* srcBuffer, int pixelCount)
{
    if (pixelCount <= 0) return;

    do {
        ushort pixel16 = *srcBuffer;

        // Extrai componentes 5-bit (0-31)
        // Formato Fonte: RRRRR GGGGG BBBBB (bits 10-14, 5-9, 0-4)
        int r5 = (pixel16 & 0x7C00) >> 10; // Máscara 0b111110000000000
        int g5 = (pixel16 & 0x03E0) >> 5;  // Máscara 0b000001111100000
        int b5 = (pixel16 & 0x001F);       // Máscara 0b000000000011111

        // Escala para 8-bit (0-255) usando multiplicação inteira: (val * 255) / 31
        // Nota: 0xFF = 255, 0x1F = 31
        dstBuffer[2] = (byte)((r5 * 0xFF) / 0x1F); // Red   -> Offset +2
        dstBuffer[1] = (byte)((g5 * 0xFF) / 0x1F); // Green -> Offset +1
        dstBuffer[0] = (byte)((b5 * 0xFF) / 0x1F); // Blue  -> Offset +0

        // dstBuffer[3] não é modificado (Alpha/Reservado)

        // Avança para próximo pixel
        dstBuffer += 4;      // 4 bytes por pixel destino (32bpp)
        srcBuffer += 1;      // 2 bytes por pixel origem (16bpp)
        pixelCount--;
    } while (pixelCount != 0);
}
```

---
**Observações Finais:**
*   A ordem de escrita no destino (`[2]=R, [1]=G, [0]=B`) indica formato **Little Endian BGR** (comum em texturas D3D/OpenGL como `D3DFMT_X8R8G8B8` ou similar, onde o byte menos significativo é Blue).
*   A fórmula `(val * 255) / 31` é a expansão padrão de 5 para 8 bits preservando branco puro (31 -> 255).
*   O canal Alpha do destino (offset 3) **não é inicializado** por esta função (inferência baseada no `param_1 + 4` e escritas apenas nos índices 0, 1, 2).