# Relatório de Função Decompilada

## Nome provável
`__alldiv` — rotina de divisão de inteiros com sinal de 64 bits (helper do runtime MSVC/Visual Studio). (inferência: nome já presente no símbodo decompilado; comportamento confirma divisão 64-bit signed.)

## Parâmetros
- `param_1` (uint): parte baixa do dividendo (64-bit)
- `param_2` (uint): parte alta do dividendo (64-bit, com sinal)
- `param_3` (uint): parte baixa do divisor (64-bit)
- `param_4` (uint): parte alta do divisor (64-bit, com sinal)

Retorno: `undefined8` — quociente de 64 bits com sinal (`CONCAT44(uVar3, iVar4)`).

## Passo a passo
1. Determina o sinal do dividendo (`param_2 < 0`) e, se negativo, nega o dividendo de 64 bits.
2. Determina o sinal do divisor (`param_4 < 0`); se negativo, nega o divisor e incrementa contador de sinal (`cVar11`).
3. Se o divisor couber em 32 bits (`param_4 == 0`): divide diretamente usando aritmética 64-bit, calculando quociente e resto.
4. Caso contrário (divisor de 64 bits): normaliza divisor e dividendo por deslocamento à direita até o divisor caber em 32 bits, executa divisão aproximada, corrige por subtração do divisor se houver overflow/erro de arredondamento.
5. Aplica o sinal final: se exatamente um dos operandos era negativo (`cVar11 == 1`), nega o quociente.
6. Retorna o quociente de 64 bits.

## Globais / estruturas (offsets)
Nenhuma global ou estrutura específica do jogo identificada. Função é leaf do runtime C (sem acesso a estado do jogo). (inferência)

## Chamadas importantes
Nenhuma chamada externa. Função autocontida (helper de biblioteca).

## Pseudocódigo limpo

```c
// Divisão de inteiros com sinal de 64 bits: (param_2:param_1) / (param_4:param_3)
int64_t __alldiv(uint32_t lo_dividend, int32_t hi_dividend,
                  uint32_t lo_divisor,  int32_t hi_divisor)
{
    int sign = 0;

    // normaliza sinal do dividendo
    if (hi_dividend < 0) {
        sign ^= 1;
        // nega 64-bit
        lo_dividend = -lo_dividend;
        hi_dividend = -(hi_dividend != 0) - hi_dividend; // carry
    }
    // normaliza sinal do divisor
    if (hi_divisor < 0) {
        sign ^= 1;
        lo_divisor = -lo_divisor;
        hi_divisor = -(lo_divisor != 0) - hi_divisor;
    }

    uint32_t q_lo, q_hi;

    if (hi_divisor == 0) {
        // divisor cabe em 32 bits
        q_hi = hi_dividend / lo_divisor;
        q_lo = (uint32_t)(((uint64_t)(hi_dividend % lo_divisor) << 32 | lo_dividend) / lo_divisor);
    } else {
        // normalização por shift
        uint32_t d_lo = lo_divisor, d_hi = hi_divisor;
        uint32_t n_lo = lo_dividend, n_hi = hi_dividend;
        while (d_hi != 0) {
            uint32_t carry_d = d_hi & 1;
            d_hi >>= 1;
            d_lo = (d_lo >> 1) | (carry_d << 31);
            uint32_t carry_n = n_hi & 1;
            n_hi >>= 1;
            n_lo = (n_lo >> 1) | (carry_n << 31);
        }
        uint64_t q = ((uint64_t)n_hi << 32 | n_lo) / d_lo;
        q_lo = (uint32_t)q;
        // correção
        uint64_t prod = (uint64_t)lo_divisor * q_lo;
        uint32_t prod_hi = (uint32_t)(prod >> 32);
        uint32_t sum_hi = prod_hi + q_lo * hi_divisor;
        if (carry(prod_hi, q_lo * hi_divisor) || hi_dividend < sum_hi ||
            (hi_dividend == sum_hi && lo_dividend < (uint32_t)prod)) {
            q_lo--;
        }
        q_hi = 0;
    }

    if (sign) {
        // nega quociente 64-bit
        q_lo = -q_lo;
        q_hi = -(q_lo != 0) - q_hi;
    }

    return ((int64_t)q_hi << 32) | q_lo;
}
```

> Nota: pseudocódigo reconstruído a partir do decompilado; detalhes de carry/overflow são inferências da lógica original. (inferência)