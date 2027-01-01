## Relatório de Análise: `__frnd`

### 1. Identificação
- **Nome Provável:** `__frnd` (Função intrínseca do CRT MSVC para arredondamento de `double` para `float` estendido/80-bit).
- **Endereço:** Não informado (Função de biblioteca padrão).
- **Convenção de Chamada:** `cdecl` (Padrão CRT x86).
- **Origem:** Biblioteca de Runtime C (Visual Studio 2008-2019 Release).

### 2. Assinatura e Parâmetros
```c
long double __frnd(double param_1);
```
| Parâmetro | Tipo | Convenção (x86) | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `double` | Pilha (`[esp+4]`) | Valor de ponto flutuante de precisão dupla a ser arredondado. |

**Retorno:** `long double` (80-bit `float10` no registrador `ST(0)` da FPU) contendo o valor arredondado para o inteiro mais próximo.

### 3. Análise Passo a Passo
1.  **Entrada:** Recebe `param_1` (`double`) na pilha.
2.  **Operação:** Executa a instrução de arredondamento da FPU (`FRNDINT` ou similar via intrínseco `ROUND`).
    *   *Nota:* O arredondamento segue o modo de arredondamento atual da FPU (padrão: "arredondar para o mais próximo, empates para par").
3.  **Conversão/Retorno:** O resultado permanece no topo da pilha da FPU (`ST(0)`) como `long double` (80 bits) e a função retorna.

### 4. Globais, Estruturas e Offsets
- **Nenhum.** Função puramente matemática, sem acesso a estado global do jogo, estruturas (`TYPEINFO`, `BBObject`, etc.) ou variáveis estáticas.

### 5. Chamadas Importantes (Call Graph)
- **Intrínseco/Instrução:** `ROUND` (Mapeia para `FRNDINT` na FPU x87).
- **Dependências:** Nenhuma chamada de função externa (é uma *leaf function*).

### 6. Pseudocódigo Limpo
```c
// Implementação direta do comportamento observado
long double __frnd(double value) {
    // Arredonda 'value' para o inteiro mais próximo usando o modo de arredondamento atual da FPU.
    // Retorna como long double (80-bit) em ST(0).
    return (long double)round_to_nearest_integer(value); // (inferência: mapeamento do intrínseco ROUND)
}
```

### 7. Observações e Inferências
- **Classificação:** Função de suporte do compilador (Compiler Helper), não lógica de jogo.
- **Uso Comum:** Gerada automaticamente pelo MSVC quando código C/C++ faz cast de `double` para `long double` após arredondamento, ou em operações de `lrint`/`llrint` em arquitetura x87.
- **Precisão:** Retorna `float10` (`long double` 80 bits) mantendo a precisão estendida da FPU x87, diferentemente de `_frnd` (que retorna `float` 32 bits) ou `__frnd` em contextos SSE2 (não aplicável aqui, dado o tipo de retorno `float10`).
- **Modo de Arredondamento:** Dependente do *Control Word* da FPU (`_controlfp` / `fldcw`). O jogo Blitz3D pode alterar este modo (ex: `FRNDINT` vs truncamento). (inferência).