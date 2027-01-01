# Relatório de Análise: `FUN_100abd56`

## 1. Informações Gerais
*   **Endereço:** `0x100abd56`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão x86 32-bit)
*   **Tipo de Retorno:** `void`

## 2. Nome Provável
**`ConvertRGB565ToRGB32`** ou **`Expand16BitTo32BitPixels`** (inferência)
*   *Justificativa:* A função lê pixels de 16 bits (formato `ushort *`) e escreve 4 bytes por pixel (`char *` avançando 4 bytes), aplicando deslocamentos de bits característicos da conversão de RGB565 (5 bits Red, 6 bits Green, 5 bits Blue) para componentes de 8 bits (0-255).

## 3. Parâmetros
| Ordem | Nome Original | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `param_1` | `char *` | `dstBuffer` | Ponteiro para buffer de destino (formato 32-bit, 4 bytes por pixel). |
| 2 | `param_2` | `ushort *` | `srcBuffer` | Ponteiro para buffer de origem (formato 16-bit RGB565, 2 bytes por pixel). |
| 3 | `param_3` | `int` | `pixelCount` | Número de pixels a converter. |

## 4. Análise Passo a Passo
1.  **Verificação de Contagem:** Testa se `pixelCount` (`param_3`) é maior que zero. Se não for, retorna imediatamente.
2.  **Loop de Conversão:** Executa um loop `do-while` enquanto `pixelCount > 0`.
3.  **Leitura do Pixel Origem:** Lê um `ushort` (16 bits) de `srcBuffer` (`param_2`).
    *   Formato assumido: **RGB565** (RRRRRGGG GGGBBBBB).
4.  **Extração e Expansão de Componentes (Bitwise):**
    *   **Azul (Blue) -> `dst[2]`:** Pega os 5 bits menos significativos (`src & 0x1F`), desloca 3 bits à esquerda (`<< 3`) para preencher 8 bits. *Código: `*(byte *)((int)param_2 + 1) & 0xf8`* (Nota: o código acessa o byte alto do `ushort` e mascara `0xF8`, o que corresponde aos 5 bits de Blue no byte alto em little-endian).
    *   **Verde (Green) -> `dst[1]`:** Pega os 6 bits do meio. O código combina bits do byte baixo e alto: `(*param_2 >> 3) & 0xFC`. Expande 6 bits para 8 bits (multiplica por 4).
    *   **Vermelho (Red) -> `dst[0]`:** Pega os 5 bits mais significativos (`src >> 11`), desloca 3 bits à esquerda (`<< 3`). *Código: `(char)*param_2 << 3`* (Pega o byte baixo, que contém os 3 bits altos do Green e 5 bits do Red, e desloca, isolando o Red expandido via truncamento de `char`).
5.  **Alpha/Preenchimento -> `dst[3]`:** **Não escrito explicitamente.** O quarto byte (`param_1[3]`) mantém o valor que já estava na memória (lixo ou valor anterior). (inferência: buffer de destino provavelmente pré-inicializado com 0xFF ou 0x00).
6.  **Avanço de Ponteiros:**
    *   `dstBuffer` avança 4 bytes (`param_1 + 4`).
    *   `srcBuffer` avança 2 bytes (`param_2 + 1` / `ushort` increment).
    *   `pixelCount` decrementa.
7.  **Fim:** Retorna quando `pixelCount` atinge zero.

## 5. Globais e Estruturas (Offsets)
*   **Nenhuma variável global acessada diretamente.**
*   **Estrutura de Dados Implícita (Destino):** `struct Pixel32 { uint8_t r, g, b, a; };` (Offsets 0, 1, 2, 3). O offset 3 (Alpha) não é modificado.
*   **Estrutura de Dados Implícita (Origem):** `uint16_t` empacotado como RGB565.

## 6. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`) identificada.** Função puramente aritmética/bitwise inline.

## 7. Pseudocódigo Limpo

```c
/**
 * Converte um array de pixels RGB565 (16-bit) para RGBX32 (32-bit, 4 bytes/pixel).
 * Nota: O canal Alpha (byte 3 do destino) NÃO é escrito; preserva conteúdo pré-existente.
 * 
 * @param dstBuffer   Ponteiro para buffer de destino (uint8_t*, tamanho >= pixelCount * 4).
 * @param srcBuffer   Ponteiro para buffer de origem (uint16_t*, tamanho >= pixelCount * 2).
 * @param pixelCount  Número de pixels a processar.
 */
void ConvertRGB565ToRGB32(uint8_t *dstBuffer, const uint16_t *srcBuffer, int pixelCount)
{
    if (pixelCount <= 0) return;

    do {
        uint16_t pixel16 = *srcBuffer;

        // Extração RGB565 (Little Endian):
        // Byte 0 (Low):  GGG BBBB (bits 2-7 Green, bits 0-4 Blue? Não, padrão RGB565 LE:
        // Byte 0: RRRRRGGG (Red 5 bits | Green high 3 bits)
        // Byte 1: GGGBBBBB (Green low 3 bits | Blue 5 bits)
        // O código trata como:
        // Red   = (Byte 0 >> 3) & 0x1F -> Expandido para 8 bits: (Byte 0 << 3) & 0xF8 (via cast char)
        // Green = ((Byte 0 & 0x07) << 3) | (Byte 1 >> 5) -> Expandido: ((pixel16 >> 3) & 0xFC)
        // Blue  = Byte 1 & 0x1F -> Expandido: (Byte 1 & 0xF8)

        // Componente Vermelho (5 bits -> 8 bits MSB)
        // *param_1 = (char)*param_2 << 3;
        // Pega byte baixo (Red[4:0] | Green[5:3]), desloca 3. Red vai para bits 7:3. Green bits vão para carry/baixo mas truncado por char signed/unsigned? 
        // Em C, (char)0xE0 << 3 = 0x00 (overflow UB), mas em asm x86: MOV AL, [ESI]; SHL AL, 3; MOV [EDI], AL.
        // Isso pega os 5 bits do Red (bits 3-7 do byte baixo) e coloca nos bits 6-2 do resultado? Não.
        // RGB565 LE: Byte0 = R4 R3 R2 R1 R0 G5 G4 G3. Byte1 = G2 G1 G0 B4 B3 B2 B1 B0.
        // Red  = Byte0 >> 3. Expandido (<< 3) = Byte0 & 0xF8.  -> CORRETO.
        dstBuffer[0] = (uint8_t)(pixel16 << 3);        // R: (src & 0xF800) >> 8 -> expandido. Equivale a (Byte0 & 0xF8).

        // Componente Verde (6 bits -> 8 bits MSB)
        // param_1[1] = (byte)(*param_2 >> 3) & 0xfc;
        // pixel16 >> 3 = 000 R4..R0 G5 G4 G3 G2 G1 G0 B4 B3 (16 bits)
        // & 0xFC (11111100) pega bits 2-7 desse resultado -> G5..G0 expandidos (multiplicado por 4).
        dstBuffer[1] = (uint8_t)((pixel16 >> 3) & 0xFC); // G: Expandido corretamente.

        // Componente Azul (5 bits -> 8 bits MSB)
        // param_1[2] = *(byte *)((int)param_2 + 1) & 0xf8;
        // Acessa Byte1 (endereço + 1). Byte1 = G2 G1 G0 B4 B3 B2 B1 B0.
        // & 0xF8 (11111000) pega B4..B0 nos bits 7..3. -> Expandido corretamente.
        dstBuffer[2] = (uint8_t)((pixel16 >> 8) & 0xF8); // B: Byte1 & 0xF8.

        // Componente Alpha (Offset 3) NÃO ESCRITO.

        dstBuffer += 4;
        srcBuffer += 1;
        pixelCount--;
    } while (pixelCount != 0);
}
```

## 8. Observações Finais
*   **Endianness:** O código assume arquitetura **Little Endian** (acesso `*(byte *)((int)param_2 + 1)` pega o byte alto do `ushort`).
*   **Formato Saída:** A ordem de escrita `dst[0]=R, dst[1]=G, dst[2]=B` sugere formato **RGB** (ou BGR dependendo de como a API gráfica consome, mas a lógica interna nomeia R, G, B nessa ordem). Como o Alpha não é setado, o formato efetivo é **RGBX**.
*   **Otimização:** Em assembly original, provavelmente usa instruções `MOVZX`, `SHL`, `SHR`, `AND` ou `PUNPCKLBW`/`PSHUFB` (SSE2) se otimizado, mas o C descompilado mostra lógica escalar.