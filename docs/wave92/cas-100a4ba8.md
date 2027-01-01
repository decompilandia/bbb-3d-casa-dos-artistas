# Relatório de `FUN_100a4ba8`

## Nome provável
Conversão de `double` IEEE-754 de 64 bits para float estendido x87 de 80 bits — `DoubleToExtended80` (inferência; símbodo original não disponível).

## Assinatura
`void FUN_100a4ba8(uint *dest, uint *src)`  
(`dest`/`src` são inferências de papel dos parâmetros.)

## Parâmetros
- `param_1` / `dest`: ponteiro para destino de 10 bytes, organizado como mantissa de 64 bits + campo de sinal/expoente de 16 bits.
- `param_2` / `src`: ponteiro para `double` de 8 bytes em formato IEEE-754.

## Passo a passo
1. Lê `uVar1` como `ushort` no offset `src + 6`, obtendo sinal, expoente e parte alta da mantissa.
2. Extrai o expoente de 11 bits: `uVar3 = (uVar1 & 0x7ff0) >> 4`.
3. Lê a parte baixa da mantissa: `uVar2 = src[0]`.
4. Inicializa `local_8 = 0x80000000`, representando o bit implícito 1 para caso normal.
5. Se `uVar3 == 0`:
   - Se mantissa total for zero, escreve zero em `dest` e retorna.
   - Caso contrário, trata como denormal: `iVar4 = 0x3c01` e `local_8 = 0`.
6. Se `uVar3 == 0x7ff`, trata como Inf/NaN: `iVar4 = 0x7fff`.
7. Caso normal: `iVar4 = uVar3 + 0x3c00`.
8. Monta a mantissa de 64 bits deslocada 11 posições:
   - bits altos em `local_8`;
   - bits baixos em `*dest`.
9. Normaliza enquanto o bit 63 da mantissa for 0, deslocando à esquerda e decrementando o expoente.
10. Escreve sinal original (`uVar1 & 0x8000`) combinado com o expoente final em `dest + 2` como `ushort`.

## Globais / estruturas
Nenhuma global aparente. Layouts inferidos:

Fonte `double` (`src`):
- offset `0`: `uint` — mantissa bits 0..31
- offset `4`: `uint` — bits 32..63 (20 bits de mantissa + 11 de expoente + 1 de sinal)
- offset `6`: `ushort` — bits 48..63 (sinal + expoente + 4 bits de mantissa)

Destino float estendido (`dest`):
- offset `0`: `uint` — mantissa bits 0..31
- offset `4`: `uint` — mantissa bits 32..63
- offset `8`: `ushort` — sinal e expoente (`dest + 2` como `uint *`)

## Chamadas importantes
Nenhuma chamada de função. A rotina usa apenas operações bit a bit, deslocamentos e normalização.

## Pseudocódigo limpo

```c
void DoubleToExtended80(uint *dst, const uint *src)
{
    uint lo = src[0];
    uint hi = src[1];
    ushort se = *(const ushort *)((const char *)src + 6);

    uint exp = (se & 0x7ff0) >> 4;
    uint mant_hi;
    int dst_exp;
    uint implicit_bit = 0x80000000u;

    if (exp == 0) {
        if (((hi & 0xfffff) == 0) && (lo == 0)) {
            dst[1] = 0;
            dst[0] = 0;
            *(ushort *)(dst + 2) = 0;
            return;
        }
        dst_exp = 0x3c01;
        implicit_bit = 0;
    } else if (exp == 0x7ff) {
        dst_exp = 0x7fff;
    } else {
        dst_exp = exp + 0x3c00;
    }

    mant_hi = (lo >> 21) | ((hi & 0xfffff) << 11) | implicit_bit;
    dst[1] = mant_hi;
    dst[0] = lo << 11;

    while ((mant_hi & 0x80000000u) == 0) {
        mant_hi = (dst[0] >> 31) | (mant_hi << 1);
        dst[0] <<= 1;
        dst[1] = mant_hi;
        dst_exp--;
    }

    *(ushort *)(dst + 2) = (se & 0x8000) | (ushort)dst_exp;
}
```