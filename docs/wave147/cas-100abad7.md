## Relatório de Análise: `FUN_100abad7` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`CalculateTextureOffset`** / **`GetPixelBufferOffset`** / **`ComputeSurfaceIndex`** (inferência)
*   **Justificativa:** A função realiza aritmética de ponteiros/índices baseada em largura (`stride`), altura, formato de pixel (deslocamento de 3 bits `>> 3` indica conversão bits->bytes) e coordenadas (x, y). Típico de *locking* de superfície, manipulação de *texture buffer* ou cálculo de endereço de vértice/texel.

---

### 2. Parâmetros
| Reg/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `surface` / `bufferHandle` | `int` (handle/ptr) | Handle da superfície, textura ou buffer gráfico (Blitz3D `TSurface` ou `TPixmap`). **Não nulo**. |
| `param_2` | `x` / `u` | `int` | Coordenada horizontal (em pixels ou texels). |
| `param_3` | `y` / `v` | `int` | Coordenada vertical (em linhas/scanlines). |

**Retorno:** `int` — Offset em **bytes** a partir do início do buffer de dados da superfície. Retorna `0` se `surface` for nulo.

---

### 3. Passo a Passo (Lógica Interna)

1.  **Validação de Entrada:** Verifica se `param_1` (handle da superfície) é diferente de zero. Se nulo, retorna `0` imediatamente.
2.  **Inicialização/Preparação:** Chama `FUN_100aba13(surface)`. Provavelmente valida estado, faz *lock* da superfície ou atualiza ponteiros internos (inferência).
3.  **Verificação de Formato (Pixel Depth):**
    *   Chama `FUN_100aba3f(surface)` → `iVar1` (provavelmente *bits per pixel* ou *formato*).
    *   Se `iVar1 != 4` (provavelmente **32 bpp** / 4 bytes per pixel), chama `FUN_100aba3f` novamente (possível *fallback* ou assert/debug).
    *   *Nota:* O resultado desta segunda chamada é descartado. A lógica assume 32bpp ou força esse caminho.
4.  **Coleta de Dimensões e Stride:**
    *   `iVar1 = FUN_100aba29(surface)` → **Largura (Width)** ou **Stride em pixels**.
    *   `iVar2 = FUN_100aba82(surface)` → **Stride (Pitch) em bytes** (distância entre linhas consecutivas na memória).
    *   `iVar3 = FUN_100aba3f(surface)` → **Bits por Pixel (BPP)** (confirmado como 32 pelo check anterior, mas lido novamente para o cálculo).
    *   `iVar4 = FUN_100abab1(surface)` → **Endereço Base (Base Pointer/Offset)** do buffer de pixels.
5.  **Cálculo do Offset Final (Aritmética de Ponteiro):**
    *   `offset_y = (iVar1 - param_3 - 1) * iVar2` → **Inversão do eixo Y** (Origem no canto inferior esquerdo / OpenGL style). `iVar1` atua como *Height* aqui.
    *   `offset_x = (iVar3 * param_2) >> 3` → Conversão **Bits -> Bytes** da coordenada X. `(32 * x) / 8 = 4 * x`.
    *   `return iVar4 + offset_y + offset_x`.

---

### 4. Globais / Estruturas (Offsets Inferidos)
*Nenhum acesso direto a globais visível no snippet. Toda interação é via helpers (`FUN_100abaXX`). A estrutura da superfície é opaca (handle).*

| Função Helper | Offset/Reg Interno Provável | Significado (inferência) |
| :--- | :--- | :--- |
| `FUN_100aba13` | `+0x0` / `vtable` | `Lock()` / `Validate()` / `UpdatePointers()` |
| `FUN_100aba29` | `+0xC` / `+0x10` | `Width` (ou `Pitch` em pixels) |
| `FUN_100aba82` | `+0x14` / `+0x18` | `Stride` / `Pitch` (**em bytes**) |
| `FUN_100aba3f` | `+0x8` / `+0x1C` | `Format` / `BPP` (Bits Per Pixel) |
| `FUN_100abab1` | `+0x4` / `+0x20` | `DataPtr` / `BaseAddress` (início do buffer) |

> **Atenção:** Offsets acima são **especulativos (inferência)** baseados em layouts comuns de `TSurface`/`TPixmap` do Blitz3D. O código real acessa via *getters* virtuais.

---

### 5. Chamadas Importantes (Callees)

| Endereço | Nome Simbólico | Provável Função |
| :--- | :--- | :--- |
| `FUN_100aba13` | `Surface_Lock` / `Surface_PrepareAccess` | Garante que a memória da textura está acessível na CPU (sysmem lock). |
| `FUN_100aba29` | `Surface_GetWidth` | Retorna largura lógica da superfície. |
| `FUN_100aba82` | `Surface_GetPitch` | Retorna *stride* em bytes (pode ser > `width * bpp/8` devido a alinhamento). |
| `FUN_100aba3f` | `Surface_GetBPP` / `Surface_GetFormat` | Retorna profundidade de cor (ex: 32). |
| `FUN_100abab1` | `Surface_GetBufferPtr` | Retorna ponteiro base (`void*`) dos dados de pixel. |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Tipos inferidos para clareza
typedef void* SurfaceHandle; // Blitz3D TSurface/TPixmap handle

// Protótipos dos helpers (inferência)
void    Surface_PrepareAccess(SurfaceHandle surf);
int     Surface_GetWidth(SurfaceHandle surf);      // FUN_100aba29
int     Surface_GetPitch(SurfaceHandle surf);      // FUN_100aba82 (Stride em bytes)
int     Surface_GetBPP(SurfaceHandle surf);        // FUN_100aba3f
void*   Surface_GetBufferPtr(SurfaceHandle surf);  // FUN_100abab1

/**
 * Calcula o offset em bytes para o pixel (x, y) em uma superfície 32bpp.
 * Origem (0,0) é CANTO INFERIOR ESQUERDO (Bottom-Left).
 * Retorna 0 se surface for nulo.
 */
int CalculateSurfacePixelOffset(SurfaceHandle surface, int x, int y)
{
    // 1. Guarda nula
    if (surface == NULL) {
        return 0;
    }

    // 2. Prepara/Locka a superfície para acesso CPU
    Surface_PrepareAccess(surface); // FUN_100aba13

    // 3. Verifica/Força formato 32bpp (4 bytes)
    //    O check original: if (GetBPP() != 4) GetBPP(); // Segundo call ignorado? (inferência: debug/assert)
    int bpp = Surface_GetBPP(surface); 
    if (bpp != 32) { // 4 bytes == 32 bits
        // Comportamento original apenas relê, mas cálculo abaixo assume 32bpp (>> 3)
        // Surface_GetBPP(surface); // Chamada fantasma no original
    }

    // 4. Obtém propriedades geométricas e de memória
    int width       = Surface_GetWidth(surface);      // FUN_100aba29 (Usado como Height no calc Y)
    int pitchBytes  = Surface_GetPitch(surface);      // FUN_100aba82 (Stride real em bytes)
    int bpp_calc    = Surface_GetBPP(surface);        // FUN_100aba3f (Relido para cálculo X)
    void* basePtr   = Surface_GetBufferPtr(surface);  // FUN_100abab1

    // 5. Cálculo do Offset (Aritmética de Ponteiro)
    //    Y Invertido: (Height - 1 - y) * Pitch
    //    X Linear:  (BPP * x) / 8  -> (32 * x) >> 3 == 4 * x
    int offset_y = (width - y - 1) * pitchBytes;
    int offset_x = (bpp_calc * x) >> 3; // Divide por 8 (bits -> bytes)

    return (int)basePtr + offset_y + offset_x;
}
```

---

### 7. Observações Finais & Inferências Críticas

1.  **Sistema de Coordenadas (Inferência Forte):** O cálculo `(width - y - 1)` indica **origem no canto inferior esquerdo (Bottom-Left)**, padrão OpenGL / Blitz3D nativo para texturas/superfícies, **não** o canto superior esquerdo (Top-Left) padrão Win32/GDI.
2.  **Uso Duplo de `Width` (Inferência):** `FUN_100aba29` retorna `width`, mas é usado no cálculo de `offset_y` como se fosse `height`. **Possibilidades:**
    *   A superfície é **quadrada** (Width == Height).
    *   `FUN_100aba29` retorna `Height` apesar do nome "GetWidth" (comum em engines onde "Width" da textura = dimensão principal).
    *   Bug no decompilador: `FUN_100aba29` na verdade é `GetHeight`.
3.  **Cálculo X (`>> 3`):** Confirma que `FUN_100aba3f` retorna **bits** (ex: 32), não bytes. O deslocamento de 3 bits divide por 8.
4.  **Check `!= 4`:** Compara `bpp` (bits?) com 4. Se `bpp` é 32, a comparação `32 != 4` é verdadeira. Se a função retorna **bytes per pixel**, então `4 == 32bpp`. A leitura posterior `bpp_calc * x >> 3` só faz sentido se `bpp_calc` for **bits** (32). Logo, o check `!= 4` checa se **não é 4 bits (16 cores?)** ou se a função `GetBPP` retorna **bytes** no check e **bits** no cálculo (inconsistência provável do decompilador/otimizador). **Mais provável:** `GetBPP` retorna **bytes** (4). O cálculo `(4 * x) >> 3` resultaria em `x/2` (errado para 32bpp).
    *   **Conclusão:** `FUN_100aba3f` retorna **BITS** (32). O check `!= 4` no assembly verifica `!= 4` (bits?), o que seria sempre verdade para 32bpp. **Ou** o decompilador mascarou uma constante: `CMP EAX, 20h` (32) -> `JNE ...` mas Ghidra mostrou `4`. **Assumo 32bpp fixo.**
5.  **Chamada Fantasma:** `FUN_100aba3f` chamado duas vezes seguidas no bloco `if`, segunda sem uso do retorno. Provável artefato de compilação *debug* (assert) ou código morto.