# Relatório de função decompilada

## Nome provável (inferência)
`TransformarVetor3x3` / `MultiplicarMatriz3x3PorVetor` — multiplica uma matriz 3×3 por um vetor 3D.

## Assinatura observada
```c
void __thiscall FUN_10007bda(float *param_1, float *param_2, float *param_3)
```

- `param_1`: ponteiro para 9 `float` consecutivos, interpretados como matriz 3×3 em ordem *row-major* (inferência).
- `param_2`: ponteiro de saída para 3 `float` (vetor resultado).
- `param_3`: ponteiro de entrada para 3 `float` (vetor a transformar).
- Retorno: `void`.

> Observação: por ser `__thiscall`, `param_1` pode corresponder ao ponteiro `this` de um objeto cujos primeiros campos são os 9 floats da matriz (inferência).

## Passo a passo
1. Lê os componentes do vetor de entrada `param_3[0..2]`.
2. Lê os 9 componentes da matriz em `param_1[0..8]`.
3. Calcula cada componente do vetor de saída como produto escalar da linha correspondente da matriz pelo vetor de entrada:
   - `param_2[0] = param_1[0]*param_3[0] + param_1[3]*param_3[1] + param_1[6]*param_3[2]`
   - `param_2[1] = param_1[1]*param_3[0] + param_1[4]*param_3[1] + param_1[7]*param_3[2]`
   - `param_2[2] = param_1[2]*param_3[0] + param_1[5]*param_3[1] + param_1[8]*param_3[2]`
4. Escreve o resultado em `param_2[0..2]`.
5. Não há chamadas a outras funções.

## Globais / estruturas (offsets)
Nenhuma global identificada.

Offsets usados em `param_1` (bytes, assumindo `float` de 4 bytes):
- `+0`: `param_1[0]` — elemento (0,0) da matriz
- `+4`: `param_1[1]` — elemento (1,0)
- `+8`: `param_1[2]` — elemento (2,0)
- `+12`: `param_1[3]` — elemento (0,1)
- `+16`: `param_1[4]` — elemento (1,1)
- `+20`: `param_1[5]` — elemento (2,1)
- `+24`: `param_1[6]` — elemento (0,2)
- `+28`: `param_1[7]` — elemento (1,2)
- `+32`: `param_1[8]` — elemento (2,2)

Offsets usados em `param_3`:
- `+0`: componente X
- `+4`: componente Y
- `+8`: componente Z

Offsets usados em `param_2`:
- `+0`: componente X do resultado
- `+4`: componente Y do resultado
- `+8`: componente Z do resultado

## Chamadas importantes
Nenhuma.

## Pseudocódigo limpo
```c
void TransformarVetor3x3(float *matriz3x3, float *saida, const float *vetor)
{
    // matriz3x3 armazenada em row-major: m[linha*3 + coluna]
    saida[0] = matriz3x3[0] * vetor[0]
             + matriz3x3[3] * vetor[1]
             + matriz3x3[6] * vetor[2];

    saida[1] = matriz3x3[1] * vetor[0]
             + matriz3x3[4] * vetor[1]
             + matriz3x3[7] * vetor[2];

    saida[2] = matriz3x3[2] * vetor[0]
             + matriz3x3[5] * vetor[1]
             + matriz3x3[8] * vetor[2];
}
```