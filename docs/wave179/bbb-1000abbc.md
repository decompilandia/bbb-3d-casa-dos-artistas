## Relatório de Análise: `FUN_1000abbc`

### 1. Informações Gerais
*   **Endereço:** `0x1000ABBC`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, argumentos na pilha, retorno em `ST(0)` para `float10`/long double).
*   **Nome Provável:** `CalculateScaledValue` / `ApplyGlobalScale` (inferência)
*   **Tipo de Retorno:** `float10` (long double / 80-bit float)

### 2. Parâmetros
| Registro/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `undefined4` | `param_1` | Argumento 1 passado para `FUN_1000a688`. |
| `[esp+8]` | `undefined4` | `param_2` | Argumento 2 passado para `FUN_1000a688`. |
| `[esp+C]` | `undefined4` | `param_3` | Argumento 3 passado para `FUN_1000a688`. |

> **Nota:** Os tipos `undefined4` indicam inteiros de 32 bits ou ponteiros genéricos. A função chamada (`FUN_1000a688`) retorna `float10`.

### 3. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100FA90C` | `_DAT_100fa90c` | `float` / `double` | **Fator de escala global** (Global Scale Factor). Multiplicado pelo resultado da sub-rotina. |

### 4. Chamadas Importantes
| Endereço | Função | Descrição |
| :--- | :--- | :--- |
| `0x1000A688` | `FUN_1000a688` | Sub-rotina de cálculo base. Recebe os 3 parâmetros de entrada e retorna um valor de ponto flutuante estendido (`float10`). |

### 5. Passo a Passo (Análise Lógica)
1.  **Chamada Interna:** Invoca `FUN_1000a688(param_1, param_2, param_3)`.
2.  **Conversão/Retorno:** O resultado da chamada (em `ST(0)`) é tratado como `float10` (`fVar1`).
3.  **Escala Global:** Carrega o valor da variável global `_DAT_100fa90c` (endereço `0x100FA90C`) e converte para `float10`.
4.  **Multiplicação:** Multiplica `fVar1` pelo fator de escala global.
5.  **Retorno:** Deixa o produto final no topo da pilha de registradores FPU (`ST(0)`) e retorna.

### 6. Pseudocódigo Limpo

```c
// Endereço: 0x1000ABBC
// Convenção: cdecl
// Retorno: long double (float10 / 80-bit)

long double CalculateScaledValue(void* param_1, void* param_2, void* param_3)
{
    // 1. Calcula valor base usando sub-rotina interna
    long double baseValue = FUN_1000a688(param_1, param_2, param_3);

    // 2. Aplica fator de escala global (inferência: _DAT_100fa90c é float/double global)
    //    O cast para long double garante precisão estendida na multiplicação.
    long double scaleFactor = (long double)Global_Scale_Factor; // 0x100FA90C

    // 3. Retorna valor escalado
    return baseValue * scaleFactor;
}

// Definição da Global (Offset conhecido)
/*
    Address: 0x100FA90C
    Type: float or double
    Name: Global_Scale_Factor (inferência)
*/
```