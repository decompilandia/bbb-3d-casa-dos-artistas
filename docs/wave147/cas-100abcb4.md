## Relatório de Análise: `FUN_100abcb4` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`ExpandIndexedColorsToRGBA`** / **`DecodePaletteIndices`** / **`UnpackPixelData`** (inferência)
*Função que expande um buffer de índices de cor (paleta) para um buffer de pixels RGBA de 32 bits (4 bytes por pixel), ignorando o canal Alpha (deixando-o como lixo/zero).*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined1 *` ( `byte*` / `uint8_t*` ) | `dst_buffer` | **Saída:** Ponteiro para o buffer de destino (pixels RGBA, 4 bytes por pixel). |
| `param_2` | `int` | `src_indices` | **Entrada:** Ponteiro para o buffer de origem (índices de paleta, 1 byte por pixel). |
| `param_3` | `int` | `pixel_count` | **Entrada:** Número de pixels a processar (contagem de iterações). |
| `param_4` | `int` | `palette_ptr` | **Entrada:** Ponteiro para a tabela de paleta (array de cores RGB, 4 bytes por entrada). |

---

### 3. Passo a Passo (Lógica Interna)
1.  **Inicialização:** Zera o contador de loop `i` (`iVar1`).
2.  **Guarda de Entrada:** Verifica se `pixel_count` (`param_3`) é maior que zero. Se não, retorna imediatamente.
3.  **Loop Principal (`do-while`):** Para cada índice `i` de `0` até `pixel_count - 1`:
    a.  **Carrega Índice:** Lê `src_indices[i]` (1 byte sem sinal).
    b.  **Calcula Offset na Paleta:** Multiplica o índice por **4** (tamanho da entrada da paleta: 4 bytes).
    c.  **Copia Componente R:** Copia `palette[offset + 0]` para `dst_buffer[0]`.
    d.  **Copia Componente G:** Copia `palette[offset + 1]` para `dst_buffer[1]`.
    e.  **Copia Componente B:** Copia `palette[offset + 2]` para `dst_buffer[2]`.
    f.  **Ignora Alpha:** **Não** escreve em `dst_buffer[3]` (o 4º byte do pixel de destino permanece inalterado/lixo).
    g.  **Avança Destino:** Incrementa ponteiro `dst_buffer` em **4 bytes** (próximo pixel RGBA).
    h.  **Incrementa Contador:** `i++`.
4.  **Retorno:** Fim da função.

---

### 4. Globais / Estruturas (Offsets)
*Nenhuma variável global acessada diretamente. A estrutura de dados é inferida pelos offsets de acesso à memória.*

#### **Estrutura: Paleta (`param_4`)**
Array de estruturas de 4 bytes (provavelmente `struct { uint8_t r, g, b, pad; }` ou `uint32_t` ARGB/RGBA).
| Offset | Tamanho | Descrição |
| :--- | :---: | :--- |
| `+0` | 1 byte | Componente **Vermelho (R)** |
| `+1` | 1 byte | Componente **Verde (G)** |
| `+2` | 1 byte | Componente **Azul (B)** |
| `+3` | 1 byte | **Padding / Alpha da Paleta** (Lido implicitamente pelo stride `*4`, mas **não copiado** para o destino). |

#### **Buffer de Destino (`param_1`)**
Escrita sequencial de pixels de 4 bytes (Stride = 4).
| Offset Relativo | Tamanho | Descrição |
| :--- | :---: | :--- |
| `+0` | 1 byte | **R** (Origem: Paleta `+0`) |
| `+1` | 1 byte | **G** (Origem: Paleta `+1`) |
| `+2` | 1 byte | **B** (Origem: Paleta `+2`) |
| `+3` | 1 byte | **A / Lixo** (**Não escrito** pela função) (inferência) |

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo. Função puramente de manipulação de memória (memcpy otimizado manualmente).*

---

### 6. Pseudocódigo Limpo (C99)

```c
#include <stdint.h>
#include <stddef.h>

/**
 * Expande um buffer de índices de paleta (8bpp) para um buffer RGB(A) de 32bpp.
 * 
 * @param dst_buffer   Ponteiro para buffer de destino (uint8_t[4 * pixel_count]).
 *                     Formato de saída: R, G, B, X (4º byte NÃO modificado).
 * @param src_indices  Ponteiro para buffer de índices (uint8_t[pixel_count]).
 * @param pixel_count  Número de pixels a converter.
 * @param palette_ptr  Ponteiro para tabela de paleta (uint8_t[256 * 4] ou similar).
 *                     Formato da paleta: R, G, B, Pad (stride 4 bytes por entrada).
 */
void ExpandIndexedColorsToRGBA(
    uint8_t *dst_buffer,      // param_1
    const uint8_t *src_indices, // param_2
    int pixel_count,          // param_3
    const uint8_t *palette_ptr  // param_4
) {
    // Guarda: contagem inválida ou zero
    if (pixel_count <= 0) {
        return;
    }

    for (int i = 0; i < pixel_count; i++) {
        // 1. Obtém o índice do pixel atual (0-255)
        uint8_t index = src_indices[i];

        // 2. Calcula endereço base da cor na paleta (stride = 4 bytes)
        //    palette_ptr + (index * 4)
        const uint8_t *pal_color = &palette_ptr[index * 4];

        // 3. Copia componentes RGB (3 bytes)
        dst_buffer[0] = pal_color[0]; // R
        dst_buffer[1] = pal_color[1]; // G
        dst_buffer[2] = pal_color[2]; // B

        // 4. NOTA: dst_buffer[3] (Alpha) NÃO É ESCRITO.
        //    Mantém valor anterior da memória (lixo ou 0 se buffer zerado antes).

        // 5. Avança ponteiro de destino para próximo pixel (4 bytes)
        dst_buffer += 4;
    }
}
```

---

### 7. Observações Técnicas & Inferências
1.  **Stride da Paleta = 4:** A multiplicação por 4 (`* 4`) indica que cada entrada da paleta ocupa 4 bytes. Como apenas 3 bytes (R, G, B) são copiados, o 4º byte da paleta (offset `+3`) é **padding** ou **Alpha da paleta** que é descartado na expansão. (inferência)
2.  **Canal Alpha de Destino Não Inicializado:** A função escreve exatamente 3 bytes por iteração e avança 4. O byte Alpha do buffer de destino (`dst[3]`) **não é tocado**. O chamador **deve** pré-inicializar o buffer (ex: `memset(dst, 0xFF, size)` para Alpha opaco) se necessário. (inferência crítica)
3.  **Otimização de Compilador:** O código original usa `do-while` com `param_1 = param_1 + 4` (pointer arithmetic no registrador), típico de compilação `O2`/`O3` para loops de cópia de memória simples.
4.  **Tipos `undefined1`:** Indica `uint8_t` / `byte` / `char` sem sinal. O cast `(uint)*(byte *)` garante promoção para inteiro sem extensão de sinal para o cálculo do offset.
5.  **Contexto Blitz3D:** Comum em renderização de software, lightmaps, ou texturas paletizadas (8bpp -> 32bpp) para upload para GPU (texturas `D3DFMT_A8R8G8B8` / `X8R8G8B8`).