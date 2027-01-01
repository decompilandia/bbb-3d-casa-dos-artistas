# Relatório de Análise: `FUN_100d1db7`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100d1db7`
*   **Assinatura:** `int FUN_100d1db7(int param_1, undefined4 param_2)`
*   **Nome Provável:** `FindFirstNonMatchingIndex` / `ScanRangeForMismatch` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (padrão x86 32-bit, registradores `EAX`, `ECX`, `EDX` usados para retorno/scratch).

## 2. Parâmetros
| Nome | Tipo | Descrição (inferência) |
| :--- | :--- | :--- |
| `param_1` | `int` | **Índice inicial / Ponteiro base** (modificado durante o loop, retorna o índice onde a falha ocorreu ou 0). |
| `param_2` | `undefined4` | **Contexto / Handle / Limite superior** (passado para funções auxiliares para obter limite e comparar). |

## 3. Variáveis Locais
| Variável | Tipo | Uso |
| :--- | :--- | :--- |
| `iVar1` | `int` | Armazena o **limite inferior** (retorno de `FUN_100d1c30(param_2)`). |
| `iVar2` | `int` | Armazena o **limite superior / contador regressivo** (inicializado com `FUN_100d1c30(param_1)`, decrementado no loop). |
| `iVar3` | `int` | Resultado da comparação (`FUN_100d1e01`). `0` = Falha/Diferença encontrada. |

## 4. Chamadas Importantes (Callees)
| Endereço | Nome (Genérico) | Assinatura Inferida | Função Presumida |
| :--- | :--- | :--- | :--- |
| `0x100d1c30` | `GetLimit` / `GetCount` | `int FUN_100d1c30(void* context)` | Obtém um limite (tamanho, contagem, índice max) associado ao contexto/handle passado. |
| `0x100d1e01` | `CompareElements` / `CheckMatch` | `int FUN_100d1e01(int indexBase, void* context, int currentIndex)` | Compara elemento no `currentIndex` (relativo a `indexBase`) contra `context`. Retorna **0 se DIFERENTE** (falha), **não-zero se IGUAL** (sucesso). |

## 5. Estruturas e Globais (Offsets)
*   **Nenhuma estrutura global ou offset de memória direta (`[addr]`, `ds:`, `gs:`) acessada explicitamente neste trecho.**
*   Toda manipulação de estado ocorre via parâmetros e retornos de funções auxiliares.

## 6. Passo a Passo (Lógica do Algoritmo)
1.  **Obter Limite Inferior (`iVar1`):** Chama `FUN_100d1c30(param_2)`. Se retornar `0`, a função encerra imediatamente retornando `param_1` (provavelmente inalterado ou inválido).
2.  **Obter Limite Superior (`iVar2`):** Chama `FUN_100d1c30(param_1)`.
3.  **Loop Regressivo (`while (iVar1 <= iVar2)`):**
    *   Decrementa `iVar2` (`iVar2 = iVar2 - 1`). **Nota:** O decremento ocorre *antes* da verificação do índice atual, sugerindo que `iVar2` inicial aponta para *após* o último elemento válido (estilo `end()` iterator) ou que a lógica verifica `iVar2 - 1`.
    *   Chama `FUN_100d1e01(param_1, param_2, iVar1)` para comparar o elemento no índice `iVar1`.
    *   **Se `iVar3 == 0` (Diferença encontrada):** Retorna `param_1` imediatamente (valor atual do índice base/ponteiro).
    *   Incrementa `param_1` (`param_1 = param_1 + 1`). Avança para o próximo índice base.
    *   Loop continua enquanto `iVar1 <= iVar2`.
4.  **Fim do Loop (Todos correspondem):** Define `param_1 = 0`.
5.  **Retorno:** Retorna `param_1` (índice da primeira falha ou `0` se sucesso total).

## 7. Pseudocódigo Limpo (C-style)

```c
/**
 * Varre um intervalo [lowerBound, upperBound) comparando elementos.
 * Para no primeiro elemento que NÃO corresponde (retorna 0 da comparação).
 * 
 * @param startIndex   Índice base inicial (incrementado a cada iteração).
 * @param context      Handle/contexto usado para obter limites e comparar.
 * @return             Índice base (startIndex original + offset) onde a diferença foi achada,
 *                     ou 0 se todos os elementos no intervalo corresponderem.
 *                     Retorna startIndex original se lowerBound == 0.
 */
int FindFirstMismatch(int startIndex, void* context)
{
    // 1. Obtém limite inferior (início do range válido no 'context')
    int lowerBound = GetLimit(context); // FUN_100d1c30(param_2)
    
    if (lowerBound != 0)
    {
        // 2. Obtém limite superior (fim do range válido no 'startIndex'/'context' base)
        int upperBound = GetLimit((void*)startIndex); // FUN_100d1c30(param_1)
        int currentBase = startIndex;

        // 3. Loop regressivo: verifica de 'lowerBound' até 'upperBound - 1'
        //    O decremento prévio de upperBound sugere range [lowerBound, upperBound)
        while (lowerBound <= upperBound)
        {
            upperBound = upperBound - 1; // Ajusta para índice válido atual
            
            // Compara elemento no índice 'lowerBound' usando 'currentBase' como referência base
            // Retorna 0 se DIFERENTE (Mismatch)
            int matchResult = CompareElements(currentBase, context, lowerBound); // FUN_100d1e01
            
            if (matchResult == 0) 
            {
                // Diferença encontrada: retorna o índice base atual
                return currentBase;
            }

            // Avança base para próxima verificação
            currentBase = currentBase + 1;
        }

        // 4. Loop completou sem diferenças
        currentBase = 0;
    }

    return currentBase; // Retorna 0 (sucesso total) ou startIndex original (se lowerBound==0)
}
```

## 8. Observações e Inferências Críticas
*   **Semântica do Retorno `0`:** Em `FUN_100d1e01`, `0` significa **Falha na correspondência** (Mismatch). Isso inverte a convenção C padrão de `strcmp`/`memcmp` (onde 0 = igual). (inferência baseada no `if (iVar3 == 0) return param_1;`).
*   **Mutação de `param_1`:** A função modifica o parâmetro `param_1` (passado por valor em registrador/pilha) para rastrear o índice base corrente. O retorno final é esse valor mutado.
*   **Lógica do Loop (`upperBound--` no topo):** O padrão `while (low <= high) { high--; ... }` itera sobre índices `[low, high_inicial - 1]`. Se `GetLimit` retorna contagem (`count`), o loop itera `count` vezes. Se retorna índice máximo (`maxIndex`), itera `maxIndex - low + 1` vezes. (inferência).
*   **Relacionamento `param_1` vs `param_2`:** `param_1` parece ser um "cursor" ou "iterador" mutável (índice base de um array/buffer), enquanto `param_2` é um "contexto estático" (outro buffer ou descrição de formato) contra o qual se compara. (inferência).
*   **Blitz3D Context:** Funções em `0x100d1xxx` sugerem módulo de gerenciamento de memória, listas de entidades ou buffers de vértices/malhas. `FUN_100d1c30` provavelmente lê campo `count` ou `size` de uma struct `BBObject`/`BBList`. (inferência contextual).