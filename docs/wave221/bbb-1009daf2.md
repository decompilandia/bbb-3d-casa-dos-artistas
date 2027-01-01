# Relatório de Análise: `FUN_1009daf2`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1009DAF2`
*   **Nome Provável:** `CalcularValorEscaladoPorIndice` (inferência)
*   **Protótipo:** `uint __cdecl FUN_1009daf2(int indice, uint divisor)`

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Índice usado para acessar uma tabela de inteiros global (provavelmente um ID de entidade, jogador, item ou nível). |
| `param_2` | `uint` | Divisor usado na normalização/escalonamento do resultado (deve ser > 0 para evitar divisão por zero). |

## 3. Globais e Estruturas (Offsets)
| Endereço / Símbolo | Offset Base | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100ef5e8` | `0x100EF5E8` | `int[]` | **Tabela Global de Valores Base**. Array de inteiros de 32 bits. O índice `param_1` seleciona um elemento. (inferência: tabela de stats, cooldowns, pesos ou constantes de configuração). |
| `0x20AB` | Imediato | `int` | **Constante Multiplicadora (8363 decimal)**. Fator de escala fixo aplicado ao valor base lido da tabela. |

## 4. Passo a Passo (Lógica da Função)
1.  **Cálculo do Endereço:** Calcula o endereço do elemento alvo na tabela global: `Endereço = &DAT_100ef5e8 + (param_1 * 4)`. (Multiplicação por 4 indica array de `int` de 32 bits).
2.  **Leitura do Valor Base:** Dereferencia o ponteiro calculado para obter `valor_base = *(int*)Endereço`.
3.  **Escala (Multiplicação):** Multiplica `valor_base` pela constante `0x20AB` (8363). Promove para precisão de 64 bits implicitamente (via `imul`/`edx:eax` ou extensão de sinal) para evitar overflow de 32 bits intermediário.
4.  **Normalização (Divisão):** Divide o produto resultante (64 bits) por `param_2`.
5.  **Retorno:** Retorna o quociente da divisão como `uint` (32 bits).

## 5. Chamadas Importantes / Instruções Chave
*   **`IMUL` (Multiplicação Signed 64-bit):** Essencial para lidar com o produto `valor_base * 8363` sem estourar 32 bits antes da divisão.
*   **`IDIV` (Divisão Signed 64-bit / 32-bit):** Divide o registrador par `EDX:EAX` (resultado de 64 bits) por `param_2`.
*   **Acesso à Memória Global:** Leitura direta em `DAT_100ef5e8` (segmento `.data` ou `.bss`).

## 6. Pseudocódigo Limpo

```c
// Tabela global de inteiros (Endereço: 0x100EF5E8)
// Tamanho desconhecido; acesso via índice * 4.
extern int g_TabelaValoresBase[]; // DAT_100ef5e8

// Constante de escala fixa (0x20AB = 8363)
#define CONSTANTE_ESCALA 8363

/**
 * Recupera um valor da tabela global, aplica um fator de escala fixo (8363)
 * e normaliza pelo divisor fornecido.
 *
 * @param indice     Índice na tabela g_TabelaValoresBase.
 * @param divisor    Valor para normalização final (não deve ser zero).
 * @return           Resultado de (g_TabelaValoresBase[indice] * 8363) / divisor.
 *                   Retorno indefinido se divisor == 0 (exceção de hardware).
 */
uint CalcularValorEscaladoPorIndice(int indice, uint divisor)
{
    // 1. Acesso indexado à tabela global (offset 0x100EF5E8 + indice * 4)
    int valor_base = g_TabelaValoresBase[indice];

    // 2. Multiplicação com precisão estendida (64 bits) para evitar overflow
    //    Equivalente a: (int64)valor_base * CONSTANTE_ESCALA
    long long produto_64bits = (long long)valor_base * CONSTANTE_ESCALA;

    // 3. Divisão assinada de 64 bits por 32 bits
    //    Resultado truncado para 32 bits (uint) no retorno
    return (uint)(produto_64bits / divisor);
}
```

## 7. Observações e Inferências
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra/x86), parâmetros na pilha, retorno em `EAX`.
*   **Semântica Matemática:** A função implementa uma **proporção cruzada** ou **regra de três** em ponto fixo: `Resultado = (ValorBase * NumeradorFixo) / DenominadorVariavel`.
*   **Constante `0x20AB` (8363):** Valor primo. Comum em geração de números pseudo-aleatórios (LCG), hashing, ou ponto fixo representando uma fração específica (ex: `8363/65536 ≈ 0.1276`). (inferência).
*   **Segurança:** **Não há verificação de divisão por zero**. Se `param_2 == 0`, a instrução `IDIV` gerará exceção `INT 0` (Divide Error / #DE), crashando o jogo.
*   **Signed vs Unsigned:** O código usa instruções assinadas (`IMUL`, `IDIV`, `MOV` com extensão de sinal `CDQ` implícita). O cast final para `uint` no retorno sugere que o resultado esperado é positivo, mas a matemática intermediária trata valores negativos corretamente se `valor_base` for negativo.