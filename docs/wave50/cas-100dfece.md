# Relatório de função `FUN_100dfece`

## Nome provável
`AtualizarPanOuModulacao` / `UpdatePanEnvelope` — **(inferência)**, com base no cálculo de forma de onda, escala, ajuste contra valor atual e marcação de flag de alteração.

## Parâmetros
- `param_1`: ponteiro para uma estrutura de controle/envelope **(inferência)**.

## Passo a passo
1. Lê o modo em `param_1 + 0x75` e o ponteiro alvo em `param_1 + 0x10` (`iVar2`).
2. Gera um valor base em `iVar2 + 0x38` conforme o modo:
   - `0` ou `3`: consulta a tabela global `DAT_10123930` usando `param_1 + 0x5c` como índice, interpretando o byte como `signed char`.
   - `1`: calcula forma triangular: `(0x80 - fase) >> 1`.
   - `2`: forma quadrada: `+0x40` se fase `< 0x80`, senão `-0x40` (`0xffffffc0`).
   - outro modo: não recalcula o valor base; segue para a escala usando o valor já presente em `iVar2 + 0x38`.
3. Escala o valor por `param_1 + 0x61`: `valor = (byte_amplitude * valor) >> 5`.
4. Ajusta o resultado contra o valor atual em `iVar2 + 0x2c`:
   - Se a fase for negativa: se `atual - ajuste < 0`, limita `ajuste = atual`; depois nega `ajuste`.
   - Caso contrário: se `ajuste + atual > 0x40`, limita `ajuste = 0x40 - atual`.
5. Avança a fase em `param_1 + 0x5c` somando `param_1 + 0x60`; se ultrapassar `0xFF`, subtrai `0x100` (wrap em 256).
6. Marca o bit `0x04` em `iVar2 + 0x20`.

## Globais e estruturas (offsets)

### Estrutura apontada por `param_1` (inferência)
- `+0x10`: ponteiro para estrutura alvo (`iVar2`).
- `+0x5c`: fase/posição da forma de onda (`int`).
- `+0x60`: incremento da fase (`byte`).
- `+0x61`: amplitude/fator de escala (`byte`).
- `+0x75`: tipo de forma de onda (`char`).

### Estrutura apontada por `iVar2` (inferência)
- `+0x20`: flags (`byte`); bit `0x04` indica alteração.
- `+0x2c`: valor atual (`short` na comparação; a atribuição aparece como inteiro, possível artefato de decompilação).
- `+0x38`: valor calculado/ajuste (`int`).

### Global
- `DAT_10123930`: tabela de bytes interpretados como `signed char`, usada como forma de onda para modos `0` e `3` **(inferência)**.

## Chamadas importantes
- Nenhuma chamada de função externa identificada no trecho.
- Apenas acesso a memória, aritmética e manipulação de flags.

## Pseudocódigo limpo

```c
void UpdatePanEnvelope(void *param_1) // nome inferido
{
    char mode = *(char *)(param_1 + 0x75);
    void *target = *(void **)(param_1 + 0x10);

    int phase = *(int *)(param_1 + 0x5c);
    int value;

    if (mode == 0 || mode == 3) {
        value = (signed char)DAT_10123930[phase];
    } else if (mode == 1) {
        value = (0x80 - phase) >> 1;
    } else if (mode == 2) {
        if (phase < 0x80) {
            *(int *)(target + 0x38) = 0x40;
        } else {
            *(int *)(target + 0x38) = -0x40; // 0xffffffc0
        }
        // segue para a escala abaixo
    } else {
        // mantém valor existente em target + 0x38
    }

    if (mode != 2) {
        *(int *)(target + 0x38) = value;
    }

    // Escala pela amplitude
    value = ((unsigned char)*(unsigned char *)(param_1 + 0x61) *
             *(int *)(target + 0x38)) >> 5;
    *(int *)(target + 0x38) = value;

    int current = *(int *)(target + 0x2c); // campo tratado como short na comparação

    if (phase < 0) {
        if ((short)(current - value) < 0) {
            *(int *)(target + 0x38) = current;
            value = current;
        }
        *(int *)(target + 0x38) = -value;
    } else if (value + current > 0x40) {
        *(int *)(target + 0x38) = 0x40 - current;
    }

    // Avança fase com wrap em 256
    phase += *(unsigned char *)(param_1 + 0x60);
    if (phase > 0xFF) {
        phase -= 0x100;
    }
    *(int *)(param_1 + 0x5c) = phase;

    // Marca flag de alteração
    *(unsigned char *)(target + 0x20) |= 0x04;
}
```