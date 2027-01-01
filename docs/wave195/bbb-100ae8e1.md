## Relatório de Análise: `FUN_100ae8e1`

### 1. Nome Provável
**`bbFloatFromIntBits`** ou **`DecodePackedFloat`** (inferência)
*   Função que decodifica um inteiro de 32 bits (`uint`) empacotado contendo sinal, expoente e mantissa em um `double` (float de precisão dupla do Blitz3D) e chama uma rotina de conversão/armazenamento interna.

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX/Stack) | `uint32_t` | `packedValue` | Inteiro de 32 bits codificado no formato **Sinal (1 bit) | Expoente (10 bits) | Mantissa (21 bits)**. |

### 3. Passo a Passo
1.  **Extração da Mantissa (21 bits):**
    *   Aplica máscara `0x1FFFFF` (21 bits menos significativos) em `param_1`.
    *   Converte o resultado para `double` (precisão dupla). -> `dVar1`.
2.  **Aplicação do Sinal (Bit 31):**
    *   Testa o bit mais significativo (`param_1 & 0x80000000`).
    *   Se definido (negativo), nega `dVar1` (`dVar1 = -dVar1`).
3.  **Extração e Ajuste do Expoente (10 bits):**
    *   Desloca `param_1` 21 bits para a direita (`>> 0x15`).
    *   Aplica máscara `0x3FF` (10 bits) para isolar o expoente bruto.
    *   Subtrai o **bias (viés) `0x314` (788 decimal)** do expoente bruto.
    *   *Nota:* O bias `788` é incomum para IEEE 754 padrão (single=127, double=1023), sugerindo formato proprietário Blitz3D ou ponto fixo escalado.
4.  **Chamada Interna:**
    *   Chama `FUN_10086b14` passando a mantissa sinalizada (`dVar1`) e o expoente ajustado (`exp_adjusted`).

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso a globais ou estruturas (structs) detectado diretamente nesta função.* A função opera puramente sobre o parâmetro de entrada e passa o resultado para outra rotina.

### 5. Chamadas Importantes
| Endereço | Nome Sugerido | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_10086b14` | `bbLdexp` / `ApplyExponent` | `void (double mantissa, int exponent)` | Rotina interna que provavelmente calcula `mantissa * 2^exponent` (equivalente a `ldexp`) ou constrói o `double` final da VM Blitz3D. |

### 6. Pseudocódigo Limpo

```c
// Formato empacotado inferido (32 bits):
// [Bit 31]       : Sinal (0=Pos, 1=Neg)
// [Bits 30-21]   : Expoente (10 bits, bias 0x314 / 788)
// [Bits 20-0]    : Mantissa (21 bits, inteiro não sinalizado)

void bbFloatFromIntBits(uint32_t packedValue)
{
    // 1. Extrai mantissa bruta (21 bits) e converte para double
    double mantissa = (double)(packedValue & 0x1FFFFF);

    // 2. Aplica sinal (Bit 31)
    if ((packedValue & 0x80000000) != 0) {
        mantissa = -mantissa;
    }

    // 3. Extrai expoente (10 bits) e remove bias (0x314 = 788)
    //    Shift 0x15 = 21 bits. Mask 0x3FF = 10 bits.
    int rawExponent = (packedValue >> 21) & 0x3FF;
    int adjustedExponent = rawExponent - 0x314; // Bias proprietário (inferência)

    // 4. Delega cálculo final (mantissa * 2^exponent) para rotina interna
    //    FUN_10086b14 provavelmente implementa ldexp ou normalização final.
    bbLdexp_Internal(mantissa, adjustedExponent); // FUN_10086b14
}
```

---
**Observações Finais:**
*   O formato de 21 bits de mantissa + 10 bits de expoente + 1 bit de sinal totaliza 32 bits, ocupando exatamente um `uint`.
*   O bias `0x314` (788) não corresponde a padrões IEEE 754 comuns, indicando fortemente uma representação de ponto flutuante **personalizada da engine Blitz3D** (provavelmente para otimização em VM ou formato de arquivo específico do jogo "Casa dos Artistas").
*   A função não retorna valor (`void`), sugerindo que `FUN_10086b14` armazena o resultado em um registrador da VM (ex: `FPU stack top`, `eax:edx`, ou variável global de resultado) ou empilha na stack de floats da VM.