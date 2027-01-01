# Relatório de Análise: `__fload`

## 1. Identificação
*   **Nome Original:** `__fload`
*   **Nome Provável:** `__fload` / `_ld12` / `__float12_load` (Rotina interna do CRT MSVC para carregar `long double` de 80 bits a partir de representação inteira de 64 bits).
*   **Origem:** Biblioteca de Runtime C (MSVC 1998/2003/2005/2008).
*   **Convenção de Chamada:** `cdecl` (parâmetros na pilha, retorno em `ST(0)` / `x87`).
*   **Arquitetura:** x86 (32-bit).

## 2. Assinatura e Parâmetros
```c
long double __fload(uint low_part, uint high_part);
```
| Parâmetro | Tipo | Localização (x86) | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `uint` | `[esp+4]` | 32 bits menos significativos (LSB) da mantissa/expoente bruto. |
| `param_2` | `int` | `[esp+8]` | 32 bits mais significativos (MSB). Contém o sinal, expoente (bits 16-31) e topo da mantissa. |

**Retorno:** `float10` (80-bit extended precision) no topo da pilha FPU (`ST(0)`).

## 3. Estruturas e Globais (Offsets)
*   **Nenhuma global ou estrutura de dados complexa acessada.** A função opera puramente sobre registradores inteiros (`EAX`, `EDX`/`ECX`) e registradores FPU.
*   **Layout de Entrada (64 bits brutos):**
    *   Bits 0-31: `param_1` (Low DWORD).
    *   Bits 32-47: `param_2` & 0xFFFF (Low Word do High DWORD -> bits 16-31 do valor de 64 bits).
    *   Bits 48-63: `param_2` >> 16 (High Word do High DWORD -> Sinal + Expoente 11 bits + bits explícitos).

## 4. Análise Passo a Passo
1.  **Extração do Expoente Bruto:** Isola os 16 bits superiores de `param_2` (`param_2._2_2_` = `param_2 >> 16`). Estes contêm Sinal (1 bit) + Expoente (11 bits) + Bit Inteiro Explícito (1 bit) + Padding.
2.  **Verificação de Casos Especiais (NaN/Infinito):**
    *   Máscara `0x7FF0` isola o campo de expoente (11 bits) ignorando o bit inteiro explícito (bit 0 dos 16 bits extraídos) e o sinal.
    *   Se `(expoente_bruto & 0x7FF0) == 0x7FF0` (expoente = `0x7FF` = 2047), trata-se de **Infinito ou NaN** (formato IEEE 754 especial).
3.  **Caminho Casos Especiais (If True):**
    *   Força o padrão de bits para um **Quiet NaN (QNaN) canônico** ou representação específica de infinito do x87.
    *   `param_2._2_2_ | 0x7FFF`: Define todos os 16 bits altos como 1 (Sinal=0/1 preservado? Não, `0x7FFF` zera sinal. **Inferência:** Provavelmente força NaN positivo canônico).
    *   `param_2 << 0xB | param_1 >> 0x15`: Realinha a mantissa para o formato de 64 bits esperado pelo conversor interno (move bits do expoente/mantissa).
    *   Constrói inteiro de 80 bits (`CONCAT28`) e faz *cast* direto para `float10` (reinterpretação de bits).
4.  **Caminho Normal (Else):**
    *   Reconstrói o valor de 64 bits original (`CONCAT26` -> `CONCAT24` + `param_1`).
    *   Converte via `double` (64-bit IEEE) para `float10` (80-bit extended). Isso normaliza subnormais e ajusta o bias do expoente (1023 -> 16383).

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`).**
*   Operações intrínsecas de conversão do compilador (`(double)`, `(float10)`) que geram instruções `FILD`/`FLD`/`FSTP` ou sequências de movimento de registradores x87.

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Representação de 80 bits (long double x87)
typedef long double float10; 

// União para manipulação de bits do long double (80 bits)
typedef union {
    float10 f;
    struct {
        uint64_t mantissa; // 64 bits (bit 63 é o integer bit explícito no x87)
        uint16_t sign_exp; // 1 bit sinal | 15 bits expoente (bias 16383)
    } parts;
    uint8_t bytes[10];
} Float10Raw;

// União para entrada de 64 bits (formato IEEE 754 double raw bits)
typedef union {
    double d;
    uint64_t u64;
    struct {
        uint32_t low;
        uint32_t high;
    } dwords;
} DoubleRaw;

float10 __fload(uint low_dword, int high_dword)
{
    // Extrai campo Sinal+Expoente+IntBit (bits 48-63 da entrada de 64 bits)
    uint16_t sign_exp_raw = (uint16_t)(high_dword >> 16); 

    // Máscara 0x7FF0 = 0111 1111 1111 0000 (Expoente 11 bits + IntBit 1 bit)
    // 0x7FF0 = Expoente todo 1 (2047) + IntBit 0? Não, 0x7FF0 cobre expoente 0x7FF.
    // Se expoente == 0x7FF (2047) -> Inf/NaN IEEE 754 Double.
    if ((sign_exp_raw & 0x7FF0) == 0x7FF0) 
    {
        // --- CAMINHO ESPECIAL: Inf/NaN ---
        // Constrói representação bruta de 80 bits (x87 Extended Precision)
        
        // 1. Sign/Exp Word: Força 0x7FFF (Expoente max 16383 + IntBit 1 + Sinal 0) 
        //    OU preserva sinal original? (sign_exp_raw & 0x8000) | 0x7FFF.
        //    CÓDIGO ORIGINAL: param_2._2_2_ | 0x7fff -> ZERA SINAL, FORÇA EXP MAX + INTBIT.
        uint16_t out_sign_exp = sign_exp_raw | 0x7FFF; // (inferência: Gera +QNaN canônico)

        // 2. Mantissa 64 bits: Realinha bits da entrada double para formato extended.
        //    Entrada Double: [Sign:1][Exp:11][Mantissa:52]
        //    Saída Extended: [Sign:1][Exp:15][IntBit:1][Mantissa:63]
        //    high_dword << 11: Move (Sign+Exp+TopMantissa) para posição correta.
        //    low_dword >> 21:  Traz resto da mantissa.
        //    NOTA: O shift 0xB (11) e 0x15 (21) sugerem alinhamento do bit implícito.
        uint64_t out_mantissa = 
            ((uint64_t)(high_dword & 0xFFFFF) << 11) | // Mantém apenas 20 bits baixos de high_dword (Mantissa top) + shift
            ((uint64_t)low_dword >> 21);                // Pega 11 bits tops de low_dword

        // 3. Reinterpreta bits como float10 (type-punning via union/cast)
        Float10Raw result;
        result.parts.mantissa = out_mantissa;
        result.parts.sign_exp   = out_sign_exp;
        
        return result.f;
    }
    else
    {
        // --- CAMINHO NORMAL: Valores Finitos/Subnormais ---
        // Reconstrói o double IEEE 754 de 64 bits exato da entrada
        DoubleRaw input;
        input.dwords.low  = low_dword;
        input.dwords.high = (uint32_t)high_dword;

        // Converte double (64b) -> long double (80b) via hardware/intrínseco
        // Ajusta bias expoente (1023 -> 16383), adiciona IntBit explícito, normaliza subnormais.
        return (float10)input.d; 
    }
}
```

## 7. Observações Finais
*   **Propósito:** Ponte entre representação inteira bruta (ex: carregada de arquivo/stream/network) e registrador FPU `long double`.
*   **Tratamento NaN/Inf:** O código **não preserva o payload do NaN** nem o sinal do Infinito/NaN original (força `sign_exp | 0x7FFF` -> Sinal=0, Expoente=Max, IntBit=1). Isso sugere uma implementação legada ou simplificada do CRT para `long double` onde NaNs são canonizados. (inferência).
*   **Dependência:** Requer suporte a `long double` de 80 bits (x87). Não compatível direto com `long double` de 128 bits (quad precision) ou 64 bits (double-double/ARM64).