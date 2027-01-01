# Relatório de Análise: `__frnd`

## 1. Nome Provável
**`__frnd`** (Função de biblioteca intrínseca do MSVC: *Float Round* / Arredondamento de Ponto Flutuante)

## 2. Parâmetros
| Registrador/Stack | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (Stack/ST0) | `double` | `value` | Valor de ponto flutuante de precisão dupla a ser arredondado. |

## 3. Retorno
| Registrador | Tipo | Descrição |
| :--- | :--- | :--- |
| `ST0` | `float10` (`long double`, 80-bit) | Resultado do arredondamento para o inteiro mais próximo, representado em precisão estendida x87. |

## 4. Passo a Passo (Análise Lógica)
1.  **Entrada:** Recebe um valor `double` (64 bits) na pilha de ponto flutuante x87 (provavelmente `ST0` após carga) ou na pilha de memória.
2.  **Operação:** Invoca a instrução de arredondamento nativa do coprocessador x87 (`FRNDINT`) ou a rotina de runtime `ROUND` (conforme assinatura do Ghidra).
    *   *Nota:* O modo de arredondamento segue o **Control Word** do FPU (padrão: *Round to Nearest, ties to Even* / Arredondar para o mais próximo, empates para par).
3.  **Conversão/Normalização:** O resultado (inteiro em formato float80) permanece no topo da pilha FPU (`ST0`).
4.  **Saída:** Retorna `float10` (precisão estendida 80 bits) em `ST0`.

## 5. Globais / Estruturas (Offsets)
**Nenhum.** Função *leaf* (sem chamadas externas a dados globais), puramente computacional sobre registradores FPU.
*   Dependência implícita: **FPU Control Word (CW)** — bits `RC` (Rounding Control) definem o comportamento de empate (offsets `0x0` e `0x1` do CW).

## 6. Chamadas Importantes
| Instrução / Intrínseco | Descrição |
| :--- | :--- |
| `FRNDINT` (x87) / `_frnd` / `ROUND` | Instrução de hardware ou wrapper da CRT que arredonda `ST0` para inteiro em `ST0`. |
| *(Nenhuma chamada de função externa `CALL`)* | Implementada *inline* ou via instrução única de máquina. |

## 7. Pseudocódigo Limpo (C Anotado)

```c
/* 
 * Função intrínseca do MSVC (Visual Studio 2008-2019).
 * Arredonda 'value' para o inteiro mais próximo usando o modo de arredondamento atual do FPU (x87).
 * Retorna long double (float10 / 80-bit) para preservar precisão estendida no registrador ST0.
 */
long double __frnd(double value) 
{
    // (inferência) Carrega 'value' para ST0 se passado via stack (conv. cdecl)
    // (inferência) Executa FRNDINT: ST0 = RoundToIntegral(ST0)
    // (inferência) Resultado permanece em ST0 (float10/long double)
    
    return (long double)ROUND(value); // Mapeamento Ghidra: ROUND -> FRNDINT
}
```

## 8. Observações Técnicas (Inferências)
*   **Convenção de Chamada:** `__cdecl` padrão para variádicas/libc, mas argumentos float em x86 32-bit MSVC costumam ser passados na pilha e carregados para `ST0` pelo *caller* ou *callee* prólogo. O Ghidra mostra `param_1` como `double`.
*   **Precisão:** Retorno `float10` (`long double`) é característico do backend x87 do MSVC para manter o resultado no registrador `ST0` sem *store/reload* para memória (64-bit), evitando perda de precisão ou penalidade de performance.
*   **Comportamento de Empate:** Diferente de `round()` do C99 (afasta de zero), `__frnd` / `FRNDINT` usa **Banker's Rounding** (par mais próximo) se o CW estiver no padrão (`RC=00b`).
*   **Uso no Jogo (Blitz3D):** Provavelmente usado internamente pelo runtime Blitz3D para conversão `Float -> Int` rápida em lógica de gameplay, renderização ou física (ex: `Int(Float#)` ou arredondamento de coordenadas).