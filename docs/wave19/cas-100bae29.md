# Relatório de Análise de Função Descompilada

## 1. Identidade da Função
*   **Nome Provável:** `CalculateImageDimensions` ou `AllocateTextureBuffers` (Inferido).
*   **Origem:** Blitz3D Runtime (Casa dos Artistas / BBB3D).
*   **Objetivo:** Calcular dimensões finais de uma imagem/textura (largura, altura, bpp) aplicando regras de formato (compactação, flags) e alocar os buffers de memória necessários.

## 2. Parâmetros
*   **`param_1` (int):** Ponteiro para a estrutura do objeto imagem/textura (`Image` ou `Texture`). Será referido como `*img`.

## 3. Estruturas e Globais (Offsets)
Análise dos membros da estrutura inferida (`param_1`):

| Offset (Hex) | Offset (Dec) | Tipo Provável | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `0x70` | 112 | uint (Flags) | `img_flags` | Flags de estado (ex: compactação, paleta). |
| `0x71` | 113 | byte (Flags) | `img_format` | Formato do pixel/compactação. |
| `0x72` | 114 | byte (Flags) | `img_flags2` | Flags secundárias. |
| `0x78` | 120 | int | `img_bank` | Banco de dados/Memory Bank. |
| `0xCC` | 204 | int | `img_virtual_w` | Largura virtual/original. |
| `0xD0` | 208 | int | `img_real_w` | Largura real/calculada. |
| `0xDC` | 220 | int | `img_pitch` | Largura da linha em bytes (Pitch). |
| `0xE0` | 224 | int | `img_real_h` | Altura real/calculada. |
| `0xE8` | 232 | int* | `img_buffer1` | Ponteiro para buffer principal. |
| `0xEC` | 236 | int* | `img_buffer2` | Ponteiro para buffer auxiliar. |
| `0x123` | 291 | char (Bool) | `img_is_compressed` | Flag: Imagem está compactada? |
| `0x124` | 292 | byte | `img_comp_ratio` | Índice de razão de compactação. |
| `0x126` | 294 | char | `img_color_mode` | Modo de cor (0=RGB, 2=..., 3=...). |
| `0x129` | 297 | byte | `img_bpp` | Bits por pixel (8, 16, 24, 32). |

**Globais (Inferidos):**
*   `_DAT_10102964`, `DAT_10102980`: Contexto de dimensões padrão (provavelmente 1 e dimensões de tela ou textura).
*   `DAT_1010292c`, `DAT_10102948`: Tabelas de consulta (LUT) para dimensões de compactação/mipmap.

## 4. Passo a Passo da Execução
1.  **Inicialização:** Limpa o membro `img_bank` e chama função de reset/preparação (`FUN_100b2160`).
2.  **Cálculo de Dimensões:**
    *   Verifica se `img_is_compressed` é falso. Se sim, copia dimensões virtuais para reais.
    *   Se compactada, aplica fórmulas de escala usando tabelas globais para calcular Largura e Altura reais.
3.  **Ajuste de Bits Por Pixel (BPP):**
    *   Verifica flags em `img_flags` (0x1000, 0x8000) e `img_color_mode`.
    *   Aplica regras complexas: dobra BPP, fixa em 32 bits, ou ajusta para compatibilidade de hardware. Ex: Se flag `0x1000` ativa e modo 0, garante mínimo de 8 bits e dobra se `img_some_flag` ativo.
4.  **Limites de Segurança:**
    *   Verifica flags extras (offset `0x71` & `0x40`) para forçar limites mínimos de tamanho/estrutura caso não satisfaça condições complexas.
5.  **Alocação de Memória:**
    *   Calcula o tamanho necessário para os buffers baseado em `Largura * Altura * BPP`.
    *   **Buffer 2 (`img_buffer2`):** Aloca espaço para os dados da imagem principal.
    *   **Buffer 1 (`img_buffer1`):** Aloca espaço para metadados/headers.
6.  **Finalização:** Preenche o buffer 1 com zeros e ativa a flag `0x40` em `img_flags` indicando "Pronto/Validado".

## 5. Chamadas Importantes
*   `FUN_100b2160(param_1)`: Provavelmente `Image_Reset` ou `Texture_Unlock`.
*   `FUN_100b1aa8(param_1, size)`: Provavelmente `Memory_Alloc` ou `Buffer_Create`. Responsável por alocar memória dinâmica.
*   `FUN_100b1b0c(param_1, buffer, 0, size)`: Provavelmente `Memory_Clear` ou `Memset`.

## 6. Pseudocódigo Limpo

```c
void Image_CalculateBuffers(Image* img) {
    uint width_ratio, height, bpp_calc, pitch;
    uint buffer_size1, buffer_size2;
    
    img->bank = 0;
    Image_Reset(img); // FUN_100b2160

    // 1. Cálculo de Dimensões
    if (img->is_compressed == 0) {
        img->real_width = img->virtual_width;
        height = img->virtual_height;
        img->pitch = img->virtual_pitch + 1;
    } else {
        // Lógica de escala de compactação (simplificada)
        width_ratio = calc_ratio(img->virtual_width);
        img->real_width = width_ratio;
        
        // Usa tabela de offsets para altura baseada no tipo de compressão
        int idx = img->comp_ratio * 4;
        height = calc_ratio_height(img->virtual_height, tables[idx]);
        
        img->pitch = calc_pitch(img->bpp, height);
    }

    // 2. Ajuste de BPP (Bits Por Pixel)
    bpp_calc = img->bpp;
    
    // Flag 0x1000 (Provavelmente Mask/Alpha)
    if (img->flags & 0x1000) {
        if (img->color_mode == 3) {
            bpp_calc = (img->has_alpha) ? 0x20 : 0x18;
        } else if (img->color_mode == 0) {
            if (bpp_calc < 8) bpp_calc = 8;
            if (img->has_alpha) bpp_calc *= 2; // Dobra para Alpha
        } else if (img->color_mode == 2) {
            if (img->has_alpha) bpp_calc = (bpp_calc << 2) / 3;
        }
    }
    
    // Flag 0x8000 (Provavelmente High Res)
    if (img->flags & 0x8000) {
        // Lógica similar para ajuste de alta resolução...
        bpp_calc = 0x20; // Exemplo simplificado
    }

    // 3. Alocação
    // Tamanho do buffer principal (pixels)
    uint pixel_data_size = (((height + 7) & 0xFFFFFFF8) * bpp_calc + 7) / 8 + 1;
    uint row_data_size = (bpp_calc + 7) / 8;

    buffer_size1 = pixel_data_size + row_data_size + 1;
    img->buffer2 = Memory_Alloc(img, buffer_size1);

    // Tamanho do header/metadata
    buffer_size2 = img->pitch + 1;
    img->buffer1 = Memory_Alloc(img, buffer_size2);

    // Limpa o buffer de metadados
    Memory_Clear(img, img->buffer1, 0, buffer_size2);

    // Marca como inicializado
    img->flags |= 0x40;
}
```

## 7. Notas e Inferências
*   As constantes `0x1000` e `0x8000` sugerem alterações no fluxo dependendo do formato de textura desejado (ex: texturas de luz, detalhe, ou alpha canal).
*   A lógica aritmética `(val + 7) >> 3` é típica para conversão de **bits para bytes** (arredondamento para cima), confirmando manipulação de BPP.
*   A presença de duas alocações (`buffer1` e `buffer2`) sugere que uma armazena os dados brutos da imagem e outra armazena metadados de controle ou headers de arquivo (formato BBB3D).