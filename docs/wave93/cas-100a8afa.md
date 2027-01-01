# Relatório de função decompilada

## Nome provável
`FUN_100a8afa` — provável rotina de liberação/invalidação de entrada em tabela de handles/objetos (inferência).

## Parâmetros
- `param_1` (`uint`): índice/identificador do handle a ser liberado.

## Retorno
- `0` em caso de sucesso.
- `0xffffffff` (`-1`) em caso de erro (handle inválido, inativo ou fora do limite).

## Passo a passo
1. Verifica se `param_1` é menor que `DAT_1016a5a0`, limite aparente da tabela.
2. Calcula o deslocamento dentro do bloco: `(param_1 & 0x1f) * 0x24`.
3. Obtém o ponteiro do bloco correspondente em `DAT_1016a4a0`, usando `param_1 >> 5`.
4. Soma o deslocamento para acessar a entrada.
5. Verifica se a entrada está ativa: o bit 0 do byte no deslocamento `+4` deve estar ligado.
6. Verifica se o primeiro campo da entrada não é `-1`.
7. Se ambas as condições forem verdadeiras:
   - Se `DAT_10133304 == 1` e `param_1` for `0`, `1` ou `2`, chama a função apontada por `DAT_10100220` com códigos `-10`, `-11` ou `-12`, respectivamente, e segundo argumento `0`.
   - Define o primeiro campo da entrada como `-1`, invalidando-a.
   - Retorna `0`.
8. Se o handle for inválido, inativo ou fora do limite:
   - Define `*errno` (inferência) como `9`.
   - Define `*_doserrno` (inferência) como `0`.
   - Retorna `-1`.

## Globais / estruturas
- `DAT_1016a5a0`: limite aparente da tabela de handles.
- `DAT_1016a4a0`: array de ponteiros para blocos de entradas; cada bloco contém 32 entradas.
- Cada entrada tem tamanho `0x24` (36 bytes).
- Campo em deslocamento `0`: valor/identificador da entrada; `-1` indica entrada livre/inválida.
- Byte em deslocamento `+4`: flags; bit 0 indica entrada ativa (inferência).
- `DAT_10133304`: flag de modo/estado especial; quando igual a `1`, handles `0`, `1` e `2` recebem tratamento especial.
- `DAT_10100220`: ponteiro para função chamada com códigos especiais para handles `0`, `1` e `2`.
- `FUN_1009dd1d` / `FUN_1009dd26`: prováveis getters de `errno` e `_doserrno` (inferência).

## Chamadas importantes
- `FUN_1009dd1d()` — obtém ponteiro para `errno` (inferência).
- `FUN_1009dd26()` — obtém ponteiro para `_doserrno` (inferência).
- `(*DAT_10100220)(codigo, 0)` — chamada indireta para tratamento especial de handles padrão (inferência).

## Pseudocódigo limpo
```c
uint4 FUN_100a8afa(uint param_1)
{
    if (param_1 < DAT_1016a5a0) {
        int offset = (param_1 & 0x1f) * 0x24;
        int *entry = (int *)((&DAT_1016a4a0)[param_1 >> 5] + offset);

        if (((*(unsigned char *)(entry + 1) & 1) != 0) && (*entry != -1)) {
            if (DAT_10133304 == 1) {
                if (param_1 == 0) {
                    (*DAT_10100220)(-10, 0);
                } else if (param_1 == 1) {
                    (*DAT_10100220)(-11, 0);
                } else if (param_1 == 2) {
                    (*DAT_10100220)(-12, 0);
                }
            }

            *(int *)((&DAT_1016a4a0)[param_1 >> 5] + offset) = -1;
            return 0;
        }
    }

    *FUN_1009dd1d() = 9;   // errno = EBADF (inferência)
    *FUN_1009dd26() = 0;   // _doserrno = 0 (inferência)
    return 0xffffffff;
}
```