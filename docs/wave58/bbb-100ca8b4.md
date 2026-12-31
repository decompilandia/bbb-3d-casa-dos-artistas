# Relatório de `FUN_100ca8b4`

## Nome provável
`bbFindFirst` / wrapper de busca de primeiro arquivo (inferência), provavelmente encapsulando `FindFirstFile`.

## Assinatura provável
```c
int FUN_100ca8b4(const char *path, uint *outEntry);
```

## Parâmetros
- `param_1` (`undefined4`): caminho/máscara de busca (inferência: string).
- `param_2` (`uint *`): ponteiro para estrutura de saída preenchida em caso de sucesso.

## Passo a passo
1. Chama o ponteiro de função importado `DAT_100d1114` com `param_1` e o endereço do buffer local `&local_144`.
2. Se o retorno for diferente de `-1`:
   - `param_2[0]` recebe os atributos do arquivo, com normalização: se o atributo for `0x80` (`FILE_ATTRIBUTE_NORMAL`), grava `0`; caso contrário, grava o valor original.
   - `param_2[1]` recebe a conversão de `local_140` para `time_t` via `___timet_from_ft`.
   - `param_2[2]` recebe a conversão de `local_138` para `time_t`.
   - `param_2[3]` recebe a conversão dos primeiros 8 bytes de `local_130` para `time_t`.
   - `param_2[4]` recebe `local_124`.
   - `FUN_10076d50(param_2 + 5, local_118)` copia a string de nome do buffer local para `param_2 + 5`.
   - Retorna o handle obtido.
3. Se o retorno for `-1`:
   - Obtém código de erro via `DAT_100d1188`.
   - Mapeia o erro para `errno` usando `FUN_1007ab41`.
   - Retorna `-1`.

## Globais / estruturas e offsets
- `DAT_100d1114`: ponteiro de função importado, provavelmente `FindFirstFileA` (inferência).
- `DAT_100d1188`: ponteiro de função importado, provavelmente `GetLastError` (inferência).
- `FUN_1007ab41`: retorna ponteiro para `errno` da CRT (inferência).
- `FUN_10076d50`: cópia de string, provavelmente `strcpy` (inferência).
- `___timet_from_ft`: conversão de `FILETIME` para `time_t`.

Buffer local, interpretado como estrutura semelhante a `WIN32_FIND_DATA` (inferência), a partir de `&local_144`:
- `+0`: `local_144` (`uint`): atributos do arquivo.
- `+4`: `local_140[8]`: tempo de criação.
- `+12`: `local_138[8]`: tempo de último acesso.
- `+20`: `local_130[12]`: tempo de última escrita (8 bytes) + tamanho alto (4 bytes, não usado).
- `+32`: `local_124` (`uint`): tamanho baixo do arquivo.
- `+36`: `local_118[276]`: restante dos dados, incluindo o nome copiado para a saída.

Estrutura de saída `param_2`:
- `[0]` / offset `0`: atributos normalizados.
- `[1]` / offset `4`: tempo de criação.
- `[2]` / offset `8`: tempo de último acesso.
- `[3]` / offset `12`: tempo de última modificação.
- `[4]` / offset `16`: tamanho baixo do arquivo.
- `[5]` / offset `20`: início do buffer de nome.

## Chamadas importantes
- `DAT_100d1114`: busca o primeiro arquivo correspondente.
- `___timet_from_ft`: converte tempos `FILETIME` para `time_t`.
- `FUN_10076d50`: copia o nome do arquivo para a estrutura de saída.
- `DAT_100d1188`: obtém o último erro.
- `FUN_1007ab41`: obtém ponteiro para `errno`.

## Mapeamento de erros
- Erro `< 2`: `errno = 0x16` (22).
- Erro `2` ou `3`: `errno = 2`.
- Erro `8`: `errno = 0xc` (12).
- Erro `0x12` (18): `errno = 2`.
- Outro erro `> 3`: `errno = 0x16` (22).

## Pseudocódigo limpo
```c
int FUN_100ca8b4(const char *path, uint *outEntry)
{
    /* Buffer local semelhante a WIN32_FIND_DATA (inferência) */
    uint attrs;
    unsigned char creationTime[8];
    unsigned char accessTime[8];
    unsigned char writeTimeAndSizeHigh[12];
    uint fileSizeLow;
    unsigned char rest[276];

    int handle = FindFirstFileA(path, &attrs); /* inferência */

    if (handle != -1) {
        outEntry[0] = (attrs == 0x80) ? 0 : attrs;
        outEntry[1] = timet_from_ft(creationTime);
        outEntry[2] = timet_from_ft(accessTime);
        outEntry[3] = timet_from_ft(writeTimeAndSizeHigh);
        outEntry[4] = fileSizeLow;
        strcpy((char *)(outEntry + 5), (const char *)rest); /* inferência */
        return handle;
    }

    DWORD err = GetLastError(); /* inferência */
    int *pErrno = _errno();     /* inferência */

    if (err < 2) {
        *pErrno = 0x16;
    } else if (err <= 3) {
        *pErrno = 2;
    } else if (err == 8) {
        *pErrno = 0x0c;
    } else if (err == 0x12) {
        *pErrno = 2;
    } else {
        *pErrno = 0x16;
    }

    return -1;
}
```