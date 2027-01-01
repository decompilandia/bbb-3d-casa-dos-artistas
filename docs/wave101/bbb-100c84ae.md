# Relatório de tradução — `FUN_100c84ae`

## Nome provável (inferência)

`ConverterLinhas8BitParaRGB24` / rotina de expansão de luminância 8-bit para canais RGB triplicados.

## Assinatura observada

```c
void FUN_100c84ae(
    int param_1,
    int *param_2,
    int param_3,
    undefined4 *param_4,
    int param_5
);
```

## Parâmetros

| Parâmetro | Tipo observado | Papel inferido |
|---|---|---|
| `param_1` | `int` (ponteiro/objeto) | Estrutura cujo campo em `+0x5c` fornece a quantidade de bytes a processar por linha/iteração. |
| `param_2` | `int *` | Ponteiro para uma base de array de ponteiros/inteiros de origem; `*param_2` é a base do array. |
| `param_3` | `int` | Índice inicial no array de origem, em unidades de `int`; internamente é convertido para offset em bytes (`<< 2`). |
| `param_4` | `undefined4 *` | Array de ponteiros de destino; cada elemento é consumido como destino da linha atual. |
| `param_5` | `int` | Número de iterações/linhas a processar; a função só executa se for maior que zero. |

## Passo a passo

1. Lê `uVar2 = *(uint *)(param_1 + 0x5c)`, interpretado como contagem de bytes por linha/iteração.
2. Verifica se `param_5 > 0` por meio de `param_5 - 1 >= 0`.
3. Converte `param_3` de índice para offset em bytes (`param_3 <<= 2`).
4. Para cada uma das `param_5` iterações:
   - Zera o contador de bytes `uVar5`.
   - Obtém o ponteiro de origem da linha atual:
     - `iVar3 = *(int *)(*param_2 + param_3)`.
   - Obtém o ponteiro de destino atual:
     - `puVar4 = (undefined1 *)*param_4`.
   - Avança o índice de origem em 4 bytes:
     - `param_3 += 4`.
   - Avança para o próximo ponteiro de destino:
     - `param_4++`.
   - Se `uVar2 != 0`, para cada byte da origem:
     - Lê um byte `uVar1` de `iVar3 + uVar5`.
     - Escreve o mesmo valor em três posições consecutivas do destino:
       - `*puVar4 = uVar1`
       - `puVar4[1] = uVar1`
       - `puVar4[2] = uVar1`
     - Avança o destino em 3 bytes.
     - Incrementa o contador de bytes.
   - Decrementa `param_5` e repete até zerar.

## Globais / estruturas / offsets

- `param_1 + 0x5c`: campo usado como contagem de bytes por iteração (inferência: largura ou tamanho de linha).
- `*param_2`: base de array de ponteiros/inteiros de origem.
- `param_4`: array de ponteiros de destino, consumida sequencialmente.
- Nenhuma variável global explícita é referenciada no código.
- Nenhuma chamada de função é realizada.

## Chamadas importantes

- Nenhuma chamada de função importante; a rotina opera apenas por acesso direto à memória.

## Pseudocódigo limpo

```c
void ConverterLinhas8BitParaRGB24(
    void *objeto,
    int **fontesBase,
    int indiceInicial,
    void **destinos,
    int quantidadeLinhas
)
{
    uint bytesPorLinha = *(uint *)((char *)objeto + 0x5c);

    if (quantidadeLinhas <= 0)
        return;

    indiceInicial <<= 2; /* converte índice em offset de bytes */

    do {
        uint i = 0;
        unsigned char *origem = (unsigned char *)((*fontesBase)[indiceInicial / 4]);
        unsigned char *destino = (unsigned char *)*destinos;

        indiceInicial += 4;
        destinos++;

        if (bytesPorLinha != 0) {
            do {
                unsigned char valor = origem[i];
                destino[0] = valor;
                destino[1] = valor;
                destino[2] = valor;
                destino += 3;
                i++;
            } while (i < bytesPorLinha);
        }

        quantidadeLinhas--;
    } while (quantidadeLinhas != 0);
}
```

## Observações

- A função parece converter cada byte de origem em três bytes idênticos no destino, compatível com expansão de um canal 8-bit para RGB 24-bit (inferência).
- O campo em `param_1 + 0x5c` controla quantos bytes são copiados/expandidos por linha (inferência).
- `param_3` é tratado como índice de array de `int`, não como offset direto inicialmente.