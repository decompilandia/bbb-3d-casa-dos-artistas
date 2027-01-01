# Relatório de tradução — `FUN_100aea8d`

## Nome provável
`FUN_100aea8d` — provável rotina de **cálculo/ajuste de raiz inteira n-ésima** (floor da raiz n-ésima de um valor alvo). *(inferência)*

## Parâmetros
- `int *param_1`: ponteiro para estrutura/array com pelo menos dois `int`:
  - `param_1[0]` / offset `+0`: expoente `n` (quantidade de multiplicações; deve ser positivo para o laço executar).
  - `param_1[1]` / offset `+4`: valor alvo (radicando).

## Passo a passo
1. Calcula um chute inicial para a raiz:
   - `expoente = _DAT_100d14a8 / (float)param_1[0]`
   - `chute = trunc(pow((double)param_1[1], (double)expoente))`
   - A chamada `FUN_100770a9` é provavelmente `pow`; `FUN_1007740e` é rotina auxiliar de pilha/FPU; `__ftol` converte o resultado para inteiro. *(inferência)*
2. Para o valor atual `k = iVar1` e `n = *param_1`:
   - calcula `k^n` em `iVar2`;
   - calcula `(k+1)^n` em `iVar4`.
3. Se `k^n > alvo`, decrementa `k`.
4. Se `alvo < (k+1)^n`, retorna: `k` é a raiz inteira procurada.
5. Se `alvo < k^n`, decrementa `k`.
6. Caso contrário, incrementa `k` e repete.

## Globais / estruturas (offsets)
- `_DAT_100d14a8` @ `0x100d14a8`: `float` global usado no cálculo do expoente inicial; provavelmente `1.0f`. *(inferência)*
- Estrutura apontada por `param_1`:
  - offset `+0`: `int n` (expoente)
  - offset `+4`: `int alvo` (radicando)

## Chamadas importantes
- `FUN_100770a9(double, double)` @ `0x100770a9`: provável `pow` da CRT. *(inferência)*
- `FUN_1007740e()` @ `0x1007740e`: rotina auxiliar, possivelmente de estado/pilha FPU. *(inferência)*
- `__ftol()`: conversão de `double` para inteiro com truncamento.

## Pseudocódigo limpo
```c
void FUN_100aea8d(int *param_1)
{
    int n = param_1[0];
    int alvo = param_1[1];

    // chute inicial: trunc(pow(alvo, global / n))
    double expoente = (double)(_DAT_100d14a8 / (float)n);
    double base = (double)alvo;
    FUN_100770a9(base, expoente);
    FUN_1007740e();
    int k = __ftol();

    for (;;) {
        while (true) {
            int kn = 1;
            int k1n = 1;

            for (int i = n; i > 0; i--) {
                kn *= k;
                k1n *= (k + 1);
            }

            if (kn <= alvo) {
                break;
            }
            k--;
        }

        if (alvo < k1n) {
            return; // k^n <= alvo < (k+1)^n
        }

        if (alvo < kn) {
            k--;
            continue;
        }

        k++;
    }
}
```

Observação: a função não escreve visivelmente em `param_1`; o valor encontrado permanece em variável local e, por convenção de chamada, pode restar em `eax`. *(inferência)*