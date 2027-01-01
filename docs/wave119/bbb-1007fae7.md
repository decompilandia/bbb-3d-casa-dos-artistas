# Relatório de tradução

## Nome provável
`SeekFile` / posicionamento de ponteiro de arquivo (`SetFilePointer`), **inferência**.

## Parâmetros
- `param_1` (`uint`): identificador/handle interno de arquivo.
- `param_2` (`undefined4`): deslocamento em bytes, **inferência**.
- `param_3` (`undefined4`): origem do deslocamento (`0`=início, `1`=posição atual, `2`=fim), **inferência**.

## Retorno
- Nova posição do arquivo em caso de sucesso.
- `-1` em caso de erro.

## Passo a passo
1. Resolve o handle real do arquivo a partir de `param_1` via `FUN_1008597f`.
2. Se o handle for `-1`, registra erro `9` no slot de erro via `FUN_1007ab41` e retorna `-1`.
3. Chama a função apontada por `DAT_100d11dc`, provavelmente `SetFilePointer`, com:
   - handle resolvido;
   - `param_2` como deslocamento;
   - `0` como ponteiro alto do deslocamento;
   - `param_3` como origem.
4. Se o resultado for `-1`, obtém o erro do sistema via `DAT_100d1188`, provavelmente `GetLastError`.
5. Se não houver erro:
   - localiza a entrada do arquivo na tabela global;
   - limpa o bit `0x02` do byte de flags da entrada, provavelmente indicando que o estado de EOF foi invalidado após o seek;
   - retorna a nova posição.
6. Se houver erro, chama `FUN_1007aace` para tratar/reportar o erro e retorna `-1`.

## Globais / estruturas
- `DAT_1012f820`: tabela/array de ponteiros para blocos/pools de entradas de arquivo.
- Cálculo da entrada:
  - pool: `(&DAT_1012f820)[param_1 >> 5]`
  - entrada: `pool + 4 + (param_1 & 0x1f) * 0x24`
- Offset `+0` da entrada: byte de flags; bit `0x02` é limpo após seek bem-sucedido, **inferência** de flag de EOF/estado.
- `DAT_100d11dc`: ponteiro de função, provavelmente `SetFilePointer`.
- `DAT_100d1188`: ponteiro de função, provavelmente `GetLastError`.
- `FUN_1008597f`: resolve/valida handle interno de arquivo.
- `FUN_1007ab41`: obtém slot de erro.
- `FUN_1007aace`: trata/reporta erro do sistema.

## Chamadas importantes
- `FUN_1008597f(param_1)`
- `FUN_1007ab41()`
- `(*DAT_100d11dc)(handle, param_2, 0, param_3)`
- `(*DAT_100d1188)()`
- `FUN_1007aace(iVar4)`

## Pseudocódigo limpo
```c
int SeekFile(uint file, int offset, int origin)
{
    HANDLE h = ResolveFileHandle(file);

    if (h == (HANDLE)-1) {
        *GetErrorSlot() = 9; // erro de handle inválido, inferência
        return -1;
    }

    DWORD newPos = SetFilePointer(h, offset, NULL, origin);

    int systemError = 0;
    if (newPos == (DWORD)-1) {
        systemError = GetLastError();
    }

    if (systemError == 0) {
        byte *entry = (byte *)((&fileTable)[file >> 5] + 4 + (file & 0x1F) * 0x24);
        *entry &= ~0x02; // limpa flag, provavelmente EOF, inferência
        return (int)newPos;
    }

    ReportSystemError(systemError);
    return -1;
}
```