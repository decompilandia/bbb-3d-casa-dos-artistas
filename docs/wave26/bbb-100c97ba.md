# Relatório de função `FUN_100c97ba`

## Nome provável
Rotina de **IDCT 8×8 para decodificação de bloco de imagem** (transformada inversa de cosseno discreta em duas passagens), provavelmente usada por um decodificador de textura/imagem.  
*(inferência: não há símbolo original no trecho; a estrutura do código, constantes e tabelas indicam IDCT.)*

## Assinatura observada
```c
void FUN_100c97ba(int param_1, int param_2, short *param_3, int *param_4, int param_5)
```

## Parâmetros
| Parâmetro | Uso observado |
|---|---|
| `param_1` | Estrutura/contexto que contém, em `+0x120`, um ponteiro para tabela de saída/clamp; a rotina usa `*(int*)(param_1 + 0x120) + 0x80` como base da tabela. *(inferência)* |
| `param_2` | Estrutura/contexto que contém, em `+0x50`, um ponteiro para a tabela de quantização (`int[64]`). *(inferência)* |
| `param_3` | `short*` para bloco de 64 coeficientes de entrada, organizado como matriz 8×8. |
| `param_4` | `int*` para array de 8 bases de linhas de destino; cada elemento é somado a `param_5`. |
| `param_5` | Deslocamento/coluna inicial dentro de cada linha de destino. |

## Estruturas e offsets relevantes
- `param_1 + 0x120`: ponteiro para tabela de conversão/clamp usada na segunda passagem.
- Base efetiva da tabela: `*(int*)(param_1 + 0x120) + 0x80`.
- `param_2 + 0x50`: ponteiro para tabela de quantização.
- Tabela de quantização acessada com passo de 8 inteiros por linha/coluna: índices `0, 8, 16, ..., 56` relativos à coluna atual. *(inferência de layout 8×8)*
- Buffer temporário `local_134`: o decompilador declara `int[16]`, mas o código usa índices até `0x38` (56); deve ser tratado como `int[64]`. *(inferência)*
- `param_3` é acessado com passo de 8 `short`s por linha/coluna: `param_3[0], [8], [16], ..., [56]`.
- Saída: 8 linhas, cada uma com 8 bytes, escritas em `param_4[row] + param_5`.

## Passo a passo
1. Calcula `iVar7 = *(int*)(param_1 + 0x120) + 0x80`, base da tabela de saída.
2. Obtém `piVar3 = *(int**)(param_2 + 0x50)`, base da tabela de quantização.
3. **Primeira passagem (colunas):**
   - Executa 8 iterações.
   - Em cada iteração, processa uma coluna de 8 coeficientes de `param_3`.
   - Se todos os coeficientes AC da coluna forem zero, aplica atalho DC-only: os 8 valores intermediários recebem `coeficiente_DC * quantização_DC * 4`.
   - Caso contrário, aplica IDCT 1D com constantes fixas (algoritmo do tipo AAN), usando produtos entre coeficientes e quantização.
   - Armazena os 8 resultados em `local_134`, na coluna correspondente.
4. **Segunda passagem (linhas):**
   - Executa 8 iterações.
   - Em cada iteração, processa uma linha de 8 valores intermediários de `local_134`.
   - Se os 7 valores AC da linha forem zero, aplica atalho DC-only: todos os 8 bytes de saída recebem o mesmo valor obtido pela tabela.
   - Caso contrário, aplica IDCT 1D, converte/clampa via tabela indexada por `(valor + 0x20000) >> 18`, e escreve 8 bytes.
   - A ordem de escrita observada é: posições `0, 7, 1, 6, 2, 5, 3, 4`.
5. Retorna sem valor.

## Chamadas importantes
- Nenhuma chamada de função externa aparece no trecho decompilado.
- Operações relevantes: leitura de tabelas, aritmética inteira fixa, deslocamentos, máscaras e escrita de bytes.

## Pseudocódigo limpo
```c
void DecodeIDCT8x8Block(Context1 *ctx1, Context2 *ctx2,
                        short *coeffs, int *rowBases, int colOffset)
{
    int *clampTable = *(int*)(ctx1 + 0x120) + 0x80; // base efetiva
    int *quantTable = *(int**)(ctx2 + 0x50);

    int temp[64]; // local_134, inferência de tamanho

    // Passagem 1: IDCT nas colunas
    for (int col = 0; col < 8; col++) {
        short *c = coeffs + col;
        int *q = quantTable + col;

        if (c[8] == 0 && c[16] == 0 && c[24] == 0 &&
            c[32] == 0 && c[40] == 0 && c[48] == 0 && c[56] == 0) {
            int dc = c[0] * q[0] * 4;
            temp[col + 0]  = dc;
            temp[col + 8]  = dc;
            temp[col + 16] = dc;
            temp[col + 24] = dc;
            temp[col + 32] = dc;
            temp[col + 40] = dc;
            temp[col + 48] = dc;
            temp[col + 56] = dc;
        } else {
            // IDCT 1D com constantes fixas (AAN), usando c[0..56] e q[0..56]
            // Resultados armazenados em temp[col], temp[col+8], ..., temp[col+56]
            ApplyIDCT1D_Column(c, q, &temp[col]);
        }
    }

    // Passagem 2: IDCT nas linhas e escrita
    for (int row = 0; row < 8; row++) {
        int *r = &temp[row * 8];
        unsigned char *out = (unsigned char*)(rowBases[row] + colOffset);

        if (r[1] == 0 && r[2] == 0 && r[3] == 0 &&
            r[4] == 0 && r[5] == 0 && r[6] == 0 && r[7] == 0) {
            unsigned char v = clampTable[(r[0] + 0x10) >> 5 & 0x3FF];
            out[0] = out[1] = out[2] = out[3] =
            out[4] = out[5] = out[6] = out[7] = v;
        } else {
            // IDCT 1D com constantes fixas (AAN)
            // Conversão/clamp via clampTable[(value + 0x20000) >> 18 & 0x3FF]
            int v0, v1, v2, v3, v4, v5, v6, v7;
            ApplyIDCT1D_Row(r, &v0, &v1, &v2, &v3, &v4, &v5, &v6, &v7);

            out[0] = clampTable[(v0 + 0x20000) >> 18 & 0x3FF];
            out[7] = clampTable[(v7 + 0x20000) >> 18 & 0x3FF];
            out[1] = clampTable[(v1 + 0x20000) >> 18 & 0x3FF];
            out[6] = clampTable[(v6 + 0x20000) >> 18 & 0x3FF];
            out[2] = clampTable[(v2 + 0x20000) >> 18 & 0x3FF];
            out[5] = clampTable[(v5 + 0x20000) >> 18 & 0x3FF];
            out[3] = clampTable[(v3 + 0x20000) >> 18 & 0x3FF];
            out[4] = clampTable[(v4 + 0x20000) >> 18 & 0x3FF];
        }
    }
}
```

*(inferência: os nomes de funções auxiliares e estruturas são reconstruções; as constantes e a ordem de escrita seguem exatamente o trecho decompilado.)*