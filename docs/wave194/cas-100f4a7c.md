# Relatório de Análise: `FUN_100f4a7c`

## 1. Informações Gerais
*   **Endereço:** `0x100f4a7c`
*   **Nome Provável:** `DecodeFixedPointAndCall` / `ProcessPackedFloat` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint` (32-bit) | Valor empacotado contendo sinal, expoente e mantissa em formato *fixed-point* personalizado (inferência). |

## 3. Estrutura do Dado de Entrada (Bitfields) (inferência)
A função interpreta `param_1` como uma estrutura de bits compacta (provavelmente 1.10.21 ou similar):

| Bits | Máscara / Shift | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| 31 | `0x80000000` | **Sinal** | `1` = Negativo, `0` = Positivo. |
| 30-21 | `>> 0x15 & 0x3FF` (10 bits) | **Expoente Bruto** | Valor *biased* (provavelmente bias `0x314` = 788 decimal). |
| 20-0 | `& 0x1FFFFF` (21 bits) | **Mantissa Bruta** | Parte fracionária/inteira sem sinal. |

## 4. Passo a Passo (Lógica Interna)
1.  **Extração da Mantissa:** Isola os 21 bits menos significativos (`param_1 & 0x1FFFFF`) e converte para `double` (ponto flutuante IEEE 754).
2.  **Aplicação do Sinal:** Testa o bit 31 (`param_1 & 0x80000000`). Se ativo, nega o valor `double` da mantissa.
3.  **Extração e Desvio do Expoente:**
    *   Desloca 21 bits à direita (`>> 0x15`).
    *   Máscara com `0x3FF` (10 bits).
    *   Subtrai a constante `0x314` (788 decimal) para obter o expoente real (*unbias*).
4.  **Chamada Externa:** Invoca `FUN_100a9d44` passando o valor `double` calculado (mantissa sinalizada) e o expoente inteiro calculado.

## 5. Globais / Estruturas Acessadas
*   **Nenhuma global acessada diretamente.** A função opera apenas no parâmetro de entrada e constantes imediatas.

## 6. Chamadas Importantes
| Endereço | Nome (Original) | Provável Finalidade | Argumentos |
| :--- | :--- | :--- | :--- |
| `0x100a9d44` | `FUN_100a9d44` | **`ldexp` / `scalbn` / `Math_Scalb`** (inferência) | `(double mantissa, int expoente)` -> Calcula `mantissa * 2^expoente`. |

> **Nota:** A assinatura `(double, int)` e a operação matemática (mantissa * 2^expoente) correspondem exatamente à função padrão C `ldexp` ou `scalbn`. O Blitz3D costuma ter wrappers internos para isso.

## 7. Pseudocódigo Limpo (Reconstruído)

```c
// Protótipo da função chamada (inferência baseada na assinatura e uso)
extern double FUN_100a9d44(double mantissa, int exponent); // Provavelmente ldexp/scalbn

void DecodePackedFloatAndScale(uint packedValue)
{
    // 1. Extrai Mantissa (21 bits: 0-20)
    // Assume inteiro sem sinal -> conversão para double
    double mantissa = (double)(packedValue & 0x1FFFFF);

    // 2. Aplica Sinal (Bit 31)
    if ((packedValue & 0x80000000) != 0) {
        mantissa = -mantissa;
    }

    // 3. Extrai Expoente (10 bits: 21-30) e remove Bias (0x314 = 788)
    // Shift 0x15 = 21 bits. Mask 0x3FF = 10 bits.
    int rawExponent = (packedValue >> 21) & 0x3FF;
    int exponent = rawExponent - 0x314; // Bias = 788

    // 4. Calcula valor final: mantissa * 2^exponent
    // Delegação para rotina de math interna (ldexp)
    FUN_100a9d44(mantissa, exponent);
}
```

## 8. Observações Finais
*   **Formato Numérico:** Trata-se de um formato *fixed-point* ou *float* personalizado de 32 bits (1 bit sinal, 10 bits expoente, 21 bits mantissa), não IEEE 754 padrão (que seria 1-8-23).
*   **Bias do Expoente:** `0x314` (788) é um bias incomum (IEEE single usa 127, double usa 1023). Sugere faixa dinâmica específica da engine (inferência).
*   **Precisão:** Mantissa de 21 bits oferece ~6 dígitos decimais de precisão.
*   **Destino do Resultado:** `FUN_100a9d44` retorna `double`, mas `FUN_100f4a7c` é `void`. O resultado final provavelmente fica no registrador `ST(0)` (x87) / `XMM0` (SSE) para uso pelo chamador, ou `FUN_100a9d44` possui efeito colateral (ex: push na stack de VM).