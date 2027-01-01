# Relatório de Análise: `FUN_100f7b6b`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100f7b6b`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, pilha limpa pelo chamador)
*   **Nome Provável:** `CalculateInterpolatedAngle` / `InterpolarAnguloCurto` (inferência)
*   **Retorno:** `int` (Ângulo resultante em formato fixo 16-bit / 0-32767)

```c
int CalculateInterpolatedAngle(int startAngle, int endAngle, uint currentTick, uint targetTick, int currentValue);
```

## 2. Parâmetros
| Ordem | Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| 1 | `startAngle` | `int` | Ângulo inicial (valor bruto, mas apenas 15 bits inferiores usados). |
| 2 | `endAngle` | `int` | Ângulo final (valor bruto, mas apenas 15 bits inferiores usados). |
| 3 | `currentTick` | `uint` | Tempo/Frame atual (máscara `0x7FFF` aplicada). |
| 4 | `targetTick` | `uint` | Tempo/Frame alvo (máscara `0x7FFF` aplicada). |
| 5 | `currentValue` | `int` | Valor atual da interpolação (ex: posição, frame de animação). |

## 3. Análise Passo a Passo
1.  **Normalização de Ângulos (Máscara `0x7FFF`):**
    *   Aplica `& 0x7FFF` (32767) a `param_3` (`currentTick`) e `param_4` (`targetTick`).
    *   *Nota:* Embora os parâmetros se chamem `param_3`/`param_4`, a lógica trata-os como ângulos de origem/destino devido à chamada para `FUN_100f84ce` e à adição final. **Correção:** Olhando a assinatura `FUN_100f84ce(iVar2)` onde `iVar2` é a diferença entre `param_4` e `param_3` mascarados, e o retorno soma `(param_3 & 0x7fff)`, fica claro que **`param_3` é o Ângulo Inicial** e **`param_4` é o Ângulo Final**. `param_1`/`param_2`/`param_5` são o range de interpolação (valor inicial, valor final, valor corrente).
2.  **Cálculo da Diferença Angular Bruta (`iVar2`):**
    *   `iVar2 = (targetAngle & 0x7FFF) - (startAngle & 0x7FFF)`.
    *   Representa a diferença sinalizada no espaço linear 0-32767.
3.  **Cálculo do Caminho Mais Curto (`FUN_100f84ce`):**
    *   Chama `FUN_100f84ce(iVar2)`.
    *   **Função provável:** `NormalizeAngleShortestPath` / `CurtoCaminhoAngular`.
    *   Retorna a diferença angular ajustada para o intervalo `[-16384, +16384]` (representando -180° a +180°), garantindo rotação pela menor distância.
4.  **Interpolação Linear (LERP) do Delta Angular:**
    *   `iVar1 = (shortestDelta * (currentValue - startValue)) / (endValue - startValue)`.
    *   Escala a diferença angular corrigida pelo fator de interpolação `t = (current - start) / (end - start)`.
5.  **Correção de Sinal (Redundância/Proteção):**
    *   `if (iVar2 < 0) iVar1 = -iVar1;`
    *   *Análise:* Se `FUN_100f84ce` já retorna o sinal correto do caminho mais curto, esta inversão baseada no sinal da diferença *linear bruta* (`iVar2`) pode estar incorreta para casos de *wrap-around* (ex: 350° -> 10°). `iVar2` bruto seria negativo grande, mas o caminho mais curto é positivo. **Inferência:** Este `if` parece um *bug* ou lida com caso específico onde `FUN_100f84ce` retorna magnitude absoluta.
6.  **Reconstituição do Ângulo Final:**
    *   `return (startAngle & 0x7FFF) + iVar1;`
    *   Soma o delta interpolado ao ângulo inicial normalizado.

## 4. Globais, Estruturas e Offsets
*   **Nenhum global ou acesso a estrutura identificado** no corpo da função.
*   **Constantes Mágicas:**
    *   `0x7FFF` (32767): Máscara para ângulos de 15 bits (formato Blitz3D/BBB3D para graus * 32768/360 ou similar).

## 5. Chamadas Importantes
| Endereço | Nome (inferência) | Descrição |
| :--- | :--- | :--- |
| `FUN_100f84ce` | `NormalizeAngleDelta` / `CurtoCaminhoAngular` | Recebe diferença bruta (`int`), retorna diferença normalizada para menor caminho (`int` range ~ -16384 a 16384). |

## 6. Pseudocódigo Limpo (C)

```c
// Inferência: Formato de ângulo fixo 15-bit (0 a 32767) representando 0 a 360 graus.
// Inferência: FUN_100f84ce normaliza delta para [-16384, 16384] (menor arco).

int CalculateInterpolatedAngle(int startAngle, int endAngle, int startValue, int endValue, int currentValue)
{
    // 1. Normaliza ângulos de entrada para 15 bits
    int normStartAngle = startAngle & 0x7FFF;
    int normEndAngle   = endAngle   & 0x7FFF;

    // 2. Calcula diferença bruta (linear)
    int rawDelta = normEndAngle - normStartAngle;

    // 3. Obtém menor diferença angular (wrap-around aware)
    // Ex: 350° -> 10° : rawDelta = -340°, shortestDelta = +20°
    int shortestDelta = NormalizeAngleDelta(rawDelta); // FUN_100f84ce

    // 4. Calcula fator de interpolação t = (current - start) / (end - start)
    // Proteção contra divisão por zero omitida no original (assume endValue != startValue)
    float t = (float)(currentValue - startValue) / (float)(endValue - startValue);
    
    // 5. Interpola o delta angular
    // Original usa aritmética inteira: (delta * num) / den
    int interpolatedDelta = (shortestDelta * (currentValue - startValue)) / (endValue - startValue);

    // 6. [POTENCIAL BUG ORIGINAL] Inversão de sinal baseada no delta BRUTO.
    // Se rawDelta < 0 (ex: 10 -> 350, raw = +340), shortestDelta = -20.
    // O 'if' NÃO inverte (raw > 0). Resultado = -20. Correto.
    // Se rawDelta > 0 (ex: 350 -> 10, raw = -340), shortestDelta = +20.
    // O 'if' INVERTE (raw < 0). Resultado = -20. INCORRETO (deveria ser +20).
    // Inferência: FUN_100f84ce pode retornar magnitude absoluta? Ou o 'if' é bug.
    if (rawDelta < 0) 
    {
        interpolatedDelta = -interpolatedDelta;
    }

    // 7. Retorna ângulo final normalizado
    return normStartAngle + interpolatedDelta;
}

// Assinatura da função auxiliar (inferência)
int NormalizeAngleDelta(int rawDelta); // Em 0x100f84ce
```