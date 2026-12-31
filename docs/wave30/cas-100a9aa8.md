# Relatório de decompilação — `FUN_100a9aa8`

## Nome provável (inferência)

`ExtFloat_Mul` — multiplicação **in-place** de número em formato estendido de 12 bytes (`*param_1 = *param_1 * *param_2`).

## Assinatura provável (inferência)

```c
void ExtFloat_Mul(int *dest, int *src);
```

- `dest`: ponteiro para o acumulador/destino, sobrescrito com o produto.
- `src`: ponteiro para o multiplicador.
- Retorno: `void`.

## Formato de dados inferido

Estrutura de 12 bytes (`3 int`), usada por ambos os parâmetros:

| Offset | Tamanho | Campo |
|---:|---:|---|
| `+0..+9` | 10 bytes | mantissa |
| `+10` | 2 bytes (`ushort`) | expoente de 15 bits + sinal no bit 15 (`0x8000`) |

O decompilador reutiliza a variável `param_1` como registrador temporário para o expoente; o ponteiro original é preservado em `piVar4`.

## Visão geral

A função multiplica dois valores em formato estendido. Ela extrai expoentes e sinal, trata casos especiais (zero, denormal, overflow/underflow), multiplica as mantissas em precisão estendida usando um acumulador local de 12 bytes, normaliza, arredonda e grava o resultado em `*param_1`.

## Passo a passo

1. Salva `param_1` em `piVar4` e `param_2` em `piVar5`.
2. Zera o acumulador local de 12 bytes (`local_28` até `bStack_1d`).
3. Lê os expoentes:
   - `uVar6 = param_1[+10] & 0x7fff`
   - `uVar8 = param_2[+10] & 0x7fff`
4. Calcula o sinal do resultado:
   - `uVar9 = (param_2[+10] ^ param_1[+10]) & 0x8000`
5. Soma os expoentes:
   - `uVar3 = uVar8 + uVar6`
6. Se ambos os expoentes forem válidos (`< 0x7fff`) e a soma for `< 0xbffe`:
   - Se `uVar3 < 0x3fc0`, resultado é zero.
   - Aplica ajustes para entradas denormais:
     - se o expoente de uma entrada for zero mas sua mantissa não for zero, incrementa a soma de expoentes;
     - se o outro operando for zero, resultado é zero.
   - Multiplica as mantissas:
     - loops sobre 5 palavras de 16 bits de cada operando;
     - acumula no buffer local de 12 bytes via `FUN_100a9907`.
   - Define expoente inicial:
     - `exp = uVar3 + 0xc002`
   - Normaliza:
     - se `exp >= 1`: desloca a mantissa para a esquerda até o bit mais significativo ficar setado ou `exp` chegar a 0, decrementando `exp` a cada deslocamento;
     - se `exp < 1`: desloca a mantissa para a direita, tornando o resultado denormal, e registra bits perdidos para arredondamento.
   - Arredonda a mantissa de 96 bits:
     - se a parte descartada for maior que metade, ou no caso de empate tratado pela condição, incrementa a mantissa com propagação de carry.
   - Se `exp > 0x7ffe`, resultado vira infinito com sinal.
   - Grava mantissa e `exp | sinal` em `*param_1`.
7. Caso contrário (expoente inválido/overflow):
   - zera a mantissa;
   - grava expoente `0x7fff` com o sinal calculado.

## Casos especiais

- **Underflow**: se a soma de expoentes for muito pequena, o resultado é zero.
- **Denormal**: entradas com expoente zero e mantissa não zero recebem ajuste de expoente; resultados muito pequenos são deslocados para a direita.
- **Overflow/infinito**: se a soma de expoentes for muito grande ou algum expoente for `0x7fff`, o resultado é infinito com o sinal apropriado.
- **Arredondamento**: ocorre após a normalização, com propagação de carry na mantissa de 96 bits.

## Globais / estruturas / offsets

Não há globais explícitas no trecho; apenas funções auxiliares e a estrutura de 12 bytes dos parâmetros.

| Offset | Campo | Uso |
|---:|---|---|
| `+0..+9` | mantissa de 10 bytes | operando de entrada e resultado |
| `+10` | `ushort` | expoente de 15 bits + sinal |
| local `local_28..bStack_1d` | 12 bytes | acumulador temporário da multiplicação |

## Chamadas importantes

| Função | Uso inferido |
|---|---|
| `FUN_100a9907` | acumula produto `16x16` em palavra de 32 bits e propaga carry |
| `FUN_100a9986` | desloca a mantissa de 96 bits para a esquerda |
| `FUN_100a99b4` | desloca a mantissa de 96 bits para a direita |

## Pseudocódigo limpo (inferência)

```c
void ExtFloat_Mul(ExtFloat *a, const ExtFloat *b)
{
    uint8 mant[12] = {0};

    int expA = a->exp & 0x7FFF;
    int expB = b->exp & 0x7FFF;
    int sign = (a->exp ^ b->exp) & 0x8000;
    int expSum = expA + expB;

    if (expA < 0x7FFF && expB < 0x7FFF && expSum < 0xBFFE) {
        if (expSum < 0x3FC0) {
            a->mant = 0;
            a->exp = 0;
            return;
        }

        /* Ajustes para denormais, conforme código original. */
        if (expA == 0 && mantissaNaoZero(a)) expSum++;
        if (expB == 0 && mantissaZero(b)) {
            a->mant = 0;
            a->exp = 0;
            return;
        }

        /* Multiplicação das mantissas em precisão estendida. */
        for (int i = 0; i < 5; i++) {
            for (int j = 0; j < 5; j++) {
                /* accumulate word products into mant[0..11] */
            }
        }

        int exp = expSum + 0xC002;

        /* Normalização para a esquerda. */
        if (exp >= 1) {
            while (exp > 0 && !(mant[11] & 0x80)) {
                shift_left_96(mant);
                exp--;
            }
            if (exp < 1)
                goto denormalize;
        } else {
        denormalize:
            {
                int sh = -exp;
                exp += sh;
                for (int k = 0; k < sh; k++) {
                    if (mant[0] & 1) sticky = 1;
                    shift_right_96(mant);
                }
                if (sticky) mant[0] |= 1;
            }
        }

        /* Arredondamento para o mais próximo. */
        if (round_condition(mant)) {
            increment_96(mant); /* com propagação de carry */
        }

        if (exp > 0x7FFE) {
            a->mant = 0;
            a->exp = sign | 0x7FFF;
            return;
        }

        a->mant = mant[0..9];
        a->exp = (uint16_t)(exp | sign);
    } else {
        a->mant = 0;
        a->exp = sign | 0x7FFF;
    }
}
```