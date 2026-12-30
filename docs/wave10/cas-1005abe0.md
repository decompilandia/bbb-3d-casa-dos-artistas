# Relatório de tradução — `FUN_1005abe0`

## Nome provável (inferência)
**ComporTransformacao / MultiplicarTransformacaoAfim**  
Função que multiplica/combinar duas transformações afins 3D (`param_1 * param_2`) e armazena o resultado em um buffer global em anel (stack/cache de transformações).

## Assinatura observada
```c
void __thiscall FUN_1005abe0(float *param_1, float *param_2)
```
Observação: a classificação `__thiscall` pode estar incorreta ou `this` não é usado de forma visível; a função parece operar apenas sobre `param_1` e `param_2`. **Inferência.**

## Parâmetros (inferência de layout)
Ambos os parâmetros apontam para estruturas de transformação afim com 12 `float`s:

- Índices `0..8`: matriz 3×3 de rotação/escala, aparentemente em **column-major**:
  - `0 = m00`, `1 = m10`, `2 = m20`
  - `3 = m01`, `4 = m11`, `5 = m21`
  - `6 = m02`, `7 = m12`, `8 = m22`
- Índices `9..11`: vetor de translação `(tx, ty, tz)`.

Ou seja, estrutura provável:
```c
struct Transform {
    float m[9];   // 3x3
    float t[3];   // translação
};
```

## O que a função faz
1. Obtém um índice de slot para um buffer temporário de matriz 3×3 (`DAT_10130d68`) usando `DAT_1012b648 & 0x3F`.
2. Incrementa `DAT_1012b648`.
3. Obtém um índice de slot para o buffer principal de transformações (`DAT_10130168`) usando `DAT_1012b64c & 0x3F`.
4. Incrementa `DAT_1012b64c`.
5. Calcula a matriz de rotação resultante:
   ```
   R = param_1.rot * param_2.rot
   ```
   em column-major.
6. Armazena `R` no buffer temporário de 3×3.
7. Copia os 9 floats de `R` para os 9 primeiros floats do slot do buffer principal.
8. Calcula a translação resultante:
   ```
   t_result = param_1.rot * param_2.t + param_1.t
   ```
9. Armazena essa translação nas posições `9..11` do slot do buffer principal.
10. Não retorna valor; o resultado fica no buffer global, no slot indicado pelo contador antigo de `DAT_1012b64c`.

## Passo a passo detalhado
### Índices de anel
- `uVar16 = DAT_1012b648 & 0x3F`
- `DAT_1012b648++`
- `uVar15 = DAT_1012b64c & 0x3F`
- `DAT_1012b64c++`

Tamanho aparente do anel: **64 entradas** (`0x3F` = máscara para 0..63). **Inferência.**

### Rotação resultante
Escrita em `DAT_10130d68 + uVar16 * 9`:

- `[0] = param2[2]*param1[6] + param2[0]*param1[0] + param2[1]*param1[3]`
- `[1] = param1[7]*param2[2] + param1[1]*param2[0] + param2[1]*param1[4]`
- `[2] = param1[8]*param2[2] + param1[2]*param2[0] + param2[1]*param1[5]`
- `[3] = param2[3]*param1[0] + param2[4]*param1[3] + param2[5]*param1[6]`
- `[4] = param2[3]*param1[1] + param2[4]*param1[4] + param2[5]*param1[7]`
- `[5] = param2[3]*param1[2] + param2[4]*param1[5] + param2[5]*param1[8]`
- `[6] = param2[7]*param1[3] + param2[8]*param1[6] + param2[6]*param1[0]`
- `[7] = param1[1]*param2[6] + param1[4]*param2[7] + param1[7]*param2[8]`
- `[8] = param1[2]*param2[6] + param1[5]*param2[7] + param1[8]*param2[8]`

### Cópia para buffer principal
Os 9 valores acima são copiados para:
```
DAT_10130168 + uVar15 * 12
```
nos índices `0..8`.

### Translação resultante
Escrita nas posições `9..11` do mesmo slot principal:

- `[9]  = param2[9]*param1[0] + param2[10]*param1[3] + param2[11]*param1[6] + param1[9]`
- `[10] = param1[1]*param2[9] + param2[10]*param1[4] + param2[11]*param1[7] + param1[10]`
- `[11] = param1[2]*param2[9] + param2[10]*param1[5] + param2[11]*param1[8] + param1[11]`

Equivalente a:
```
t_result = param1.rot * param2.t + param1.t
```

## Globais e estruturas (offsets)
| Símbodo Ghidra | Uso inferido | Tipo/tamanho inferido |
|---|---|---|
| `DAT_1012b64c` | Contador/índice de anel para buffer principal | `uint` / índice 0..63 |
| `DAT_1012b648` | Contador/índice de anel para buffer temporário 3×3 | `uint` / índice 0..63 |
| `DAT_10130168` | Buffer principal de transformações | array de 64 entradas, stride 12 `float` (48 bytes) |
| `DAT_10130d68` | Buffer temporário de matrizes 3×3 | array de 64 entradas, stride 9 `float` (36 bytes) |

Observação de layout: `DAT_10130d68` está `0xC00` bytes após `DAT_10130168`, ou seja, logo após as 64 entradas do buffer principal (`64 * 12 * 4 = 3072 = 0xC00`). **Inferência.**

## Chamadas importantes
- Nenhuma chamada de função externa/interna aparece no decompilado.
- A função realiza apenas aritmética de ponto flutuante e acesso a arrays globais.

## Pseudocódigo limpo
```c
// Globais inferidas
static uint g_idxTransform = 0;   // DAT_1012b64c
static uint g_idxMat3       = 0;   // DAT_1012b648

static float g_transforms[64][12]; // DAT_10130168
static float g_mat3[64][9];        // DAT_10130d68

// A = param_1, B = param_2
void ComposeTransform(float *A, float *B)
{
    uint i3 = g_idxMat3 & 0x3F;
    g_idxMat3++;

    uint iT = g_idxTransform & 0x3F;
    g_idxTransform++;

    // R = A.rot * B.rot  (column-major)
    g_mat3[i3][0] = B[2]*A[6] + B[0]*A[0] + B[1]*A[3];
    g_mat3[i3][1] = A[7]*B[2] + A[1]*B[0] + B[1]*A[4];
    g_mat3[i3][2] = A[8]*B[2] + A[2]*B[0] + B[1]*A[5];

    g_mat3[i3][3] = B[3]*A[0] + B[4]*A[3] + B[5]*A[6];
    g_mat3[i3][4] = B[3]*A[1] + B[4]*A[4] + B[5]*A[7];
    g_mat3[i3][5] = B[3]*A[2] + B[4]*A[5] + B[5]*A[8];

    g_mat3[i3][6] = B[7]*A[3] + B[8]*A[6] + B[6]*A[0];
    g_mat3[i3][7] = A[1]*B[6] + A[4]*B[7] + A[7]*B[8];
    g_mat3[i3][8] = A[2]*B[6] + A[5]*B[7] + A[8]*B[8];

    // copia R para transform[iT].rot
    for (int k = 0; k < 9; k++)
        g_transforms[iT][k] = g_mat3[i3][k];

    // t_result = A.rot * B.t + A.t
    g_transforms[iT][9]  = B[9]*A[0] + B[10]*A[3] + B[11]*A[6] + A[9];
    g_transforms[iT][10] = A[1]*B[9] + B[10]*A[4] + B[11]*A[7] + A[10];
    g_transforms[iT][11] = A[2]*B[9] + B[10]*A[5] + B[11]*A[8] + A[11];
}
```