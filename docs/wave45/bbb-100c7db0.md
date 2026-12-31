# Relatório de `FUN_100c7db0`

## Nome provável
`ExpandirBytesDeOrigemParaDestinos` (inferência: preenche buffers de destino replicando cada byte de origem por um fator lido de uma estrutura).

## Parâmetros
- `param_1`: ponteiro para objeto/contexto principal (inferência: textura/imagem/superfície).
- `param_2`: ponteiro para estrutura de metadados; usa o campo em `+0x04` como deslocamento/índice (inferência).
- `param_3`: array de ponteiros para dados de origem, um por iteração (inferência).
- `param_4`: ponteiro para contêiner cujo primeiro valor é a base de um array de ponteiros de destino; a função faz `param_4 = *param_4` antes de usar (inferência).

## Passo a passo
1. Guarda `iVar4 = param_1`.
2. Obtém a tabela base em `iVar4 + 0x1a0`.
3. Zera o índice de laço `param_1 = 0`.
4. Desreferencia `param_4`, obtendo a base do array de ponteiros de destino.
5. Calcula `iVar5 = *tabela + *(int *)(param_2 + 0x04)`, selecionando uma entrada/descritor.
6. Lê `bVar3 = *(byte *)(iVar5 + 0x8c)` e converte para `uVar8` (fator de expansão em bytes por byte de origem, inferência).
7. Lê `uVar10 = *(byte *)(iVar5 + 0x96)` (quantidade de destinos relacionados por iteração, inferência).
8. Se `*(int *)(iVar4 + 0x114) > 0`, entra no laço principal.
9. Reatribui `param_2 = param_3` (array de origens) e `local_8 = param_4` (base de destinos).
10. Para cada iteração enquanto `param_1 < *(int *)(iVar4 + 0x114)`:
    - `puVar9 = *param_2` (ponteiro de origem atual).
    - `puVar11 = *local_8` (ponteiro de destino atual).
    - `puVar6 = puVar11 + *(int *)(iVar4 + 0x5c)` (limite final do buffer de destino, inferência).
    - `param_3 = puVar11` (cursor de destino usado no preenchimento).
    - Enquanto `puVar11 < puVar6`:
      - Lê `uVar2 = *puVar9` e avança `puVar9`.
      - Se `uVar8 != 0`, preenche `uVar8` bytes em `puVar11` com o valor `uVar2`:
        - primeiro em blocos de 4 bytes, replicando `uVar2` nas 4 posições;
        - depois nos bytes restantes (`uVar8 & 3`);
        - avança `puVar11` para `param_3 + uVar8`.
    - Se `uVar10 > 1`, chama `FUN_100c23a9(param_4, param_1, param_4, param_1 + 1, uVar10 - 1, *(int *)(iVar4 + 0x5c))`.
    - Incrementa `param_1 += uVar10`.
    - Avança `param_2++`.
    - Avança `local_8 += uVar10`.
11. Retorna.

## Globais/estruturas (offsets)
- `obj + 0x5c`: `int`, usado como tamanho/limite em bytes do buffer de destino (inferência).
- `obj + 0x114`: `int`, total de iterações/entradas do laço principal (inferência).
- `obj + 0x1a0`: `int *`, base de tabela de ponteiros/estruturas (inferência).
- `metadados + 0x04`: `int`, deslocamento somado à tabela base para selecionar a entrada (inferência).
- `entrada + 0x8c`: `byte`, fator de expansão de cada byte de origem (inferência).
- `entrada + 0x96`: `byte`, quantidade de destinos relacionados processados por iteração (inferência).
- `param_3`: array de ponteiros de origem (inferência).
- `param_4`: após desreferência, base de array de ponteiros de destino (inferência).

## Chamadas importantes
- `FUN_100c23a9(param_4, param_1, param_4, param_1 + 1, uVar10 - 1, *(int *)(iVar4 + 0x5c))`: chamada auxiliar quando há mais de um destino relacionado; provavelmente copia/processa buffers adjacentes (inferência).

## Pseudocódigo limpo
```c
void FUN_100c7db0(int obj, void *metadados, void **origens, void **destinosContainer)
{
    int *tabela = *(int **)(obj + 0x1a0);
    int indice = 0;

    destinosContainer = *(void ***)destinosContainer; /* base do array de destinos */

    void *entrada = (void *)(*tabela + *(int *)((char *)metadados + 4));
    unsigned char fatorExpansao = *(unsigned char *)((char *)entrada + 0x8c);
    unsigned char qtdDestinos = *(unsigned char *)((char *)entrada + 0x96);

    if (*(int *)(obj + 0x114) > 0) {
        void **pOrigem = (void **)origens;
        void **pDestino = (void **)destinosContainer;

        do {
            unsigned char *src = (unsigned char *)*pOrigem;
            unsigned char *dst = (unsigned char *)*pDestino;
            unsigned char *fim = dst + *(int *)(obj + 0x5c);
            unsigned char *cursor = dst;

            while (cursor < fim) {
                unsigned char valor = *src++;
                if (fatorExpansao != 0) {
                    unsigned int blocos4 = fatorExpansao >> 2;
                    for (; blocos4 != 0; blocos4--) {
                        *(unsigned int *)cursor = (unsigned int)valor
                                                | ((unsigned int)valor << 8)
                                                | ((unsigned int)valor << 16)
                                                | ((unsigned int)valor << 24);
                        cursor += 4;
                    }
                    unsigned int resto = fatorExpansao & 3;
                    for (; resto != 0; resto--) {
                        *cursor = valor;
                        cursor++;
                    }
                    cursor = dst + fatorExpansao; /* avança para o próximo bloco de destino */
                    /* observação: no código original, o cursor é recalculado a partir de param_3 */
                }
            }

            if (qtdDestinos > 1) {
                FUN_100c23a9(destinosContainer, indice, destinosContainer,
                              indice + 1, qtdDestinos - 1, *(int *)(obj + 0x5c));
            }

            indice += qtdDestinos;
            pOrigem++;
            pDestino += qtdDestinos;
        } while (indice < *(int *)(obj + 0x114));
    }
}
```