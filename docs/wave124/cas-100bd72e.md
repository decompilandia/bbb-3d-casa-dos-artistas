# Relatório de função decompilada

## Nome provável
`FUN_100bd72e` — provável rotina de preenchimento de posições de vértices em uma superfície/malha (inferência).

## Parâmetros
- `param_1`: ponteiro para objeto/malha de destino ou contêiner principal (inferência).
- `param_2`: ponteiro para superfície/estrutura associada que receberá o buffer (inferência).
- `param_3`: ponteiro para dados de origem, provavelmente array de floats com `param_4 * 3` elementos (inferência).
- `param_4`: quantidade de vértices a processar (inferência).

## Passo a passo
1. Verifica se `param_1` e `param_2` são não nulos.
2. Chama `FUN_100b5da1(param_1, param_2, 0x1000, 0)`, provavelmente preparando/associando `param_2` a `param_1` com flags `0x1000` (inferência).
3. Aloca/obtém um buffer com `FUN_100b5c80(param_1, param_4, 3)`, provavelmente para `param_4` elementos com 3 componentes (inferência).
4. Armazena o ponteiro retornado em `param_1 + 0x114`.
5. Copia `param_4 * 3` elementos de `param_3` para o buffer recém-obtido via `FUN_10099c40`.
6. Copia o mesmo ponteiro de buffer para `param_2 + 0x10`.
7. Armazena `param_4` como `short` em `param_1 + 0x118`.
8. Define o bit `0x10` em `param_2 + 0xb9`.
9. Define o bit `0x8` em `param_2 + 0x08`.
10. Armazena `param_4` como `short` em `param_2 + 0x14`.

## Globais/estruturas (offsets)
- `param_1 + 0x114`: ponteiro para buffer alocado/obtido (inferência).
- `param_1 + 0x118`: `short` com quantidade de vértices (inferência).
- `param_2 + 0x08`: campo de flags `uint`, bit `0x8` é ativado (inferência).
- `param_2 + 0x10`: ponteiro para o mesmo buffer de vértices (inferência).
- `param_2 + 0x14`: `short` com quantidade de vértices (inferência).
- `param_2 + 0xb9`: byte de flags, bit `0x10` é ativado (inferência).

## Chamadas importantes
- `FUN_100b5da1(param_1, param_2, 0x1000, 0)` — preparação/associação com flags (inferência).
- `FUN_100b5c80(param_1, param_4, 3)` — alocação/obtenção de buffer para `param_4` elementos de 3 componentes (inferência).
- `FUN_10099c40(buffer, param_3, param_4 * 3)` — cópia de `param_4 * 3` elementos da origem para o buffer (inferência).

## Pseudocódigo limpo
```c
void FUN_100bd72e(int param_1, int param_2, void *param_3, int param_4)
{
    void *buffer;

    if (param_1 != 0 && param_2 != 0) {
        FUN_100b5da1(param_1, param_2, 0x1000, 0);

        buffer = FUN_100b5c80(param_1, param_4, 3);
        *(void **)(param_1 + 0x114) = buffer;

        FUN_10099c40(buffer, param_3, param_4 * 3);

        *(void **)(param_2 + 0x10) = *(void **)(param_1 + 0x114);
        *(short *)(param_1 + 0x118) = (short)param_4;

        *(unsigned char *)(param_2 + 0xb9) |= 0x10;
        *(unsigned int *)(param_2 + 0x08) |= 0x8;
        *(short *)(param_2 + 0x14) = (short)param_4;
    }
}
```