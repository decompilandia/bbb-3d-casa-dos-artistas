# Relatório de engenharia reversa: `FUN_100dd2d0`

## Nome provável

**`dct32`** — transformada discreta do cosseno de 32 pontos usada no filtro polifásico de decodificação MPEG-1/2 Layer III.  
Inferência: assinatura com três ponteiros `float*`, 32 amostras de entrada, duas saídas em blocos e padrão de borboletas/tabelas de cosseno típico de `dct32` de bibliotecas como `mpglib`/`libmad`.

## Assinatura inferida

```c
void dct32(float *out0, float *out1, const float *in);
```

- `param_1` → `out0`: buffer de saída A.
- `param_2` → `out1`: buffer de saída B.
- `param_3` → `in`: 32 amostras de entrada (`in[0..31]`).

## Parâmetros e dados de entrada

- `in[0..31]`: amostras float de entrada.
- `out0`, `out1`: buffers de saída; a função escreve posições com espaçamento de 16 floats (`0x10`), típico de espalhamento em buffer polifásico.
- Total observado: 17 escritas em `out0` e 16 escritas em `out1`.

## Globais / tabelas inferidas

A função não recebe tabelas; usa cinco blocos globais apontados por `PTR_DAT_*`:

| Símbodo | Uso inferido | Tamanho provável |
|---|---:|---:|
| `PTR_DAT_1011db18` (`T1`) | Fatores da 1ª etapa, aplicados a `(in[i] - in[31-i])` | 16 floats |
| `PTR_DAT_1011db1c` (`T2`) | Fatores de combinação da 2ª etapa | 16 floats |
| `PTR_DAT_1011db20` (`T3`) | Fatores da 3ª etapa | 4 floats |
| `PTR_DAT_1011db24` (`T4`) | Fatores da 4ª etapa | 2 floats |
| `PTR_DAT_1011db28` (`T5`) | Escalar final da 5ª etapa | 1 float |

Inferência: são tabelas de cosseno pré-calculadas para a DCT de 32 pontos. Os valores exatos não são visíveis neste trecho.

## Passo a passo do algoritmo

1. **Leitura da entrada**: acessa `in[0..31]`.
2. **Etapa 1 — borboletas iniciais**:
   - Calcula 16 diferenças: `(in[i] - in[31-i]) * T1[i]`.
   - Calcula somas iniciais de pares simétricos: `in[i] + in[31-i] + in[15-i] + in[16+i]`.
3. **Etapa 2 — agrupamento em 8 pares**:
   - Combina diferenças em somas/diferenças multiplicadas por `T2`.
   - Combina somas iniciais em novas somas/diferenças multiplicadas por `T3[0..3]`.
4. **Etapa 3 — agrupamento em 4 grupos**:
   - Aplica `T3` às combinações intermediárias.
5. **Etapa 4 — combinação final intermediária**:
   - Aplica `T4[0..1]` e recombina blocos.
6. **Etapa 5 — escala final**:
   - Aplica o escalar `T5` às diferenças restantes.
7. **Distribuição de saída**:
   - Escreve resultados em `out0` e `out1` nos offsets múltiplos de `0x10` (`0, 16, 32, ...`), com combinações finais de somas/diferenças.

## Chamadas importantes

- **Nenhuma chamada de função.**
- A rotina é puramente aritmética: loads de tabelas globais, multiplicações, somas e atribuições.

## Pseudocódigo limpo

```c
void dct32(float *out0, float *out1, const float *in)
{
    /* T1..T5: tabelas globais pré-calculadas (cossenos/twiddles). */
    const float *T1 = /* PTR_DAT_1011db18 */;
    const float *T2 = /* PTR_DAT_1011db1c */;
    const float *T3 = /* PTR_DAT_1011db20 */;
    const float *T4 = /* PTR_DAT_1011db24 */;
    const float  T5 = /* *PTR_DAT_1011db28 */;

    /* Etapa 1: diferenças e somas iniciais. */
    /* d[i]  = (in[i] - in[31-i]) * T1[i], i = 0..15 */
    /* s[i]  = in[i] + in[31-i] + in[15-i] + in[16+i], i = 0..7 */
    /* h[i]  = (in[i] + in[31-i] - (in[15-i] + in[16+i])) * T2[i] */

    /* Etapas 2 a 5: borboletas sucessivas usando T2, T3, T4 e T5. */
    /* As variáveis intermediárias são combinadas em somas/diferenças,
       exatamente como no desenrolamento original. */

    /* Distribuição final (padrão do dct32). */
    out0[0x40] = /* ... */;
    out0[0x100] = /* ... */;
    out0[0xc0] = /* ... */;
    out0[0x80] = /* ... */;
    out0[0x00] = /* ... */;

    out1[0x40] = /* ... */;
    out1[0x00] = /* ... */;
    out1[0xc0] = /* ... */;
    out1[0x80] = /* ... */;

    out0[0xe0] = /* ... */;
    out0[0xa0] = /* ... */;
    out0[0x60] = /* ... */;
    out0[0x20] = /* ... */;

    out1[0xe0] = /* ... */;
    out1[0x20] = /* ... */;
    out1[0x60] = /* ... */;
    out1[0xa0] = /* ... */;

    out0[0xf0] = /* ... */;
    out0[0xd0] = /* ... */;
    out0[0xb0] = /* ... */;
    out0[0x90] = /* ... */;
    out0[0x70] = /* ... */;
    out0[0x50] = /* ... */;
    out0[0x30] = /* ... */;
    out0[0x10] = /* ... */;

    out1[0xf0] = /* ... */;
    out1[0x10] = /* ... */;
    out1[0x30] = /* ... */;
    out1[0x50] = /* ... */;
    out1[0x70] = /* ... */;
    out1[0x90] = /* ... */;
    out1[0xb0] = /* ... */;
    out1[0xd0] = /* ... */;
}
```

Observação: o pseudocódigo acima preserva a estrutura e as posições de saída da função original; as expressões intermediárias completas correspondem ao desenrolamento aritmético de `FUN_100dd2d0`, com inferência de que se trata de `dct32` MPEG.