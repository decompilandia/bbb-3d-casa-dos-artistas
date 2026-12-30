# FUN_100adb0f — inicialização de submapa Vorbis (FMOD)

**Arquivo original:** `decomp/100adb0f.c`  
**Endereço:** `0x100adb0f` (módulo base `0x10000000`, `bbb3d.exe` unpacked)  
**Assinatura decompilada:**
```c
void FUN_100adb0f(int *param_1, float *param_2, int *param_3,
                  int param_4, int param_5)
```

## Nome provável

Inicializador de **submapa de decodificação Vorbis** usado pelo runtime FMOD embutido no BBB3D. A função monta uma estrutura de 48 bytes (`param_1`) com tabelas, índices e buffers derivados de um codebook/estrutura Vorbis (`param_2`), de uma taxa (`param_3`) e de parâmetros de bloco (`param_4`, `param_5`).

## Parâmetros

| Parâmetro | Tipo (decomp) | Uso verificado |
|---|---|---|
| `param_1` (`out`) | `int *` | Estrutura de saída de 0x30 bytes (12 campos). É zerada com `memset(out,0,0x30)` no início. |
| `param_2` (`info`) | `float *` (usado como `int *`/struct) | Estrutura Vorbis/codebook de entrada. Campos lidos em `+0x24`, `+0x70`, `+0x74`, `+0x78`, `+0x7c`. |
| `param_3` | `int *` | Ponteiro para inteiro; `out[9] = *param_3` (taxa/valor base). |
| `param_4` | `int` | Tamanho base (`n`), usado como número de bins/entradas. `out[0] = param_4`. |
| `param_5` | `int` | Segundo parâmetro de escala (taxa de amostragem/stride). `out[11] = param_5`. |

No caller (`FUN_100a8e99`), esta função é chamada em loop para cada submapa:
```c
FUN_100adb0f(out_base + i*0x30, (int *)*local_c, piVar1 + 0x2cd,
             piVar1[*(int *)*local_c] / 2, *(int *)(param_2 + 8));
```

## Estrutura de saída (`param_1`, 12 ints)

| Índice | Offset | Conteúdo verificado |
|---|---:|---|
| `[0]` | `+0x00` | `param_4` (n) |
| `[1]` | `+0x04` | `(int)param_2` (ponteiro para estrutura de entrada) |
| `[2]` | `+0x08` | Ponteiro retornado por `FUN_100ae098(...)` |
| `[3]` | `+0x0c` | Ponteiro para bloco de 3 ponteiros (`3 * sizeof(void*)`), cada um apontando para array de `param_4` floats |
| `[4]` | `+0x10` | Array de `param_4` floats (curva interpolada + 100.0) |
| `[5]` | `+0x14` | Array de `param_4` floats (valores arredondados) |
| `[6]` | `+0x18` | Array de `param_4` ints (pares `local_8<<16 | local_c`) |
| `[7]` | `+0x1c` | Valor inteiro calculado a partir de `param_5`, `param_4` e constantes |
| `[8]` | `+0x20` | Valor inteiro calculado a partir de `*param_3` e constantes |
| `[9]` | `+0x24` | `*param_3` |
| `[10]` | `+0x28` | `(valor_ftol_2 - [7]) + 1` |
| `[11]` | `+0x2c` | `param_5` |

## Campos lidos de `param_2` (estrutura de entrada)

| Offset | Tipo provável | Uso |
|---:|---|---|
| `+0x24` | struct | Passado como primeiro argumento para `FUN_100ae098(info+0x24, ...)` |
| `+0x70` | `float` | Limiar usado na comparação `fVar4 - *(float*)(info+0x70)` |
| `+0x74` | `float` | Limiar usado na comparação `fVar4 + *(float*)(info+0x74)` |
| `+0x78` | `int` | Limite superior usado em `info[0x78] + local_8 < param_1` |
| `+0x7c` | `int` | Limite usado em `info[0x7c] + param_1 <= local_c` |

## Globais e tabelas relevantes

| Símbodo | Tipo/valor verificado | Uso |
|---|---|---|
| `_DAT_100d3894` | `float 8.0` | Multiplica `*param_3` |
| `_DAT_100d2ac8` | `double 2.0` | Denominador/constante matemática |
| `_DAT_100d3840` | `double 0.5` | Offset/scale |
| `_DAT_100d1494` | `float 0.25` | Scale |
| `_DAT_100d3af8` | `double 0.125` | Scale da tabela |
| `_DAT_100d3b00` | `double ~5.965784` | Offset da tabela |
| `_DAT_100d3af0` | `double ~0.693147` (ln2) | Scale angular da tabela |
| `_DAT_100d3ae8` | `double 100.0` | Somado à curva em `out[4]` |
| `_DAT_100d3ae0` | `float ~1.85e-8` | Scale angular |
| `_DAT_100d3ad8` | `double ~2.24` | Peso trigonométrico |
| `_DAT_100d3ad0` | `float ~0.00074` | Scale angular |
| `_DAT_100d3ac4` | `float ~1e-4` ou `double ~2.0` (conforme tipo) | Coeficiente linear |
| `_DAT_100d3ac8` | `float 2.0` ou `double ~13.1` (conforme tipo) | Coeficiente linear |
| `_DAT_100d2408` | `double 1.0` | Peso complementar na interpolação final |
| `DAT_100efb6c`..`DAT_100efcc8` | tabela de 87 floats (`-52..-30` dB aprox.) | Curva base interpolada em `out[4]` |
| `FUN_10091ae1` | alocador (malloc-like) | Aloca buffers; chamado com arquivo/linha do FMOD Vorbis |
| `FUN_100ae098` | rotina auxiliar FMOD/Vorbis | Preenche `out[2]` |
| `FUN_10079114`, `FUN_100790e0`, `FUN_10079054` | rotinas matemáticas CRT (`__fload_withFB`/dispatch) | seno/cosseno/exponencial usados nos cálculos |
| `FUN_1007740e` | arredondamento CRT (`__frnd`) | `ftol` indireto |
| `__ftol` | conversão float→int | Arredondamentos |
| `_memset` | CRT | Zeragem da estrutura e buffers indiretos |

## Passo a passo

1. **Zeragem:** `memset(param_1, 0, 0x30)`.
2. **Campos escalares iniciais:**
   - `out[9] = *param_3`;
   - `out[8] = round(FUN_10079114(*param_3 * 8.0) / FUN_10079114(2.0) + 0.5)`;
   - `out[7] = round(param_5 * 0.25 * 0.5 / param_4)` (usando as constantes);
   - `out[10] = round(((param_4 + 0.25) * param_5 * 0.5) / param_4) - out[7] + 1`.
3. **Alocação de buffers:** três arrays de `param_4` elementos para `out[4]`, `out[5]`, `out[6]`.
4. **Metadados:** `out[0]=param_4`, `out[11]=param_5`, `out[1]=(int)param_2`.
5. **Curva base (`out[4]`):** percorre a tabela `DAT_100efb6c` (87 floats). Para cada par de valores consecutivos, calcula um índice limite `iVar11` por função trigonométrica e interpola linearmente os valores da tabela, preenchendo `out[4][i] = valor_interpolado + 100.0`. Interrompe ao atingir `param_4`.
6. **Índices empacotados (`out[6]`):** para cada `i` de `0` a `param_4-1`:
   - calcula `fVar4` a partir de `i`, `local_18` e `local_14` com seno/cosseno;
   - ajusta `local_8` (limite inferior) enquanto `info[0x78] + local_8 < i`, usando comparação com `fVar4 - info[0x70]`;
   - ajusta `local_c` (limite superior) enquanto `local_c < param_4` e não ocorreu `info[0x7c] + i <= local_c`, usando comparação com `fVar4 + info[0x74]`;
   - grava `out[6][i] = (local_8 << 16) | local_c`.
7. **Arredondamentos (`out[5]`):** para cada `i`, calcula `round((i + 0.5) * param_5 / (2*param_4))` e grava.
8. **Tabela auxiliar:** `out[2] = FUN_100ae098(info+0x24, (param_5*0.5)/param_4, param_4, info[0x18], info[0x1c])`.
9. **Bloco de 3 ponteiros (`out[3]`):** aloca 12 bytes e, para cada um dos 3 slots, aloca array de `param_4` floats.
10. **Preenchimento dos 3 arrays:** para cada `i` em `0..param_4-1`, para cada um dos 3 slots, interpola entre dois valores de `param_2` (offsets `-4` e `0` em relação a `info`), usando peso `extraout_ST0 - iVar7`, e grava o float resultante. Os valores-base são lidos de `param_2` com stride `0x44` (68 bytes) e offset inicial `iVar7*4 + 0x88`.

## Chamadas importantes

- `FUN_10091ae1(0, tamanho, "C:/dev/fmod360src/ogg_vorbis/vorbis/...", linha)` — alocação rastreada.
- `FUN_100ae098(...)` — geração da tabela auxiliar.
- `FUN_10079114`, `FUN_100790e0`, `FUN_10079054` — matemática CRT usada em trigonometria/exponenciais.
- `FUN_1007740e` + `__ftol` — arredondamento/conversão.
- `_memset` — zeragem.

## Pseudocódigo limpo

```c
void init_vorbis_submap(VorbisSubmap *out, VorbisInfo *info,
                        int *rate_ptr, int n, int param_5)
{
    int i, lo, hi;
    float *curve;
    float *table = (float *)DAT_TABLE; // 0x100efb6c..0x100efcc8

    memset(out, 0, 0x30);

    out->rate_value = *rate_ptr;                       // [9]
    out->field_20   = ftol(trig(*rate_ptr * 8.0f) /
                           trig(2.0) + 0.5);           // [8]
    out->field_1c   = ftol(param_5 * 0.25f * 0.5f /
                           (float)n);                 // [7]
    out->field_28   = ftol(((n + 0.25f) * param_5 * 0.5f) /
                           (float)n) - out->field_1c + 1; // [10]

    out->buf_curve   = alloc(n * sizeof(float));       // [4]
    out->buf_rounded = alloc(n * sizeof(float));       // [5]
    out->buf_packed  = alloc(n * sizeof(int));         // [6]

    out->n           = n;                              // [0]
    out->param_5     = param_5;                        // [11]
    out->info        = (int)info;                      // [1]

    /* curva base interpolada + 100.0 */
    i = 0; lo = 0; /* param_1 reutilizado como cursor */
    for (table_ptr = DAT_TABLE; table_ptr < DAT_TABLE_END; table_ptr++) {
        int idx = ftol(trig_interp(...)); // índice calculado por função trig
        float prev = table_ptr[-1];
        if (i < idx) {
            int span = idx - i;
            float delta = *table_ptr - prev;
            while (i < idx && i < n) {
                out->buf_curve[i] = prev + 100.0f;
                i++;
                prev += delta / span;
            }
        }
        table_ptr++;
    }

    /* índices empacotados */
    lo = -99;
    hi = 0;
    for (i = 0; i < n; i++) {
        float f = compute_curve(i, ...); // seno/cosseno
        if (info->limit_low + lo < i) {
            int base = info->scale * lo;
            int step = info->scale2 * lo * lo;
            while (info->limit_low + lo < i) {
                float g = compute_curve2(base, step, ...);
                if (f - info->thr_low <= g) break;
                lo++;
                step += info->scale2;
                base += info->scale;
            }
        }
        if (hi < n) {
            int p = info->scale * hi;
            int q = info->scale2 * hi * hi;
            while (hi < n) {
                if (info->limit_high + i <= hi) {
                    float g = compute_curve3(p, q, ...);
                    if (f + info->thr_high <= g) break;
                }
                q += info->scale2;
                p += info->scale;
                hi++;
            }
        }
        out->buf_packed[i] = (lo << 16) | hi;
    }

    /* arredondamentos */
    for (i = 0; i < n; i++) {
        out->buf_rounded[i] = ftol(((i + 0.5) * param_5) /
                                   (2.0 * n));
    }

    out->aux_table = FUN_100ae098(info + 0x24,
                                  (param_5 * 0.5f) / (float)n,
                                  n, info->field_18, info->field_1c);

    /* bloco de 3 ponteiros + arrays */
    out->ptr_block = alloc(3 * sizeof(void *));
    for (k = 0; k < 3; k++) {
        out->ptr_block[k] = alloc(n * sizeof(float));
    }

    for (i = 0; i < n; i++) {
        int base_index = ftol(((i + 0.5) * param_5) / (2.0 * n));
        int j = 0;
        float w = 1.0f; // complemento
        do {
            float *p0 = (float *)((char *)info + base_index*4 - 4 + j*0x44);
            float *p1 = (float *)((char *)info + base_index*4 + j*0x44);
            int slot = out->ptr_block[j/4];
            slot[i] = (trig_result - base_index) * *p1 +
                      *p0 * (1.0f - (trig_result - base_index));
            j += 4;
        } while (j < 12);
    }

    return;
}
```

> Observação: os nomes de campos e da função são inferidos a partir do decompilado; os valores de constantes foram verificados na imagem `bbb3d-unpacked.exe`. A rotina é parte do decodificador Vorbis embutido (FMOD) e não deve ser alterada sem testes de áudio.
"""