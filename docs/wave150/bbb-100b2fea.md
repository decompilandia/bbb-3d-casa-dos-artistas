# Relatório de Análise: `FUN_100b2fea`

## 1. Nome Provável
**`ConvertRGB565ToRGBA32`** (inferência)  
*Alternativas:* `Unpack16BitTo32Bit`, `ExpandColorBuffer`

## 2. Assinatura da Função
```c
void ConvertRGB565ToRGBA32(unsigned char *dstBuffer, const unsigned short *srcBuffer, int pixelCount);
```

| Parâmetro | Tipo Original | Tipo Interpretado | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined1 *` | `unsigned char *` | Ponteiro para buffer de destino (formato 32-bit: R, G, B, X). |
| `param_2` | `ushort *` | `const unsigned short *` | Ponteiro para buffer de origem (formato 16-bit RGB 5:6:5). |
| `param_3` | `int` | `int` | Número de pixels a converter (contador de loop). |

## 3. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Entrada**: Testa se `pixelCount` (`param_3`) é maior que zero. Se não for, a função retorna imediatamente.
2.  **Loop de Conversão** (`do-while`): Executa uma iteração por pixel enquanto `pixelCount > 0`.
3.  **Extração de Componentes (Origem 16-bit RGB 5:6:5)**:
    *   **Vermelho (5 bits)**: Máscara `0x7C00` (bits 15-11), shift right 10.
    *   **Verde (6 bits)**: Máscara `0x03E0` (bits 10-5), shift right 5.
    *   **Azul (5 bits)**: Máscara `0x001F` (bits 4-0), sem shift.
4.  **Expansão para 8 bits (0-255)**:
    *   Fórmula: `(valor_componente * 0xFF) / 0x1F`.
    *   *Nota:* O divisor é `0x1F` (31) para os 3 canais. Para o canal Verde (6 bits, max 63), isso resulta em um leve *stretch* não linear (inferência: otimização para usar divisores constantes iguais ou bug de precisão).
5.  **Escrita no Destino (32-bit)**:
    *   `dst[0]` = Azul (Blue)
    *   `dst[1]` = Verde (Green)
    *   `dst[2]` = Vermelho (Red)
    *   `dst[3]` = **Não modificado** (provavelmente Alpha/Preenchimento, mantém valor anterior da memória).
6.  **Avanço de Ponteiros**:
    *   `dst` avança 4 bytes (`param_1 + 4`).
    *   `src` avança 2 bytes (`param_2 + 1`).
    *   Decrementa contador `param_3`.

## 4. Globais, Estruturas e Offsets
*Nenhuma variável global ou estrutura complexa acessada diretamente.*  
A função opera puramente sobre ponteiros de buffer passados por parâmetro.

**Layout de Memória Inferido (inferência):**

| Buffer | Offset | Tamanho | Componente | Formato Origem | Formato Destino |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Origem (`src`)** | `+0` | 2 bytes | **Pixel RGB 5:6:5** | `RRRRRGGG GGGBBBBB` | N/A |
| **Destino (`dst`)** | `+0` | 1 byte | **Blue** | 5 bits | 8 bits (0-255) |
| | `+1` | 1 byte | **Green** | 6 bits | 8 bits (0-255) |
| | `+2` | 1 byte | **Red** | 5 bits | 8 bits (0-255) |
| | `+3` | 1 byte | **Alpha/Pad** | N/A | **Inalterado** |

## 5. Chamadas Importantes
*Nenhuma chamada de função externa (CALL) identificada no corpo da função.*  
Operações aritméticas/lógicas são inline (máscaras, shifts, multiplicação, divisão inteira).

## 6. Pseudocódigo Limpo (C Anotado)

```c
/**
 * Converte um array de pixels RGB 16-bit (formato 5:6:5) para buffer 32-bit (BGRX 8:8:8:8).
 * 
 * @param dstBuffer   Ponteiro para buffer de destino (uint8_t[4 * count]). 
 *                    Ordem de escrita: Blue, Green, Red, [Preserva byte 3].
 * @param srcBuffer   Ponteiro para buffer de origem (uint16_t[count]). 
 *                    Formato esperado: RGB 5:6:5 (Bit 15-11: R, 10-5: G, 4-0: B).
 * @param pixelCount  Número de pixels a processar.
 */
void ConvertRGB565ToRGBA32(uint8_t *dstBuffer, const uint16_t *srcBuffer, int pixelCount)
{
    // Guarda de entrada
    if (pixelCount <= 0) return;

    do {
        uint16_t packedPixel = *srcBuffer;

        // --- Extração Componentes 5:6:5 ---
        // Red:   bits 15-11 (Mask 0x7C00) -> Shift 10 -> Range 0-31
        // Green: bits 10-5  (Mask 0x03E0) -> Shift 5  -> Range 0-63
        // Blue:  bits 4-0   (Mask 0x001F) -> Shift 0  -> Range 0-31
        
        uint32_t r5 = (packedPixel & 0x7C00) >> 10;
        uint32_t g6 = (packedPixel & 0x03E0) >> 5;
        uint32_t b5 =  packedPixel & 0x001F;

        // --- Expansão para 8-bit (0-255) ---
        // Fórmula: (valor * 255) / 31
        // AVISO: Canal Green usa divisor 31 (max 63), não 63. Resulta em valores > 255 truncados para 255 (saturação) 
        // ou mapeamento não linear nos bits altos. Comportamento idêntico ao assembly original.
        dstBuffer[0] = (uint8_t)((b5 * 0xFF) / 0x1F); // Blue  -> Offset 0
        dstBuffer[1] = (uint8_t)((g6 * 0xFF) / 0x1F); // Green -> Offset 1 (inferência: divisor incorreto para 6 bits)
        dstBuffer[2] = (uint8_t)((r5 * 0xFF) / 0x1F); // Red   -> Offset 2
        
        // dstBuffer[3] (Alpha/Padding) NÃO É ESCRITO. Mantém lixo/valor anterior. (inferência)

        // --- Avanço Ponteiros ---
        dstBuffer += 4;      // Próximo pixel destino (4 bytes)
        srcBuffer += 1;      // Próximo pixel origem (2 bytes)
        pixelCount--;

    } while (pixelCount != 0);
}
```

## 7. Observações Técnicas Críticas (Inferências)

1.  **Ordem de Canais (BGR vs RGB)**: A escrita ocorre na ordem `Blue`, `Green`, `Red` (offsets 0, 1, 2). Isso sugere formato de destino **BGRX** (comum em little-endian DirectX/D3D textures) e não RGBA padrão.
2.  **Canal Alpha Ignorado**: O 4º byte (`dst[3]`) nunca é escrito. O chamador **deve** pré-inicializar o buffer de destino (ex: `memset(dst, 0xFF, size)` para Alpha=255) se alpha opaco for necessário.
3.  **Bug/Precisão no Canal Verde**: A origem tem 6 bits (0-63), mas a divisão é por 31 (`0x1F`), igual aos canais de 5 bits.
    *   Valores 0-31: Mapeiam corretamente para 0-255.
    *   Valores 32-63: Resultam em `(val * 255) / 31` > 255. Em C `uint8_t` isso trunca (mod 256), gerando cores erradas (wrap-around). Em assembly `div` + `mov [mem], al` também trunca o registrador baixo.
    *   *Correção ideal:* Divisor `0x3F` (63) para o verde.
4.  **Performance**: Uso de divisão inteira (`/ 0x1F`) dentro do loop é lento. Otimização comum: multiplicar por inverso mágico (`(x * 0x8081) >> 23`) ou tabela de lookup (LUT) de 256/64 entradas.