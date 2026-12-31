# Relatório de tradução da função `FUN_100aeaf3`

## Nome provável (inferência)

`GerarBufferFloatDeRuidoOuTransformacao` — função que aloca e preenche um buffer de `float` com valores gerados por ruído/transformação, em dois modos distintos.

## Assinatura observada

```c
int FUN_100aeaf3(int *param_1, int param_2, int *param_3)
```

- `param_1`: ponteiro para estrutura descritora (inferência).
- `param_2`: quantidade de linhas/destinos reservados no buffer de saída (inferência).
- `param_3`: ponteiro opcional para mapa de linhas de destino (inferência); pode ser `NULL`.

## Parâmetros e retorno

- Retorno: ponteiro para buffer alocado de `float`, ou `0` se o modo não for `1` nem `2`.
- O buffer tem tamanho `param_1[0] * param_2 * 4` bytes, ou seja, `param_1[0] * param_2` floats (inferência).

## Estrutura acessada por `param_1` (offsets em bytes)

| Offset | Campo usado como | Interpretação provável (inferência) |
|---:|---|---|
| `+0` | `param_1[0]` | largura / número de colunas por linha |
| `+4` | `param_1[1]` | altura / número de linhas de entrada |
| `+8` | `param_1[2]` | ponteiro para máscara/array de ativação por linha |
| `+12` | `param_1[3]` | modo: `1` ou `2` |
| `+20` | `param_1[5]` | parâmetro numérico passado para `FUN_100ae8e1` |
| `+28` | `param_1[7]` | flag de acumulação: se diferente de zero, mantém valor anterior |
| `+32` | `param_1[8]` | ponteiro para array de inteiros de origem, usado no modo 2 |

## Passo a passo

1. Guarda `param_1` em `piVar2`.
2. Inicializa contador de linhas processadas `local_8 = 0`.
3. Se `param_1[3]` não for `1` nem `2`, retorna `0`.
4. Calcula:
   - `fVar7 = FUN_100ae8e1()` (inferência: valor base).
   - `fVar8 = FUN_100ae8e1(param_1[5])` (inferência: fator de escala).
5. Aloca buffer `iVar3` com `FUN_10091c33(0, param_1[0] * param_2 * 4, string_de_debug, 0xbd)`.
6. Se modo for `1`:
   - Chama `FUN_100aea8d()` (inferência: inicialização/semente).
   - Para cada linha `i` de `0` até `param_1[1] - 1`:
     - Se `param_3 == NULL` ou `param_1[2][i] != 0`:
       - Reinicia acumulador `local_18 = 0.0`.
       - Para cada coluna `j` de `0` até `param_1[0] - 1`:
         - `fVar9 = FUN_100ca74f() * fVar8 + local_18 + fVar7`.
         - Se `param_1[7] != 0`, atualiza `local_18 = fVar9`.
         - Determina linha de destino:
           - se `param_3 == NULL`: `local_8`;
           - senão: `*param_3` atual.
         - Escreve `fVar9` em `buffer[param_1[0] * linha_destino + j]`.
       - Incrementa `local_8`.
       - Avança ponteiro em `param_3`, se aplicável.
7. Se modo for `2`:
   - Para cada linha `i` de `0` até `param_1[1] - 1`:
     - Se `param_3 == NULL` ou `param_1[2][i] != 0`:
       - Reinicia acumulador `local_c = 0`.
       - Para cada coluna `j` de `0` até `param_1[0] - 1`:
         - Lê inteiro de `param_1[8][param_1[0] * i + j]`.
         - `fVar9 = FUN_100ca74f((double)inteiro) * fVar8 + local_c + fVar7`.
         - Se `param_1[7] != 0`, atualiza `local_c = fVar9`.
         - Determina linha de destino:
           - se `param_3 == NULL`: `local_8`;
           - senão: valor atual apontado por `param_3`.
         - Escreve `fVar9` em `buffer[param_1[0] * linha_destino + j]`.
       - Incrementa `local_8`.
       - Avança ponteiro em `param_3`, se aplicável.
8. Retorna `iVar3`.

## Chamadas importantes

- `FUN_100ae8e1`: chamada sem argumento e com `param_1[5]`; inferência: geração/obtenção de valores base e escala.
- `FUN_100aea8d`: chamada apenas no modo 1; inferência: inicialização de gerador/estado.
- `FUN_10091c33`: alocação de memória com informações de debug (`arquivo`, linha `0xbd`).
- `FUN_100ca74f`: no modo 1 sem argumento; no modo 2 recebe `double` derivado de inteiro; inferência: função numérica/geradora de ruído ou transformação.

## Observações

- `param_3` funciona como mapa opcional de linhas de destino: se `NULL`, as linhas ativas são compactadas em `local_8`; caso contrário, usa índices fornecidos.
- A máscara em `param_1[2]` permite pular linhas inativas.
- O flag em `param_1[7]` ativa acumulação sequencial por linha.
- Há risco de escrita fora do buffer se o número de linhas processadas exceder `param_2`, mas isso é comportamento do código original (inferência).

## Pseudocódigo limpo

```c
float* GerarBufferFloatDeRuidoOuTransformacao(
    Descritor* desc,
    int linhasSaida,
    int* mapaLinhas
) {
    if (desc->modo != 1 && desc->modo != 2)
        return NULL;

    float base = FUN_100ae8e1();
    float escala = FUN_100ae8e1(desc->param5);

    float* saida = (float*)FUN_10091c33(
        0,
        desc->largura * linhasSaida * sizeof(float),
        "C:\\dev\\fmod360src\\ogg_vorbis\\...",
        0xbd
    );

    int processadas = 0;
    int* pMapa = mapaLinhas;

    if (desc->modo == 1) {
        FUN_100aea8d();

        for (int linha = 0; linha < desc->altura; linha++) {
            if (mapaLinhas == NULL || desc->mascara[linha] != 0) {
                float acumulador = 0.0f;

                for (int col = 0; col < desc->largura; col++) {
                    float valor = FUN_100ca74f() * escala + acumulador + base;

                    if (desc->acumular)
                        acumulador = valor;

                    int linhaDestino = (mapaLinhas == NULL) ? processadas : *pMapa;
                    saida[desc->largura * linhaDestino + col] = valor;
                }

                processadas++;
                if (mapaLinhas != NULL)
                    pMapa++;
            }
        }
    } else if (desc->modo == 2) {
        for (int linha = 0; linha < desc->altura; linha++) {
            if (mapaLinhas == NULL || desc->mascara[linha] != 0) {
                float acumulador = 0.0f;

                for (int col = 0; col < desc->largura; col++) {
                    int entrada = desc->origem[desc->largura * linha + col];

                    float valor = FUN_100ca74f((double)entrada) * escala
                                 + acumulador + base;

                    if (desc->acumular)
                        acumulador = valor;

                    int linhaDestino;
                    if (mapaLinhas == NULL)
                        linhaDestino = processadas;
                    else
                        linhaDestino = *pMapa;

                    saida[desc->largura * linhaDestino + col] = valor;
                }

                processadas++;
                if (mapaLinhas != NULL)
                    pMapa++;
            }
        }
    }

    return saida;
}
```