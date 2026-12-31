# Relatório de tradução — `FUN_100f64fd`

## Nome provável
`fft_merge_halves` / mesclagem final radix-2 de FFT (inferência): combina, in-place, a primeira metade e a segunda metade de um buffer de amostras complexas intercaladas (`real, imag`), usando fatores de rotação (twiddles).

## Parâmetros
- `param_1` (`float *`): ponteiro para tabela de twiddles; cada borboleta usa um par `w[0], w[1]` como complexo.
- `param_2` (`float *`): buffer in-place de `param_3` floats, representando amostras complexas intercaladas.
- `param_3` (`int`): quantidade de floats no buffer. Deve ser múltiplo de 16 para o desenrolamento em blocos de 8 floats (inferência).
- `param_4` (`int`): stride, em floats, entre twiddles consecutivos na tabela apontada por `param_1` (inferência).

## Passo a passo
1. Calcula o ponteiro do último bloco de 8 floats da primeira metade: `low = param_2 + param_3/2 - 8`.
2. O bloco correspondente da segunda metade está em `high = low + param_3/2`.
3. Enquanto `low >= param_2`:
   - Processa 4 borboletas complexas dentro do bloco, do índice complexo 3 até 0.
   - Para cada par de floats `(low[i], low[i+1])` e `(high[i], high[i+1])`:
     - Calcula a diferença `diff = high - low`.
     - Atualiza `high += low`.
     - Atualiza `low = diff * conjugado(w)`, isto é:
       - `low[i] = diffReal * w[0] + diffImag * w[1]`
       - `low[i+1] = diffImag * w[0] - diffReal * w[1]`
   - Avança o ponteiro de twiddle por `param_4` floats após cada borboleta.
   - Move os blocos 8 floats para trás: `low -= 8`.
4. Termina quando o bloco inferior sai do início do buffer.

## Globais / estruturas (offsets)
- Nenhuma variável global é usada.
- Offsets no buffer `param_2`: `0 .. param_3-1` floats.
- Bloco inferior: `param_2 + param_3/2 - 8 + 0..7`.
- Bloco superior correspondente: `param_2 + param_3 - 8 .. param_3-1`, equivalente a `bloco_inferior + param_3/2`.
- Twiddle atual: offsets `0` e `1` floats; borboletas seguintes usam `param_4`, `2*param_4`, `3*param_4` floats a partir do twiddle inicial do bloco.

## Chamadas importantes
- Nenhuma chamada de função; toda a operação é aritmética inline.

## Pseudocódigo limpo

```c
void fft_merge_halves(float *tw, float *buf, int nFloats, int twStride)
{
    float *low = buf + (nFloats >> 1) - 8;
    float *w = tw;

    while (low >= buf) {
        float *high = low + (nFloats >> 1);

        for (int r = 3; r >= 0; --r) {
            int i = r * 2;

            float diffReal = high[i]     - low[i];
            float diffImag = high[i + 1] - low[i + 1];

            high[i]     += low[i];
            high[i + 1] += low[i + 1];

            low[i]     = diffReal * w[0] + diffImag * w[1];
            low[i + 1] = diffImag * w[0] - diffReal * w[1];

            w += twStride;
        }

        low -= 8;
    }
}
```