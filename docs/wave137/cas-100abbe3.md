# Relatório de Análise: `FUN_100abbe3`

## 1. Nome Provável
**`ExpandBitmaskToColorArray`** / **`Decode1bppToRgba`** (inferência)
*   Função que expande um bitmap de 1 bit por pixel (bitmask) em um buffer de pixels de 4 bytes (provavelmente RGBA/BGRA), usando uma paleta de 2 cores (índice 0 e 1).

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined1 *` | `dst_buffer` | Ponteiro para buffer de destino (escrita sequencial de 4 bytes por pixel). |
| `param_2` | `int` | `src_bitmask` | Ponteiro para dados de origem (bitmask compactado, 1 bit por pixel). |
| `param_3` | `int` | `pixel_count` | Número de pixels a processar (loop count). |
| `param_4` | `int` | `palette_ptr` | Ponteiro para tabela de cores (array de 2 entradas de 4 bytes cada). |

## 3. Passo a Passo (Lógica Geral)
1.  Inicializa contador `i = 0`.
2.  Verifica se `pixel_count > 0`; se não, retorna imediatamente.
3.  **Loop Principal** (`i` de 0 até `pixel_count - 1`):
    a.  Calcula índice do byte no bitmask: `byte_index = i >> 3` (equivalente a `i / 8`).
    b.  Calcula posição do bit dentro do byte: `bit_pos = i & 7` (equivalente a `i % 8`).
    c.  Extrai máscara: `mask = 0x80 >> bit_pos` (bit mais significativo primeiro / Big-endian bit order).
    d.  Testa bit: `bit_val = (*(src_bitmask + byte_index) & mask) != 0`. Resultado: 0 ou 1.
    e.  Calcula offset na paleta: `color_offset = bit_val * 4`.
    f.  Obtém ponteiro da cor: `color_ptr = palette_ptr + color_offset`.
    g.  Copia 4 bytes de `color_ptr` para `dst_buffer` (`*dst = *color_ptr; dst[1]=color_ptr[1]...`).
    h.  Avança `dst_buffer` em 4 bytes.
    i.  Incrementa `i`.
4.  Retorna.

## 4. Globais / Estruturas (Offsets)
*Nenhum acesso a variáveis globais identificado nesta função.*
*   **Estrutura de Paleta (inferência):** Array de 2 estruturas de 4 bytes (ex: `struct Color { uint8_t r,g,b,a; }` ou `uint32_t`).
    *   Offset `+0`: Cor para bit = 0 (geralmente transparente ou background).
    *   Offset `+4`: Cor para bit = 1 (foreground).
*   **Buffer Destino:** Escrita linear de `pixel_count * 4` bytes.

## 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada.* Função puramente aritmética/de memória (leaf function).

## 6. Pseudocódigo Limpo (C)

```c
// Inferência: Expande bitmask 1bpp (MSB first) para buffer 32bpp (4 bytes/pixel) usando paleta de 2 cores.
void ExpandBitmaskToColorArray(uint8_t *dst_buffer, const uint8_t *src_bitmask, int pixel_count, const uint8_t *palette_2_colors)
{
    int i = 0;
    if (pixel_count <= 0) return;

    do {
        // Localiza byte e bit correspondente ao pixel 'i'
        int byte_index = i >> 3;          // i / 8
        int bit_index  = i & 7;           // i % 8
        uint8_t mask = 0x80 >> bit_index; // 0x80, 0x40, 0x20... 0x01 (MSB first)

        // Extrai bit (0 ou 1)
        int color_index = (src_bitmask[byte_index] & mask) != 0;

        // Seleciona cor da paleta (2 entradas de 4 bytes)
        const uint8_t *color_src = palette_2_colors + (color_index * 4);

        // Copia 4 bytes (RGBA/BGRA/ARGB) para destino
        dst_buffer[0] = color_src[0];
        dst_buffer[1] = color_src[1];
        dst_buffer[2] = color_src[2];
        dst_buffer[3] = color_src[3];

        // Avança ponteiro destino
        dst_buffer += 4;
        i++;
    } while (i < pixel_count);
}
```

## 7. Observações Adicionais
*   **Ordem dos Bits:** A máscara `0x80 >> (i & 7)` indica que o bit mais significativo (MSB, bit 7) do primeiro byte corresponde ao pixel 0. Isso é padrão em formatos como BMP (Windows), TGA, ou texturas de fonte do Blitz3D.
*   **Alinhamento:** A função não verifica alinhamento de `dst_buffer`; assume escrita byte-a-byte segura.
*   **Otimização:** Compilador gerou cópia manual de 4 bytes (`mov`/`mov` ou `rep movsd` otimizado para 4 bytes) em vez de `memcpy` ou cast para `uint32_t*`, possivelmente por alinhamento desconhecido ou `undefined1*`.
*   **Contexto Blitz3D:** Compatível com rotinas de renderização de fontes (font bitmaps) ou máscaras de colisão/decals onde 1 bit define "ligado/desligado" mapeado para cor sólida + alpha.