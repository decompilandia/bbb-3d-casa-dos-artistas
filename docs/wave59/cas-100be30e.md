# Relatório de tradução — `FUN_100be30e`

## Nome provável (inferência)
`ProcessarCanaisOuBuffers` / rotina de preparação de buffers por canal.  
A função recebe um objeto principal, percorre seus canais e preenche regiões de buffer com um valor repetido, calculando também um contador de blocos no primeiro canal.

## Parâmetros
- `param_1` (`int` / ponteiro): objeto principal contendo contagem de canais, ponteiro para array de canais, divisor e ponteiro para contexto de buffers.

## Passo a passo
1. Salva o ponteiro recebido em `iVar3`.
2. Reutiliza `param_1` como índice de canal, iniciando em `0`.
3. Obtém `iVar2 = objeto[+0x184]`, interpretado como contexto/gerenciador de buffers.
4. Se `objeto[+0x24]` (contagem de canais) for maior que zero:
   - Obtém o ponteiro do primeiro canal em `objeto[+0xc4] + 0xc`.
   - Para cada canal:
     - Calcula `uVar4 = canal[+0x18] * canal[+0x00]`.
     - Calcula `local_c = uVar4 / objeto[+0x118]`.
     - Calcula `local_8 = canal[+0x20] % uVar4`.
     - Se o resto for zero, define `local_8 = uVar4`.
     - No primeiro canal (`índice == 0`), define `contexto[+0x48] = (local_8 - 1) / local_c + 1`.
     - Dobra `local_c` (`local_c *= 2`).
     - Se `local_c > 0`:
       - Resolve um ponteiro de destino a partir de `contexto[+0x38 + contexto[+0x40]*4]`, indexado pelo canal atual, somando `local_8` elementos de 4 bytes.
       - Preenche `local_c` posições consecutivas com o valor imediatamente anterior ao destino inicial.
     - Avança para o próximo canal, somando `0x15` inteiros (`0x54` bytes) ao ponteiro de canal.
     - Repete até processar todos os canais.

## Globais/estruturas (offsets observados)

### Objeto principal (`param_1`)
- `+0x24`: contagem de canais (inferência)
- `+0xc4`: ponteiro base para área de canais; o primeiro canal começa em `+0xc` (inferência)
- `+0x118`: divisor usado no cálculo de `local_c` (inferência)
- `+0x184`: ponteiro para contexto de buffers (inferência)

### Canal (stride `0x54` bytes / 21 inteiros)
- `+0x00` relativo ao canal: fator A (inferência)
- `+0x18` relativo ao canal: fator B (inferência)
- `+0x20` relativo ao canal: posição/offset usado no cálculo de `local_8` (inferência)

### Contexto de buffers (`iVar2`)
- `+0x38`: base de array de ponteiros, indexada por `+0x40` (inferência)
- `+0x40`: índice do conjunto ativo de buffers (inferência)
- `+0x48`: contador de blocos calculado no primeiro canal (inferência)

## Chamadas importantes
- Nenhuma chamada de função externa observada.
- Apenas manipulação direta de ponteiros e memória.

## Pseudocódigo limpo

```c
void FUN_100be30e(void *obj)
{
    int *canal;
    void *ctx;
    int indice = 0;

    ctx = *(void **)((char *)obj + 0x184);

    if (*(int *)((char *)obj + 0x24) <= 0)
        return;

    canal = (int *)(*(int *)((char *)obj + 0xc4) + 0xc);

    do {
        unsigned int produto = canal[6] * canal[0];
        int tamanho_bloco = (int)produto / *(int *)((char *)obj + 0x118);
        unsigned int offset = canal[8] % produto;

        if (offset == 0)
            offset = produto;

        if (indice == 0) {
            *(int *)((char *)ctx + 0x48) =
                (int)(offset - 1) / tamanho_bloco + 1;
        }

        tamanho_bloco *= 2;

        if (tamanho_bloco > 0) {
            int **conjunto_buffers =
                *(int ***)((char *)ctx + 0x38 +
                           *(int *)((char *)ctx + 0x40) * 4);

            unsigned int *destino =
                (unsigned int *)conjunto_buffers[indice] + offset;

            unsigned int valor_anterior = destino[-1];
            unsigned int *p = destino;

            do {
                *p = valor_anterior;
                p++;
                tamanho_bloco--;
            } while (tamanho_bloco != 0);
        }

        indice++;
        canal += 0x15; /* avança 0x54 bytes */
    } while (indice < *(int *)((char *)obj + 0x24));
}
```