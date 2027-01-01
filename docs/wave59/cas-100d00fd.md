# Relatório de tradução — `FUN_100d00fd`

## Nome provável
`AtualizaEstadoMovimentoOuRotacao` *(inferência)* — função que ajusta um valor de entrada, define um estado direcional (`1`/`2`) e calcula dois inteiros derivados para campos do objeto.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto do jogo *(inferência)*.
- `param_2`: valor float de entrada, provavelmente delta, velocidade ou ângulo *(inferência)*.

## Retorno
- Retorna `1` (constante) em todos os caminhos observados.

## Passo a passo
1. Lê `uVar1 = *(uint *)(PTR_DAT_1011b8c4 + 0x38)`; provavelmente uma taxa base, FPS ou divisor temporal *(inferência)*.
2. Multiplica `param_2` por `*(float *)(param_1 + 0x7c)`, aplicando um fator de escala do objeto.
3. Limita inferiormente `param_2` a `_DAT_10103740` se estiver abaixo desse valor.
4. Compara `param_2` com `_DAT_1010373c`:
   - Se `param_2 <= _DAT_1010373c`, segue para verificação com `_DAT_10100498`.
   - Caso contrário, usa `_DAT_1010373c` como valor base e também verifica `_DAT_10100498`.
5. Se `_DAT_10100498 <= param_2`, vai para o bloco que usa `_DAT_10103738` como valor base; caso contrário, segue para o bloco de clamp com `_DAT_1010372c`.
6. No bloco com `_DAT_10103738`:
   - Se `_DAT_10103738 <= param_2`, vai para o bloco de clamp com `_DAT_1010372c`.
   - Caso contrário, define estado `1` e usa `_DAT_10103738` como magnitude.
7. No bloco de clamp com `_DAT_1010372c`:
   - Se `_DAT_1010372c < param_2`, limita `param_2` a `_DAT_1010372c`.
   - Define `fVar2 = param_2`.
   - Se `_DAT_10100498 <= param_2`, define estado `1`.
   - Caso contrário, cai no estado `2`.
8. Se o fluxo chega ao estado `2`:
   - Define `*(param_1 + 0x90) = 2`.
   - Inverte o sinal de `fVar2` (`fVar2 = -fVar2`).
9. Se o fluxo chega ao estado `1`:
   - Define `*(param_1 + 0x90) = 1`.
10. Chama `FUN_1009a9b0((double)(fVar2 / (float)uVar1), 1.0)`.
11. Converte dois valores da pilha FPU para inteiros com `__ftol()`.
12. Armazena o primeiro inteiro em `*(param_1 + 0x88)` e o segundo em `*(param_1 + 0x8c)`.
13. Retorna `1`.

## Globais / estruturas (offsets)
- `PTR_DAT_1011b8c4 + 0x38`: ponteiro para estrutura global que contém um `uint` usado como divisor/base temporal *(inferência)*.
- `param_1 + 0x7c`: `float`, fator de escala/velocidade do objeto *(inferência)*.
- `param_1 + 0x88`: `int`, resultado calculado 1 *(inferência)*.
- `param_1 + 0x8c`: `int`, resultado calculado 2 *(inferência)*.
- `param_1 + 0x90`: `int`, estado direcional: `1` ou `2` *(inferência)*.
- `_DAT_10103740`: constante float de limite inferior *(inferência)*.
- `_DAT_1010373c`: constante float de limite superior/base *(inferência)*.
- `_DAT_10100498`: constante float de limiar de decisão *(inferência)*.
- `_DAT_1010372c`: constante float de clamp superior alternativo *(inferência)*.
- `_DAT_10103738`: constante float de valor base alternativo *(inferência)*.

## Chamadas importantes
- `FUN_1009a9b0(double, double)`: helper matemático; recebe `fVar2 / uVar1` e `1.0`. Aparentemente deixa dois valores na pilha FPU para conversão posterior *(inferência)*.
- `__ftol()`: converte valor de ponto flutuante da pilha FPU para inteiro.

## Pseudocódigo limpo
```c
int AtualizaEstadoMovimentoOuRotacao(void *obj, float entrada)
{
    uint base = *(uint *)((char *)PTR_DAT_1011b8c4 + 0x38);

    float valor = entrada * *(float *)((char *)obj + 0x7c);

    if (valor < CONST_MIN)
        valor = CONST_MIN;

    float magnitude;

    if (valor <= CONST_MAX_BASE) {
        if (CONST_LIMIAR <= valor) {
            magnitude = CONST_ALT_BASE;
            if (magnitude <= valor) {
                goto clamp_superior;
            }
            *(int *)((char *)obj + 0x90) = 1;
            goto calcular;
        }
        goto clamp_superior;
    } else {
        magnitude = CONST_MAX_BASE;
        if (CONST_LIMIAR <= valor) {
            magnitude = CONST_ALT_BASE;
            if (magnitude <= valor) {
                goto clamp_superior;
            }
            *(int *)((char *)obj + 0x90) = 1;
            goto calcular;
        }
    }

    *(int *)((char *)obj + 0x90) = 2;
    magnitude = -magnitude;
    goto calcular;

clamp_superior:
    if (CONST_CLAMP_SUP < valor)
        valor = CONST_CLAMP_SUP;
    magnitude = valor;
    if (CONST_LIMIAR <= valor) {
        *(int *)((char *)obj + 0x90) = 1;
        goto calcular;
    }

    *(int *)((char *)obj + 0x90) = 2;
    magnitude = -magnitude;

calcular:
    FUN_1009a9b0((double)(magnitude / (float)base), 1.0);
    int r1 = __ftol();
    int r2 = __ftol();

    *(int *)((char *)obj + 0x88) = r1;
    *(int *)((char *)obj + 0x8c) = r2;

    return 1;
}
```