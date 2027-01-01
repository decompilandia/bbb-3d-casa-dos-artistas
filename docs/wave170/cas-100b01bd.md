# Relatório de Análise: `FUN_100b01bd` (Conversão/Desempacotamento de Dados de Vértice/Imagem)

## 1. Identificação e Assinatura
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `ConvertPackedRGB_4to3` / `UnpackVertexColor_4to3` / `CopyRGB_SkipAlpha` |
| **Endereço** | `0x100b01bd` |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BBB3D) |
| **Retorno** | `void` |

## 2. Parâmetros
| Reg/Stack | Nome Original | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `dst` | `uint8_t *` | **Destino**: Buffer de saída para dados **empacotados (3 bytes/pixel: R, G, B)**. |
| `param_2` | `src` | `uint8_t *` | **Origem**: Buffer de entrada com dados **com padding/alpha (4 bytes/pixel: R, G, B, X)**. |
| `param_3` | `count` | `int` | **Contagem**: Número de elementos (vértices/pixels) a processar. |

## 3. Análise Passo a Passo
1.  **Guarda de Entrada**: Verifica se `count > 0`. Se `<= 0`, retorna imediatamente.
2.  **Loop Principal** (`do-while`): Executa exatamente `count` vezes.
3.  **Cópia de Componentes (3 bytes)**:
    *   `dst[0] = src[0]` (Componente 1: Geralmente **Red**)
    *   `dst[1] = src[1]` (Componente 2: Geralmente **Green**)
    *   `dst[2] = src[2]` (Componente 3: Geralmente **Blue**)
4.  **Avanço de Ponteiros (Stride)**:
    *   `dst += 3` → Avança **3 bytes** (formato *packed* RGB24).
    *   `src += 4` → Avança **4 bytes** (formato *padded* RGB32 / RGBA32 / ARGB32). **O 4º byte (Alpha/Padding) é ignorado/descartado.**
5.  **Decremento e Teste**: `count--`; repete até `count == 0`.

## 4. Globais, Estruturas e Offsets
*Nenhuma variável global ou estrutura complexa acessada diretamente.*
*   **Offsets de Memória (Relativos aos ponteiros base):**
    *   `src + 0x0`: Byte 0 (R)
    *   `src + 0x1`: Byte 1 (G)
    *   `src + 0x2`: Byte 2 (B)
    *   `src + 0x3`: **Byte Ignorado** (Alpha / Padding / Unused)
    *   `dst + 0x0`: Byte 0 (R)
    *   `dst + 0x1`: Byte 1 (G)
    *   `dst + 0x2`: Byte 2 (B)

## 5. Chamadas Importantes (Call Graph)
*Nenhuma chamada de função externa (`CALL`) identificada.* Função *leaf* (folha) puramente de manipulação de memória.

## 6. Contexto do Jogo (Blitz3D / BBB3D) — *Inferências*
*   **Formato Origem (4 bytes)**: Comum em **Vertex Buffers** (formato `D3DFVF_DIFFUSE` costuma ser `DWORD` ARGB) ou **Texturas/Imagens** carregadas como 32bpp (RGBA/ARGB).
*   **Formato Destino (3 bytes)**: Comum em **Vertex Buffers compactos** (formato custom `RGB` sem alpha para economizar banda/largura de banda no barramento AGP/PCIe de época) ou **Superfícies de Renderização 24bpp**.
*   **Cenário Provável**: Preparação de dados de cor de vértice para upload em `IDirect3DDevice7::DrawPrimitive` / `DrawIndexedPrimitive` usando *Vertex Format* sem componente Alpha no diffuse, ou conversão de textura 32bpp para 24bpp para software rendering / lightmapping.

## 7. Pseudocódigo Limpo (C Anotado)

```c
/**
 * Converte array de cores 32-bit (4 bytes: R,G,B,X) para 24-bit packed (3 bytes: R,G,B).
 * Descarta o 4º componente (Alpha ou Padding) de cada elemento.
 * 
 * @param dst   Buffer destino (tamanho mínimo: count * 3 bytes).
 * @param src   Buffer origem  (tamanho mínimo: count * 4 bytes).
 * @param count Número de pixels/vértices a converter.
 */
void ConvertRGB_32bppTo24bpp(uint8_t *dst, const uint8_t *src, int count)
{
    // Guarda: evita loop com contagem inválida
    if (count <= 0) return;

    // Loop de desempacotamento (otimizado para contagem conhecida > 0)
    do {
        // Copia componentes RGB (Little Endian assumido: R, G, B na memória)
        dst[0] = src[0];  // Red
        dst[1] = src[1];  // Green
        dst[2] = src[2];  // Blue
        // src[3] (Alpha/Padding) é implicitamente ignorado

        // Avança strides
        dst += 3; // Stride destino: 3 bytes (Packed RGB24)
        src += 4; // Stride origem:  4 bytes (Padded RGB32/RGBA32)
        
    } while (--count != 0); // Decresce e testa no final (do-while)
}
```

## 8. Observações de Otimização/Segurança
*   **Alinhamento**: A função assume ponteiros `uint8_t` (byte-aligned), segura para qualquer endereço.
*   **Overlap**: Comportamento indefinido se `dst` e `src` sobreporem-se de forma que `dst` esteja "à frente" de `src` na memória (escrita destrói leitura futura). `memmove` não é usado; é `memcpy` manual.
*   **Vetorização**: Candidata forte a `rep movsb` / `pshufb` (SSE) / `ldr/st3` (NEON) em builds otimizados modernos, mas o código original é scalar intencional para compatibilidade/debug.