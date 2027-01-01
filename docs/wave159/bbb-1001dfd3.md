# Relatório de Análise: `FUN_1001dfd3` (Gerador de Números Aleatórios)

## 1. Identificação
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `RandomFloat` / `Rnd#` / `GetRandomFloat` |
| **Endereço** | `0x1001DFD3` |
| **Convenção de Chamada** | `__cdecl` (sem parâmetros, retorno em `ST(0)`) |
| **Tipo de Retorno** | `float10` (`long double` / 80-bit extended precision) |
| **Arquitetura** | x86 (32-bit) |
| **Engine** | Blitz3D (BBB3D / Casa dos Artistas) |

---

## 2. Parâmetros
**Nenhum parâmetro explícito.** A função opera exclusivamente sobre estado global.

---

## 3. Variáveis Globais / Estruturas (Offsets)

| Endereço | Nome Ghidra | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100FAD10` | `DAT_100fad10` | `int32_t` (ou `uint32_t`) | **Estado interno do gerador (Seed/State)**. Atualizado a cada chamada. |
| `0x100D1534` | `_DAT_100d1534` | `float10` (`long double`) | **Fator de escala (Multiplicador)**. Provavelmente `1.0 / 65536.0` (ou `1.0 / 0x10000`). |
| `0x100D1530` | `_DAT_100d1530` | `float10` (`long double`) | **Deslocamento (Offset/Aditivo)**. Provavelmente `0.0` (para `[0, 1)`) ou `0.5` (para `[-0.5, 0.5)`). |

> **Nota sobre `_`**: O prefixo `_` em `_DAT_100d1534` e `_DAT_100d1530` indica que o Ghidra detectou sobreposição de símbolos menores no mesmo endereço (comum para `long double` de 10 bytes alinhados em 8/16 bytes).

---

## 4. Análise Passo a Passo (Lógica do Algoritmo)

A função implementa um **Linear Congruential Generator (LCG)** de 32 bits seguido de normalização para ponto flutuante.

### Constantes do LCG (Identificadas via engenharia reversa das operações)
O código realiza: `state = (state % 0xADc8) * 0xBC8F - (state / 0xADc8) * 0xD47`.
Esta é a forma otimizada (Schrage's method) de `state = (state * A) % M` para evitar overflow de 32 bits.

| Constante Hex | Decimal | Papel Matemático |
| :--- | :--- | :--- |
| `0xADc8` | **44,488** | `Q = M / A` (Quociente da divisão do Módulo pelo Multiplicador) |
| `0xBC8F` | **48,271** | `A` (Multiplicador do LCG) |
| `0xD47` | **3,399** | `R = M % A` (Resto da divisão do Módulo pelo Multiplicador) |
| `M` (Implícito) | **2.147.483.647** (`0x7FFFFFFF`) | **Módulo** (Primo de Mersenne $2^{31}-1$). Confirmado pela correção `+ 0x7FFFFFFF` se negativo. |

**Passos:**
1.  **Carrega Estado**: Lê `DAT_100fad10` (seed atual).
2.  **Atualização LCG (Método de Schrage)**:
    *   Calcula `hi = state / 44488` (divisão inteira).
    *   Calcula `lo = state % 44488` (resto).
    *   Calcula `test = lo * 48271 - hi * 3399`.
    *   *Equivalente a:* `state = (state * 48271) % 2147483647`.
3.  **Correção de Sinal**: Se `test < 0`, soma `0x7FFFFFFF` (2.147.483.647) para garantir resultado positivo `[1, M-1]`.
4.  **Salva Estado**: Armazena novo valor em `DAT_100fad10`.
5.  **Extração de Bits**: Aplica máscara `& 0xFFFF` (pega os **16 bits menos significativos** do novo estado). Resultado inteiro `[0, 65535]`.
6.  **Conversão para Float**: Converte o inteiro de 16 bits para `float10` (80-bit).
7.  **Normalização**: `resultado = (bits_16 * _DAT_100d1534) + _DAT_100d1530`.
    *   Se `_DAT_100d1534 == 1.0/65536.0` e `_DAT_100d1530 == 0.0`: Retorna `[0.0, 1.0)`.
8.  **Retorno**: Devolve valor em `ST(0)` (registrador topo da FPU x87).

---

## 5. Chamadas Importantes / Dependências
*   **Instruções FPU x87**: `fild` (load int), `fmul` (multiply), `fadd` (add). Nenhuma chamada de biblioteca externa (`libc`, `msvcrt`) detectada — implementação *inline* pura.
*   **Divisão Inteira 32-bit**: Provavelmente usa helper `__allmul` / `__alldiv` ou instruções `div`/`idiv` inline (otimizado pelo compilador Blitz3D).

---

## 6. Pseudocódigo Limpo (C99 / Style)

```c
#include <stdint.h>

// --- Globais (Endereços Originais) ---
// Estado do RNG (Seed)
int32_t g_rng_state        @ 0x100FAD10;  // DAT_100fad10

// Constantes de normalização (provavelmente em .rdata)
long double g_rng_scale    @ 0x100D1534;  // _DAT_100d1534  -> 1.0L / 65536.0L (inferência)
long double g_rng_offset   @ 0x100D1530;  // _DAT_100d1530  -> 0.0L (inferência)

// --- Constantes do LCG (Park-Miller / MINSTD) ---
#define LCG_MODULUS      0x7FFFFFFF  // 2.147.483.647 (2^31 - 1)
#define LCG_MULTIPLIER   0xBC8F      // 48.271
#define LCG_Q            0xADc8      // 44.488  (MODULUS / MULTIPLIER)
#define LCG_R            0xD47       // 3.399   (MODULUS % MULTIPLIER)

/**
 * Gera um número aleatório em ponto flutuante de precisão estendida (80-bit).
 * Implementação: LCG Park-Miller (MINSTD) com método de Schrage + normalização 16-bit.
 * 
 * @return long double valor aleatório (provavelmente intervalo [0.0, 1.0) )
 */
long double RandomFloat(void)
{
    int32_t current_state = g_rng_state;

    // 1. Atualização do Estado via Método de Schrage (evita overflow 32-bit)
    // new_state = (current_state * 48271) % 2147483647
    int32_t hi = current_state / LCG_Q;      // current_state / 44488
    int32_t lo = current_state % LCG_Q;      // current_state % 44488
    
    int32_t next_state = (lo * LCG_MULTIPLIER) - (hi * LCG_R); // lo*48271 - hi*3399

    // 2. Correção do Módulo (garante 1 <= state <= 0x7FFFFFFE)
    if (next_state < 0) {
        next_state += LCG_MODULUS; // + 0x7FFFFFFF
    }

    // 3. Persiste novo estado
    g_rng_state = next_state;

    // 4. Extrai 16 bits menos significativos (0 a 65535)
    uint16_t random_bits_16 = (uint16_t)(next_state & 0xFFFF);

    // 5. Normaliza para Float10 (long double)
    // float_result = (random_bits_16 * scale) + offset
    // Se scale=1/65536 e offset=0 -> intervalo [0.0, 0.99998...]
    long double result = (long double)random_bits_16 * g_rng_scale + g_rng_offset;

    return result;
}
```

---

## 7. Observações Finais & Inferências

1.  **Algoritmo Confirmado**: **Park-Miller MINSTD (LCG)**. É o gerador padrão "mínimo" recomendado por Park & Miller (1988), amplamente usado em engines antigas (Blitz3D, VB6 `Rnd`, Delphi `Random`, glibc antigo `rand`).
2.  **Qualidade**: Baixa qualidade estatística (período ~2 bilhões, falha em testes de serialidade/dimensionalidade), mas extremamente rápido e determinístico — ideal para jogos da época (partículas, IA simples, spawns).
3.  **Precisão de Saída (Inferência)**:
    *   A máscara `& 0xFFFF` limita a entropia de saída a **16 bits** (65.536 valores únicos possíveis).
    *   O estado interno tem 31 bits, mas a saída descarta 15 bits a cada chamada.
    *   `g_rng_scale` quase certamente é `1.0 / 65536.0` (`0x1.0p-16`).
    *   `g_rng_offset` quase certamente é `0.0`.
    *   **Intervalo de retorno**: `[0.0, 1.0)` (inclui 0.0, exclui 1.0).
4.  **Thread Safety**: **Não é thread-safe**. Estado global único (`DAT_100fad10`).
5.  **Determinismo**: Dado um seed inicial conhecido, a sequência é 100% reproduzível (essencial para replays/savegames).
6.  **Otimização Schrage**: O uso de `div`/`mod` por `Q` (44488) em vez de multiplicação direta por `A` (48271) evita a necessidade de aritmética de 64 bits (`int64_t`) na atualização do seed, economizando ciclos de CPU em processadores 32-bit sem multiplicação rápida de 64-bit (ex: 486/Pentium inicial).