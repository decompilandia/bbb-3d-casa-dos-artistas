# Relatório de função decompilada

## Nome provável
`___timet_from_ft` — conversão interna de `FILETIME` (64 bits) para `time_t` (CRT do Visual Studio 2003). (inferência)

## Parâmetros
- `param_1` (`int *`): ponteiro para um `FILETIME` (dois `DWORD`/`int` de 32 bits, little-endian). Representa instante em UTC com resolução de 100 ns.

## Passo a passo
1. Verifica se o `FILETIME` de entrada é não-nulo (pelo menos um dos dois `int` != 0). Se for zero, retorna `-1` (`0xffffffff`).
2. Chama a função indireta `DAT_100d1090` (inferência: `FileTimeToLocalFileTime`) passando o `FILETIME` de entrada e um buffer local de 8 bytes (`local_c`), convertendo UTC → hora local.
3. Se a conversão falhar (retorno 0), retorna `-1`.
4. Chama a função indireta `DAT_100d1094` (inferência: `FileTimeToSystemTime`) sobre o buffer local, preenchendo os campos de `SYSTEMTIME` em `local_1c..local_10`.
5. Se falhar, retorna `-1`.
6. Chama `FUN_1008055a` com ano, mês, dia, hora, minuto, segundo e `-1` (inferência: parâmetro de DST/ajuste), convertendo os componentes para `time_t`.
7. Retorna o `time_t` resultante; em qualquer falha, `-1`.

## Globais / estruturas (offsets)
- `DAT_100d1090` (ponteiro de função): provável `FileTimeToLocalFileTime` (kernel32). (inferência)
- `DAT_100d1094` (ponteiro de função): provável `FileTimeToSystemTime` (kernel32). (inferência)
- `FUN_1008055a`: auxiliar interna do CRT que monta `time_t` a partir de componentes de data/hora. (inferência)
- Estrutura de entrada: `FILETIME` = `{ dwLowDateTime, dwHighDateTime }` (offsets 0 e 4).
- Buffer `local_c[8]`: `FILETIME` local intermediário.
- Campos `SYSTEMTIME` (16 bits cada): `local_1c`=wYear, `local_1a`=wMonth, `local_16`=wDay, `local_14`=wHour, `local_12`=wMinute, `local_10`=wSecond. (inferência; wDayOfWeek e wMilliseconds não usados)

## Chamadas importantes
- `DAT_100d1090` → conversão UTC→local (inferência).
- `DAT_100d1094` → decomposição em `SYSTEMTIME` (inferência).
- `FUN_1008055a(..., 0xffffffff)` → montagem do `time_t` (inferência).

## Pseudocódigo limpo

```c
time_t __timet_from_ft(FILETIME *ft)
{
    FILETIME localFt;
    SYSTEMTIME st;

    if (ft->dwLowDateTime == 0 && ft->dwHighDateTime == 0)
        return (time_t)-1;

    if (!FileTimeToLocalFileTime(ft, &localFt))   // DAT_100d1090 (inferência)
        return (time_t)-1;

    if (!FileTimeToSystemTime(&localFt, &st))     // DAT_100d1094 (inferência)
        return (time_t)-1;

    return make_time_t(st.wYear, st.wMonth, st.wDay,
                       st.wHour, st.wMinute, st.wSecond,
                       -1);                      // FUN_1008055a (inferência)
}
```