# Relatório de `FUN_100c0dfb`

## Nome provável
Rotina interna de ampliação 2x de imagem/buffer de pixels (inferência), possivelmente `ScaleImage2x` ou equivalente de redimensionamento por fator 2.

## Assinatura inferida
```c
void scale_2x_like(
    void *param_1,   // estrutura de destino; campo +0x114 = quantidade de linhas de destino
    void *param_2,   // estrutura de origem; campo +0x28 = largura em pixels
    void *param_3,   // tabela de ponteiros de linhas de origem, stride 4 bytes
    int  *param_4    // ponteiro para tabela/cabeçalho de linhas de destino; *param_4 = tabela de ponteiros de destino
);
```

## Parâmetros
- `param_1`: objeto/estrutura associada ao destino; `*(int *)(param_1 + 0x114)` é usado como limite de linhas de destino a gerar.
- `param_2`: objeto/estrutura associada à origem; `*(int *)(param_2 + 0x28)` é usado como largura da origem.
- `param_3`: base de uma tabela de ponteiros de linhas de origem; cada entrada tem 4 bytes.
- `param_4`: ponteiro para uma estrutura/cabeçalho cujo primeiro campo aponta para a tabela de ponteiros de linhas de destino (inferência).

## Passo a passo
1. Lê `iVar2 = *param_4`, ou seja, o ponteiro da tabela de linhas de destino.
2. Inicializa `local_10 = 0` (contador de linhas de destino já geradas) e `local_8 = 0` (índice da linha de origem atual).
3. Enquanto `local_10 < *(int *)(param_1 + 0x114)`:
   1. Obtém `puVar1 = param_3 + local_8 * 4`, apontando para a entrada da linha de origem atual.
   2. Obtém `piVar4 = iVar2 + local_10 * 4`, apontando para a entrada da próxima linha de destino.
   3. Executa duas passagens (`param_4` reutilizado como contador 0 e 1):
      - Passagem 0: `pbVar8 = linha atual de origem`; `pbVar10 = linha anterior de origem` (`puVar1[-1]`).
      - Passagem 1: `pbVar8 = linha atual de origem`; `pbVar10 = linha posterior de origem` (`param_3 + 4 + local_8 * 4`).
      - Em ambas, combina verticalmente os pixels com peso 3 para a linha atual e 1 para a vizinha: `iVar = atual*3 + vizinha`.
      - Gera uma linha de destino com o dobro da largura, aplicando interpolação horizontal entre valores combinados adjacentes.
      - Incrementa `local_10` e avança o ponteiro de destino.
   4. Incrementa `local_8`, passando para a próxima linha de origem.
4. Retorna sem chamadas de função.

## Globais / estruturas / offsets
- `param_1 + 0x114`: `int`, quantidade total de linhas de destino a processar (inferência).
- `param_2 + 0x28`: `int`, largura da origem em pixels (inferência).
- `param_3 + local_8 * 4`: ponteiro de 4 bytes para linha de origem atual.
- `param_3 + (local_8 - 1) * 4`: ponteiro de 4 bytes para linha de origem anterior, usado na primeira passagem.
- `param_3 + (local_8 + 1) * 4`: ponteiro de 4 bytes para linha de origem posterior, usado na segunda passagem.
- `*param_4`: ponteiro para tabela de ponteiros de linhas de destino, com stride de 4 bytes.
- Nenhuma variável global explícita é usada.

## Chamadas importantes
Nenhuma. A função é composta apenas por aritmética inteira, leituras de memória e escritas em buffers de destino.

## Pseudocódigo limpo
```c
void scale_2x_like(void *param_1, void *param_2, void *param_3, int *param_4)
{
    int dst_row_count = *(int *)(param_1 + 0x114);
    int *dst_row_table = *(int **)param_4;   // inferência

    int dst_row = 0;
    int src_row = 0;

    while (dst_row < dst_row_count) {
        unsigned char **src_ptr = (unsigned char **)(param_3 + src_row * 4);
        unsigned char *src_cur = *src_ptr;

        for (int pass = 0; pass < 2; pass++) {
            unsigned char *src_nbr;

            if (pass == 0) {
                src_nbr = *(unsigned char **)(param_3 + (src_row - 1) * 4);
            } else {
                src_nbr = *(unsigned char **)(param_3 + (src_row + 1) * 4);
            }

            unsigned char *out = *(unsigned char **)(dst_row_table + dst_row * 4);
            dst_row++;

            int width = *(int *)(param_2 + 0x28);

            int prev = src_cur[0] * 3 + src_nbr[0];
            int curr = src_cur[1] * 3 + src_nbr[1];

            *out++ = (unsigned char)((prev * 4 + 8) >> 4);

            src_cur += 2;
            src_nbr += 2;

            *out++ = (unsigned char)((prev * 3 + 7 + curr) >> 4);

            for (int i = 0; i < width - 2; i++) {
                int next = src_cur[0] * 3 + src_nbr[0];

                *out++ = (unsigned char)((curr * 3 + 8 + prev) >> 4);

                src_cur++;
                src_nbr++;

                *out++ = (unsigned char)((curr * 3 + 7 + next) >> 4);

                prev = curr;
                curr = next;
            }

            *out++ = (unsigned char)((curr * 3 + 8 + prev) >> 4);
            *out   = (unsigned char)((curr * 4 + 7) >> 4);
        }

        src_row++;
    }
}
```