# Relatório de Análise: `FUN_100da39d`

## 1. Informações Gerais
*   **Endereço:** `0x100da39d`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), argumentos passados via pilha/registradores (`param_1` em `AL`/`EAX`, `param_2` e `param_3` em `EDX`/`ECX` ou pilha).
*   **Nome Provável:** `CalculateOffsetWithFlags` / `ApplyScaledOffset` / `ComputePositionDelta` (inferência).
*   **Retorno:** `int` (valor final clampado para `short` / 16-bit signed).

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo | Significado Provável |
| :--- | :--- | :--- | :--- |
| `param_1` | `flags` | `byte` (uint8) | Bitmask de controle de cálculo (bits 0, 1, 2, 3). |
| `param_2` | `baseValue` | `int` | Valor base / posição inicial / coordenada base. |
| `param_3` | `magnitude` | `int` | Magnitude / delta / valor de entrada para escalonamento. |

## 3. Análise Passo a Passo
1.  **Inicialização:** `iVar1 = magnitude / 8` (shift right 3). Base do cálculo é 12.5% da magnitude.
2.  **Flag Bit 2 (0x04):** Se setado, adiciona `magnitude` inteira (100%). Total parcial: 112.5%.
3.  **Flag Bit 1 (0x02):** Se setado, adiciona `magnitude / 2` (50%). Total parcial: 162.5% (se ambos 0x04 e 0x02).
4.  **Flag Bit 0 (0x01):** Se setado, adiciona `magnitude / 4` (25%). Total parcial: 187.5% (se 0x04, 0x02, 0x01).
5.  **Flag Bit 3 (0x08):** Se setado, inverte o sinal do acumulador (`iVar1 = -iVar1`).
6.  **Aplicação Base:** Soma `baseValue` ao resultado escalonado.
7.  **Clamping (Saturação 16-bit):**
    *   Verifica se o resultado cabe em `short` (16 bits signed: -32768 a 32767).
    *   Se **não couber** (overflow/underflow), satura para limites:
        *   Se `iVar1 > 32767` -> retorna `32767` (`0x7FFF`).
        *   Se `iVar1 < -32768` -> retorna `-32768` (`0x8000`).
    *   *Nota:* A lógica `((-0x8001 < iVar1) - 1 & 0xffff0001) + 0x7fff` implementa exatamente essa saturação sem branches.

## 4. Globais / Estruturas / Offsets
*   **Nenhum global ou estrutura acessada diretamente.** Função puramente aritmética/stateless.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`).** Apenas instruções aritméticas e lógicas da CPU.

## 6. Tabela de Combinações de Flags (Inferência de Comportamento)
| `flags` (Bits 3210) | Operação Efetiva sobre `magnitude` | Fator Total |
| :--- | :--- | :--- |
| `0000` (0) | `mag / 8` | 0.125x |
| `0001` (1) | `mag / 8 + mag / 4` | 0.375x |
| `0010` (2) | `mag / 8 + mag / 2` | 0.625x |
| `0011` (3) | `mag / 8 + mag / 2 + mag / 4` | 0.875x |
| `0100` (4) | `mag / 8 + mag` | 1.125x |
| `0101` (5) | `mag / 8 + mag + mag / 4` | 1.375x |
| `0110` (6) | `mag / 8 + mag + mag / 2` | 1.625x |
| `0111` (7) | `mag / 8 + mag + mag / 2 + mag / 4` | 1.875x |
| `1xxx` (8+) | **Negativo** do acima | -Fator |

## 7. Pseudocódigo Limpo (C99)

```c
#include <stdint.h>
#include <limits.h>

/**
 * Calcula um offset escalonado com base em flags e satura para 16 bits.
 * 
 * @param flags      Bitmask: 
 *                   Bit 0 (0x01): Adiciona 25% (magnitude >> 2)
 *                   Bit 1 (0x02): Adiciona 50% (magnitude >> 1)
 *                   Bit 2 (0x04): Adiciona 100% (magnitude)
 *                   Bit 3 (0x08): Inverte sinal do resultado final
 * @param baseValue  Valor base (posição inicial, etc.)
 * @param magnitude  Valor de entrada para cálculo dos deltas
 * @return           Resultado clampado em INT16_MIN..INT16_MAX
 */
int16_t CalculateScaledOffset(uint8_t flags, int32_t baseValue, int32_t magnitude)
{
    // 1. Base: 12.5% (1/8)
    int32_t result = magnitude >> 3; 

    // 2. Acumula componentes baseados nas flags (bits 0, 1, 2)
    if (flags & 0x04) result += magnitude;       // +100%
    if (flags & 0x02) result += magnitude >> 1;  // +50%
    if (flags & 0x01) result += magnitude >> 2;  // +25%

    // 3. Inversão de sinal (bit 3)
    if (flags & 0x08) result = -result;

    // 4. Aplica base
    result += baseValue;

    // 5. Saturação para Short (16-bit signed) - Branchless Clamping
    // Limites: -32768 (0x8000) a 32767 (0x7FFF)
    if ((int16_t)result != result) { // Overflow check
        // Se result > 32767 -> 32767
        // Se result < -32768 -> -32768
        // Lógica original: ((-0x8001 < result) - 1 & 0xffff0001) + 0x7fff
        if (result > INT16_MAX) return INT16_MAX;
        return INT16_MIN;
    }

    return (int16_t)result;
}
```

## 8. Observações Finais
*   **Otimização:** O compilador original gerou uma saturação *branchless* inteligente usando aritmética de ponteiros/inteiros (`0xffff0001`, `0x7fff`). O pseudocódigo acima usa `if` para legibilidade, mas a semântica é idêntica.
*   **Uso Comum (Inferência):** Típico de engines Blitz3D para **cálculo de velocidade/aceleração**, **interpolação de animação** ou **offsets de vértice/partícula** onde o resultado deve caber em um `short` (ex: formato de arquivo, buffer de vértice 16-bit, rede).
*   **Precisão:** Uso de shifts (`>>`) implica aritmética inteira com truncamento (arredondamento para zero para positivos, para menos infinito para negativos em C padrão, mas `SAR` em x86 é aritmético).