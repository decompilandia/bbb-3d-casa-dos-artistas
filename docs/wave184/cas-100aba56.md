## Relatório de Análise: `FUN_100aba56`

### 1. Informações Gerais
*   **Endereço:** `0x100aba56`
*   **Nome Provável:** `CalcularTamanhoBufferImagem` / `GetImageBufferSize` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D)
*   **Retorno:** `uint` (tamanho em bytes)

### 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para estrutura de imagem/superfície (`BBImage*` ou similar). Se `NULL`, retorna 0. |

### 3. Estruturas e Globais (Offsets)
*Nenhum acesso direto a globais ou offsets de estrutura identificado no corpo desta função. A lógica delega a funções auxiliares.*

### 4. Chamadas Importantes
| Endereço | Nome (Original) | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100aba13` | `FUN_100aba13` | `GetImageWidth` / `ImageWidth` | Retorna a largura da imagem em pixels. |
| `0x100aba3f` | `FUN_100aba3f` | `GetImageHeight` / `ImageHeight` | Retorna a altura da imagem em pixels. |

### 5. Passo a Passo (Análise Lógica)
1.  **Verificação de Nulo:** Verifica se `param_1` (ponteiro da imagem) é `0` (NULL).
2.  **Retorno Antecipado:** Se nulo, retorna `0` imediatamente.
3.  **Obtenção de Dimensões:**
    *   Chama `FUN_100aba13(param_1)` para obter a **largura** (`iVar1`).
    *   Chama `FUN_100aba3f(param_1)` para obter a **altura** (`iVar2`).
4.  **Cálculo do Tamanho do Buffer:**
    *   Calcula `largura * altura` (total de pixels).
    *   Adiciona `7` (arredondamento para cima para o próximo múltiplo de 8).
    *   Desloca 3 bits para a direita (`>> 3`), equivalente a dividir por 8.
    *   **Resultado:** Tamanho em **bytes** para armazenar `largura * altura` **bits** (1 bit por pixel).
5.  **Retorno:** Retorna o valor calculado (`uVar3`).

### 6. Pseudocódigo Limpo (C)

```c
/**
 * Calcula o tamanho do buffer (em bytes) necessário para armazenar os dados
 * de uma imagem no formato 1 bit por pixel (bitmap monocromático/máscara).
 * 
 * @param imagem Ponteiro para a estrutura da imagem (BBImage*).
 * @return Tamanho em bytes, ou 0 se o ponteiro for nulo.
 */
uint CalcularTamanhoBufferImagem(int imagem)
{
    // Verifica ponteiro inválido
    if (imagem == 0) {
        return 0;
    }

    // Obtém dimensões (inferência: nomes das funções auxiliares)
    int largura  = GetImageWidth(imagem);   // FUN_100aba13
    int altura   = GetImageHeight(imagem);  // FUN_100aba3f

    // Calcula total de pixels
    uint total_pixels = (uint)(largura * altura);

    // Calcula bytes necessários para 'total_pixels' bits.
    // Fórmula: (bits + 7) / 8  <=>  (bits + 7) >> 3
    uint tamanho_bytes = (total_pixels + 7) >> 3;

    return tamanho_bytes;
}
```

### 7. Observações Finais
*   A função assume formato **1bpp (1 bit per pixel)**, comum para máscaras de colisão, fontes ou máscaras de recorte (stencil) em engines antigos como Blitz3D.
*   O arredondamento `(+ 7) >> 3` garante que linhas incompletas de 8 pixels ocupem um byte inteiro no buffer.
*   As funções `FUN_100aba13` e `FUN_100aba3f` são chamadas consecutivamente; a ordem (largura depois altura) é inferência baseada na convenção padrão `Width * Height`.