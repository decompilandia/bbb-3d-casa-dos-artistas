# Relatório de `FUN_100a4a8a`

## Nome provável
`ConverterDataHoraParaTimestamp` (inferência) — converte componentes de data/hora em um timestamp inteiro, com ajuste opcional de horário de verão/fuso.

## Parâmetros (inferência)
| Parâmetro | Uso provável |
|---|---|
| `param_1` | Ano (`1970..2038`, pois `param_1 - 1900` deve estar em `70..138`) |
| `param_2` | Mês, provavelmente **1-based** (1..12), usado em tabela de dias acumulados |
| `param_3` | Dia do mês, provavelmente **1-based** |
| `param_4` | Hora |
| `param_5` | Minuto |
| `param_6` | Segundo de entrada; também recebe o resultado final |
| `param_7` | Flag de horário de verão: `1` = aplicar ajuste, `-1` = detectar automaticamente, `0` = não aplicar |

## Passo a passo
1. Calcula `uVar2 = param_1 - 0x76c` (`ano - 1900`).
2. Valida o ano: se `uVar2 < 0x46` ou `uVar2 > 0x8a`, retorna `-1` em `param_6`.
3. Obtém dias acumulados do mês: `param_3 = MEM_monthDays[param_2] + param_3`.
4. Se o ano for bissexto (`(uVar2 & 3) == 0`) e `param_2 > 2`, adiciona 1 dia.
5. Chama `FUN_100a42e0()` (inferência: atualiza/consulta estado de fuso horário).
6. Preenche campos locais usados depois:
   - `local_20 = param_4` (hora)
   - `local_18 = param_2 - 1` (mês 0-based, inferência)
   - `local_14 = uVar2` (ano - 1900)
   - `local_c = param_3` (dia acumulado do ano)
7. Calcula o timestamp base:
   ```
   ((hora + (anoOff*365 + diaDoAno + ((ano-1901)>>2))*24)*60 + minuto)*60
   + DAT_10116ca0 + 0x7c558180 + segundo
   ```
8. Se `param_7 == 1`, ou se `param_7 == -1`, `DAT_10116ca4 != 0` e `FUN_100a4595(local_28) != 0`, adiciona `DAT_10116ca8`.
9. Retorna `param_6`.

## Globais / estruturas / offsets
- `0x76c` = `1900`: base para cálculo do ano.
- `0x76d` = `1901`: usado no cálculo de anos bissextos.
- `0x16d` = `365`: dias por ano.
- `0x18` = `24`: horas por dia.
- `0x3c` = `60`: minutos/segundos por unidade.
- `0x7c558180`: constante de ajuste de época/fuso (inferência).
- `DAT_101176d4`: tabela de dias acumulados por mês, indexada por `param_2`.
- `DAT_10116ca0`: offset global adicionado ao resultado (inferência: base de época/fuso).
- `DAT_10116ca4`: flag global; se diferente de zero, permite detecção automática de horário de verão.
- `DAT_10116ca8`: ajuste em segundos aplicado em caso de horário de verão (inferência).
- `local_28[8]`: buffer/estrutura passada para `FUN_100a4595`; campos adjacentes (`local_20`, `local_18`, `local_14`, `local_c`) são preenchidos antes da chamada (inferência de layout).

## Chamadas importantes
- `FUN_100a42e0()`: chamada sem argumentos; provavelmente inicializa ou atualiza dados de fuso horário (inferência).
- `FUN_100a4595(local_28)`: retorna valor não zero se a data estiver em horário de verão (inferência).

## Pseudocódigo limpo
```c
int ConverterDataHoraParaTimestamp(int ano, int mes, int dia, int hora,
                                 int minuto, int segundo, int isDst)
{
    uint anoOff = ano - 1900;

    if (anoOff < 0x46 || anoOff > 0x8a) {
        return -1;
    }

    int diaDoAno = TABELA_DIAS_MES[mes] + dia;

    if ((anoOff & 3) == 0 && mes > 2) {
        diaDoAno += 1; // ano bissexto
    }

    FUN_100a42e0();

    /* Estrutura usada para teste de horário de verão (layout inferido) */
    struct {
        unsigned char buf[8];
        int hora;
        int mesZeroBased;
        uint anoOff;
        int diaDoAno;
    } infoDst;

    infoDst.hora = hora;
    infoDst.mesZeroBased = mes - 1;
    infoDst.anoOff = anoOff;
    infoDst.diaDoAno = diaDoAno;

    int timestamp = ((hora +
                     (anoOff * 365 + diaDoAno + ((ano - 1901) >> 2)) * 24) * 60 +
                    minuto) * 60 +
                   DAT_10116ca0 + 0x7c558180 + segundo;

    if (isDst == 1 ||
        (isDst == -1 && DAT_10116ca4 != 0 &&
         FUN_100a4595(&infoDst) != 0)) {
        timestamp += DAT_10116ca8;
    }

    return timestamp;
}
```