# Relatório de Análise: `FUN_100de8f6`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100de8f6`
*   **Nome Original:** `FUN_100de8f6`
*   **Nome Provável:** `CalcularValorEscaladoPorIndice` ou `ObterTempoQuadroEscalado` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão x86 32-bit)
*   **Retorno:** `uint` (Inteiro sem sinal de 32 bits)

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Índice usado para acessar uma tabela de dados globais (provavelmente ID de entidade, animação ou estado). |
| `param_2` | `uint` | Divisor usado para escalar o resultado final (provavelmente FPS alvo, taxa de atualização ou fator de normalização de tempo). |

## 3. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Descrição |
| :--- | :--- | :--- |
| `0x10123a2c` | `DAT_10123a2c` | **Base de Tabela Global** (Array de `int` / 4 bytes por entrada). Contém valores inteiros brutos (contadores, timestamps ou pesos) indexados por `param_1`. |

**Estrutura da Tabela (inferência):**
```c
// Início em 0x10123a2c
int g_TabelaValoresBruto[]; // Tamanho desconhecido, indexado por param_1
```

## 4. Constantes Mágicas
| Valor | Hex | Descrição |
| :--- | :--- | :--- |
| `0x20ab` | `8363` | **Fator de Multiplicação Fixo** (Magic Number). Provavelmente usado para converter unidades (ex: ticks para microssegundos, ponto fixo para float, ou constante de física/tempo específica do engine Blitz3D). |

## 5. Passo a Passo (Lógica da Função)
1.  **Calcula Offset:** Multiplica `param_1` por 4 (tamanho de `int`) e soma à base `0x10123a2c`.
2.  **Carrega Valor:** Dereferencia o ponteiro resultante para obter um `int` (valor bruto da tabela).
3.  **Escala (Multiplicação):** Multiplica o valor bruto pela constante `0x20ab` (8363). A promoção para 64 bits (`long long`) é implícita no assembly (`imul` + `edx:eax`) para evitar overflow de 32 bits intermediário.
4.  **Normaliza (Divisão):** Divide o produto de 64 bits por `param_2`.
5.  **Retorna:** Retorna o quociente da divisão como `uint` (32 bits).

## 6. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada. A função é *leaf* (apenas instruções aritméticas e acesso à memória).

## 7. Pseudocódigo Limpo

```c
// Tabela global em 0x10123a2c (Array de inteiros)
extern int g_TabelaValoresBruto[]; 

/**
 * Recupera um valor da tabela global, aplica um fator de escala fixo (8363)
 * e normaliza pelo divisor fornecido.
 * 
 * @param indice        Índice na tabela g_TabelaValoresBruto.
 * @param divisorNorm   Valor para normalização final (ex: FPS, DeltaTime inverso).
 * @return              Resultado da operação: (Tabela[indice] * 8363) / divisorNorm.
 */
uint CalcularValorEscaladoPorIndice(int indice, uint divisorNorm)
{
    // 1. Acesso à tabela global (offset 0x10123a2c + indice * 4)
    int valorBruto = g_TabelaValoresBruto[indice];

    // 2. Multiplicação por constante mágica (0x20AB = 8363)
    //    Feita em precisão 64 bits (long long) para preservar bits altos antes da divisão.
    long long produto = (long long)valorBruto * 8363LL;

    // 3. Divisão pelo parâmetro de normalização
    //    Retorno truncado para 32 bits (uint).
    return (uint)(produto / divisorNorm);
}
```

## 8. Observações e Inferências
*   **Arquitetura:** x86 32-bit (uso de `EDX:EAX` para resultado de 64 bits da multiplicação `imul` e dividendo da `idiv`).
*   **Segurança:** **Risco de Crash (Divisão por Zero)** se `param_2` for 0. Não há verificação (`test param_2, param_2` / `jz`).
*   **Overflow:** A multiplicação usa `imul` assinado de 32 bits para 64 bits (`edx:eax`), depois `idiv` assinado. O cast final para `uint` sugere que o resultado esperado é positivo, mas a aritmética interna é assinada.
*   **Constante `0x20AB` (8363):** Valor primo. Comum em matemática de ponto fixo ou conversão de unidades de tempo (ex: `1/120 * 1000000 ≈ 8333`, próximo de 8363). (inferência).
*   **Contexto Blitz3D:** Pode estar relacionado a sistema de animação (`GetAnimTime`), física (`EntityPitch/Yaw/Roll` escalados) ou timer interno.