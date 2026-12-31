# Relatório de tradução da função `FUN_100adb0f`

## Nome provável
Rotina de inicialização de estrutura de análise psicoacústica/MDCT para Ogg Vorbis (FMOD), provavelmente equivalente a uma função do tipo `vorbis_psy_init`/inicialização de contexto de análise. *(inferência)*

## Assinatura interpretada
```c
void FUN_100adb0f(
    int   *out,      // estrutura de saída, 0x30 bytes
    float *ctx,      // contexto/estrutura de entrada, com campos em offsets conhecidos
    int   *param_3,  // ponteiro para int usado em out[9]
    int    N,        // tamanho de blocos/bins (param_4)
    int    M         // parâmetro de escala/taxa (param_5)
);
```

## Parâmetros
- `out`: estrutura de saída zerada com `memset(out, 0, 0x30)`.
- `ctx`: estrutura de contexto de entrada; salva em `out[1]` e usada para campos `+0x18`, `+0x1c`, `+0x24`, `+0x70`, `+0x74`, `+0x78`, `+0x7c` e arrays em `+0x88`.
- `param_3`: ponteiro para `int`; `*param_3` é copiado para `out[9]`.
- `N`: número de elementos para arrays e loops.
- `M`: valor usado em cálculos de frequência/escala.

## Estrutura de saída (`out`, 0x30 bytes)
| Offset | Campo | Uso |
|---|---:|---|
| `0x00` | `out[0]` | `N` |
| `0x04` | `out[1]` | ponteiro original `ctx` |
| `0x08` | `out[2]` | retorno de `FUN_100ae098` |
| `0x0C` | `out[3]` | ponteiro para 3 ponteiros, cada um para `N` floats |
| `0x10` | `out[4]` | `float[N]`, tabela interpolada |
| `0x14` | `out[5]` | `int/float[N]`, valores arredondados |
| `0x18` | `out[6]` | `int[N]`, pares empacotados `(high<<16) | low` |
| `0x1C` | `out[7]` | int calculado |
| `0x20` | `out[8]` | int calculado |
| `0x24` | `out[9]` | `*param_3` |
| `0x28` | `out[10]` | int calculado |
| `0x2C` | `out[11]` | `M` |

## Campos usados de `ctx`
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x18` | int | passado para `FUN_100ae098` |
| `+0x1C` | int | passado para `FUN_100ae098` |
| `+0x24` | base | passado como `ctx + 0x24` para `FUN_100ae098` |
| `+0x70` | float | usado como limiar na segunda etapa |
| `+0x74` | float | usado como limiar na segunda etapa |
| `+0x78` | int | usado como limite na segunda etapa |
| `+0x7C` | int | usado como limite na segunda etapa |
| `+0x88` em diante | float | arrays lidos com stride `0x44` na etapa final |

## Globais importantes
- `DAT_100efb6c` até `DAT_100efcc8`: tabela global de 87 floats usada como fonte de interpolação.
- Constantes `_DAT_100d...`: coeficientes numéricos usados em cálculos trigonométricos/escala.
- `FUN_10079114`, `FUN_100790e0`, `FUN_10079054`: funções matemáticas auxiliares, provavelmente trigonométricas. *(inferência)*
- `FUN_1007740e`: função matemática auxiliar cujo resultado é convertido por `__ftol`. *(inferência)*
- `FUN_10091ae1`: alocador estilo `malloc`/debug allocator, chamado com arquivo/linha.
- `FUN_100ae098`: rotina auxiliar que retorna um ponteiro/inteiro armazenado em `out[2]`.

## Passo a passo
1. Zera `out` com `memset(out, 0, 0x30)`.
2. Copia `*param_3` para `out[9]`.
3. Calcula `out[8]` a partir de `*param_3` e constantes, usando função matemática e `__ftol`.
4. Calcula `out[7]` a partir de `M`, `N` e constantes.
5. Calcula `out[10] = round(...) - out[7] + 1`.
6. Aloca:
   - `out[4] = N * 4` bytes;
   - `out[5] = N * 4` bytes;
   - `out[6] = N * 4` bytes.
7. Define `out[0] = N`, `out[11] = M`, `out[1] = ctx`.
8. Preenche `out[4]` interpolando valores da tabela global `DAT_100efb6c..DAT_100efcc8`.
9. Calcula, para cada índice `i` de `0` a `N-1`, um par de limites `high` e `low`, empacotando em `out[6][i] = (high << 16) | low`.
10. Preenche `out[5][i]` com valores arredondados de uma função de `i`, `M` e `N`.
11. Chama `FUN_100ae098(ctx + 0x24, (M * const) / N, N, ctx[0x18], ctx[0x1C])` e armazena em `out[2]`.
12. Aloca `out[3]` como vetor de 3 ponteiros, cada um com `N` floats.
13. Preenche os 3 arrays de `out[3]` interpolando valores de `ctx` a partir do offset `0x88`, com stride `0x44`.

## Pseudocódigo limpo
```c
void FUN_100adb0f(int *out, float *ctx, int *param_3, int N, int M)
{
    int *o = out;
    float *context = ctx;
    int low = 0;
    int high = -99;

    memset(o, 0, 0x30);

    o[9] = *param_3;

    // out[8]
    double t = FUN_10079114((float)*param_3 * C_100d3894);
    double u = FUN_10079114(C_100d2ac8);
    FUN_1007740e(t / u + C_100d3840);
    o[8] = (int)__ftol_result;

    // out[7]
    FUN_10079114(((float)M * C_100d1494 * C_100d3840) / (float)N);
    o[7] = (int)__ftol_result;

    // out[10]
    FUN_10079114((((float)N + C_100d1494) * (float)M * C_100d3840) / (float)N);
    o[10] = (int)__ftol_result - o[7] + 1;

    o[4] = alloc(N * 4);
    o[5] = alloc(N * 4);
    o[6] = alloc(N * 4);

    o[0] = N;
    o[11] = M;
    o[1] = (int)context;

    // 1) interpolação da tabela global em out[4]
    int idx = 0;
    float *table = (float *)0x100efb6c;
    int iVar7 = 0;
    do {
        iVar7++;
        float f = FUN_100790e0((((double)iVar7 * C_100d3af8 - C_100d2ac8) + C_100d3b00) * C_100d3af0);
        FUN_1007740e((f * N + f * N) / M + C_100d3840);
        int target = (int)__ftol_result;

        float prev = table[-1];
        if (idx < target) {
            int span = target - idx;
            float delta = *table - prev;
            do {
                if (N <= idx) break;
                ((float *)o[4])[idx] = prev + C_100d3ae8;
                idx++;
                prev = delta / (float)span + prev;
            } while (idx < target);
        }
        table++;
    } while ((int)table < 0x100efcc8);

    // 2) cálculo dos pares high/low em out[6]
    idx = 0;
    if (N > 0) {
        int local_18 = 0;
        int local_14 = 0;
        int step = M / (N * 2);
        int step2 = step * step;

        do {
            float f4 = (float)((float)local_18 * C_100d3ac4 +
                               FUN_10079054((double)((float)local_18 * C_100d3ad0)) * C_100d3ac8 +
                               (double)(FUN_10079054((double)((float)(local_14 * idx) * C_100d3ae0)) * C_100d3ad8));

            if (context_field_78 + high < idx) {
                int local_10 = step * high;
                int iVar8 = step2 * high;
                do {
                    float rhs = (float)(local_10 * C_100d3ac4 +
                                       FUN_10079054((double)((float)local_10 * C_100d3ad0)) * C_100d3ac8 +
                                       (double)(FUN_10079054((double)((float)(iVar8 * high) * C_100d3ae0)) * C_100d3ad8));
                    if (f4 - context_field_70 <= rhs) break;
                    high++;
                    iVar8 += step2;
                    local_10 += step;
                } while (context_field_78 + high < idx);
            }

            if (low < N) {
                int p2 = step * low;
                int iVar8 = step2 * low;
                do {
                    if (context_field_7C + idx <= low) {
                        float rhs = (float)(p2 * C_100d3ac4 +
                                           FUN_10079054((double)((float)p2 * C_100d3ad0)) * C_100d3ac8 +
                                           (double)(FUN_10079054((double)((float)(iVar8 * low) * C_100d3ae0)) * C_100d3ad8));
                        if (f4 + context_field_74 <= rhs) break;
                    }
                    iVar8 += step2;
                    p2 += step;
                    low++;
                } while (low < N);
            }

            ((int *)o[6])[idx] = high * 0x10000 + low;

            local_14 += step2;
            local_18 += step;
            idx++;
        } while (idx < N);
    }

    // 3) preenchimento de out[5]
    idx = 0;
    if (N > 0) {
        do {
            FUN_10079114((((float)idx + C_100d1494) * (float)M * C_100d3840) / (float)N);
            ((int *)o[5])[idx] = (int)__ftol_result;
            idx++;
        } while (idx < N);
    }

    // 4) rotina auxiliar
    o[2] = FUN_100ae098(context + 0x24,
                         ((float)M * C_100d3840) / (float)N,
                         N,
                         context_field_18,
                         context_field_1C);

    // 5) alocação de 3 arrays
    o[3] = alloc(0x0C);
    for (int k = 0; k < 3; k++) {
        ((int *)o[3])[k] = alloc(N * 4);
    }

    // 6) interpolação final a partir de ctx + 0x88
    idx = 0;
    if (N > 0) {
        do {
            double r = FUN_10079114((((double)idx + C_100d3840) * (double)M) /
                                     ((double)N + (double)N));
            int base = (int)__ftol_result;   // parte inteira
            double frac = r - (double)base;  // parte fracionária, via extraout_ST0

            int offset = base * 4 + 0x88;
            int k = 0;
            float c = C_100d2408;

            do {
                float *left  = (float *)((char *)context + offset - 4);
                float *right = (float *)((char *)context + offset);
                offset += 0x44;

                int *dst = (int *)((int *)o[3])[k];
                k++;

                dst[idx] = (