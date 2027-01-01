# FUN_100c7e9a — provável rotina de cópia/expansão horizontal de linhas (inferência)

## Assinatura observada

```c
void FUN_100c7e9a(int param_1, undefined4 param_2, int param_3, undefined4 *param_4)
```

## Parâmetros

- `param_1`: ponteiro para uma estrutura/objeto que contém campos usados em `+0x5c` e `+0x114`.
- `param_2`: parâmetro presente na assinatura, mas **não utilizado** no corpo da função (inferência: pode ser formato, pitch ou valor reservado não usado nesta rotina).
- `param_3`: base de um array paralelo de ponteiros de linhas de origem (inferência).
- `param_4`: ponteiro para uma variável que contém a base de um array de ponteiros de linhas de destino; a função lê `*param_4`.

## Campos/estruturas observados

- `param_1 + 0x5c`: `int`, usado como limite final do ponteiro de destino da linha (inferência: largura em bytes da linha de destino).
- `param_1 + 0x114`: `int`, usado como quantidade de linhas/iterações do loop externo (inferência: altura).

## Passo a passo

1. Lê o array de linhas de destino: `puVar4 = *param_4`.
2. Reutiliza `param_4` como contador de linhas, iniciando em `0`.
3. Se `*(param_1 + 0x114) > 0`:
   1. Ajusta `param_3` subtraindo a base do array de destino, permitindo indexação paralela entre origem e destino.
   2. Para cada linha, de `0` até `*(param_1 + 0x114) - 1`:
      - `puVar2 = arrayDestino[linha]`
      - `puVar5 = arrayOrigem[linha]`
      - `puVar3 = puVar2 + *(param_1 + 0x5c)`
      - Enquanto `puVar2 < puVar3`:
        - lê um byte de `puVar5`
        - avança `puVar5`
        - escreve esse byte em `*puVar2`
        - escreve o mesmo byte em `puVar2[1]`
        - avança `puVar2` em 2 bytes
      - incrementa o contador de linhas
      - avança o ponteiro do array de destino
4. Retorna.

## Chamadas importantes

- Nenhuma chamada de função aparece no corpo decompilado.
- A rotina parece ser uma operação direta de memória/blit (inferência).

## Pseudocódigo limpo

```c
void FUN_100c7e9a(void *obj,
                   unused_param,
                   unsigned char **srcRows,
                   unsigned char ***pDstRows)
{
    unsigned char **dstRows = *pDstRows;
    int height = *(int *)((char *)obj + 0x114);   // inferência
    int dstLineWidth = *(int *)((char *)obj + 0x5c); // inferência

    for (int row = 0; row < height; row++) {
        unsigned char *dst = dstRows[row];
        unsigned char *src = srcRows[row];          // inferência de indexação paralela
        unsigned char *end = dst + dstLineWidth;

        while (dst < end) {
            unsigned char value = *src++;
            *dst++ = value;
            *dst++ = value;
        }
    }
}
```