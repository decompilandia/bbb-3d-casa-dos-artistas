# Relatório de Análise: `FUN_1007e9dc`

## 1. Informações Gerais
*   **Endereço:** `0x1007e9dc`
*   **Convenção de Chamada:** `__thiscall` (indica método de classe C++, `param_1` é `this`)
*   **Retorno:** `undefined4` (inteiro 32 bits: 0, 1 ou 2)
*   **Nome Provável:** `VerificarTipoNumerico` ou `ClassificarValorDouble` (inferência)
*   **Arquitetura:** x86 (uso de `float10` para FPU de 80 bits)

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `undefined4` (provavelmente `this` ou `int`) | Ponteiro `this` da classe ou contexto (passado para `FUN_100856a6`). |
| Stack `[esp+4]` | `param_2` | `double` | Valor de ponto flutuante a ser analisado/classificado. |

## 3. Globais e Estruturas (Offsets)
| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d2ac8` | `_DAT_100d2ac8` | `double` | **Constante Divisora**. Usada para normalizar/escalar `param_2` antes da verificação de inteiro. (inferência: pode ser `1.0`, `10.0`, `100.0` ou similar dependendo da lógica de ponto fixo do jogo). |

## 4. Chamadas Importantes
| Endereço | Função | Convenção | Argumentos | Retorno | Análise |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0x100856a6` | `FUN_100856a6` | Provavelmente `__cdecl` ou `__stdcall` | `(double param_2, undefined4 param_1, undefined4 param_1)` | `uint` (flags) | **Validador/Classificador de FPU**. Retorna *flags de status* (ex: `_SW_INVALID`, `_SW_OVERFLOW`, etc.). O bit `0x10` (Overflow/Underflow?) e `0x80` (Invalid Operation/Stack Fault?) são verificados. Se `(flags & 0x90) != 0`, a função aborta retornando 0. |

## 5. Passo a Passo (Lógica Reconstruída)
1.  **Validação Inicial (FPU Status):**
    *   Chama `FUN_100856a6(param_2, this, this)`.
    *   Verifica se o retorno tem bits `0x10` ou `0x80` setados (`(uVar1 & 0x90) != 0`).
    *   **Se sim:** Retorna `0` imediatamente (valor inválido, NaN, Inf, Overflow, etc.).

2.  **Verificação de Inteiro (Valor Original):**
    *   Arredonda `param_2` para o inteiro mais próximo via `__frnd` (instrução `frndint`).
    *   Converte o resultado de volta para `double`.
    *   **Se `arredondado == param_2`:** O valor original **já é um inteiro matemático**.
        *   Prossegue para etapa 3.
    *   **Se não:** Retorna `0` (valor tem parte fracionária significativa).

3.  **Normalização e Verificação de Inteiro (Valor Escalado):**
    *   Calcula `valor_normalizado = param_2 / _DAT_100d2ac8`.
    *   Arredonda `valor_normalizado` via `__frnd`.
    *   Compara `arredondado_normalizado == valor_normalizado`.

4.  **Classificação Final:**
    *   **Se IGUAIS (é inteiro após divisão):** Retorna **`2`**.
    *   **Se DIFERENTES (tem parte fracionária após divisão):** Retorna **`1`**.
    *   *Nota: O retorno `0` ocorre se falhar na validação FPU ou se o valor original não for inteiro.*

## 6. Pseudocódigo Limpo (C Style)

```c
// Constante global (Endereço: 0x100D2AC8)
extern double g_DivisorNormalizacao; // _DAT_100d2ac8

// Flags de retorno da FUN_100856a6 (inferência baseada em 0x90)
// 0x10: Overflow/Underflow | 0x80: Invalid Operation / Stack Fault
#define FPU_FLAG_ERRO_CRITICO 0x90 

// Códigos de Retorno (inferência semântica)
#define RET_INVALIDO_OU_FRACIONARIO 0 // Falha validação FPU OU valor original não é inteiro
#define RET_INTEIRO_SIMPLES         1 // Inteiro original, MAS não inteiro após divisão por g_DivisorNormalizacao
#define RET_INTEIRO_MULTIPLO        2 // Inteiro original E inteiro após divisão (múltiplo do divisor)

int __thiscall VerificarTipoNumerico(void* this, double valor)
{
    // 1. Validação de estado da FPU / Valor Especial (NaN, Inf, Denormals grandes, etc.)
    uint flags_fpu = FUN_100856a6(valor, this, this);
    if ((flags_fpu & FPU_FLAG_ERRO_CRITICO) != 0) {
        return RET_INVALIDO_OU_FRACIONARIO; // 0
    }

    // 2. Verifica se 'valor' é um inteiro matemático exato
    // __frnd arredonda para inteiro segundo modo de arredondamento atual (geralmente "nearest even")
    double valor_arredondado = (double)__frnd(valor);
    
    if (valor_arredondado != valor) {
        return RET_INVALIDO_OU_FRACIONARIO; // 0 - Tem parte fracionária
    }

    // 3. Normaliza (divide pela constante global) e verifica se resultado é inteiro
    double valor_normalizado = valor / g_DivisorNormalizacao;
    double norm_arredondado = (double)__frnd(valor_normalizado);

    if (norm_arredondado == valor_normalizado) {
        return RET_INTEIRO_MULTIPLO; // 2 - É múltiplo exato do divisor
    } else {
        return RET_INTEIRO_SIMPLES;  // 1 - É inteiro, mas não múltiplo do divisor
    }
}
```

## 7. Observações Finais
*   **`__frnd`**: Intrínseco para `frndint` (x87). Arredonda `ST(0)` para inteiro conforme *Rounding Control* (RC) do *FPU Control Word* (padrão: *Round to Nearest Even*). **Não** é `floor` nem `ceil` padrão C.
*   **Lógica de Negócio (Inferência):** A função parece distinguir IDs ou índices que são "inteiros puros" (ret 1) de "inteiros alinhados a uma grade/escala" (ret 2), rejeitando não-inteiros ou estados FPU inválidos (ret 0). Comum em sistemas de *tilemap*, *grid* ou *fixed-point* disfarçado de double.
*   **`FUN_100856a6`**: Recebe `this` duas vezes. Pode ser um método `VerificarFPU(this, valor, this)` ou similar que checa exceções pendentes na FPU antes de operar.