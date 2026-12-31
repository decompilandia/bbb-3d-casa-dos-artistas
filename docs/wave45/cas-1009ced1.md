# Relatório de tradução — `FUN_1009ced1`

## Nome provável

`ungetwc` (push-back de caractere largo em fluxo `FILE*`), equivalente à função da CRT MSVC.  
Inferência: comportamento, offsets de `FILE`, flags e conversão wide→multibyte indicam `ungetwc`, não `ungetc`.

## Assinatura provável

```c
wint_t ungetwc(wint_t c, FILE *stream);
```

- `param_1` (`uVar2`/`c`): caractere largo a devolver ao fluxo.
- `param_2` (`piVar3`/`stream`): ponteiro para estrutura `FILE` (tratada como `int *` no decompilado).
- Retorno: `c & 0xffff` em sucesso, ou `0xffff` (`WEOF`) em falha.

## Estrutura `FILE` inferida (offsets em `int`)

| Offset | Campo provável | Uso no código |
|---|---|---|
| `[0]` | `_ptr` | ponteiro atual do buffer |
| `[1]` | `_cnt` | quantidade de bytes disponíveis no buffer |
| `[2]` | `_base` | base do buffer |
| `[3]` | `_flag` | flags de estado do fluxo |
| `[4]` | `_file` | descritor de arquivo |

## Flags de `_flag` usadas

- `0x0001`: `_IOREAD`
- `0x0002`: `_IOWRT`
- `0x0010`: `_IOEOF` (limpada no sucesso)
- `0x0040`: `_IOSTRG` (inferência: fluxo de string, sem arquivo subjacente)
- `0x0080`: `_IORW`

## Globais / estruturas auxiliares

- `DAT_1016a4a0`: tabela de ponteiros para blocos `ioinfo`, indexada por `fd >> 5`; cada entrada tem tamanho `0x24`. Inferência: `_pioinfo`.
- `DAT_10114890`: bloco `ioinfo` padrão usado quando `_file == -1`. Inferência.
- `FUN_100a3dc9(param_2)`: provável `_getbuf`, aloca buffer se `_base == NULL`.
- `FUN_100a5430(&param_1, uVar2)`: provável rotina de conversão wide→multibyte; retorna número de bytes e empacota os bytes resultantes em `param_1`. Inferência.
- `FUN_1009dd1d()`: provável `_errno()`, retorna ponteiro para `errno`; recebe `0x2a` (42, provável `EILSEQ`) em erro de conversão.

## Passo a passo

1. Converte `param_1` para `short` em `sVar7`.
2. Se `sVar7 == -1`, retorna `0xffff` (`WEOF`).
3. Lê `_flag` do fluxo.
4. Se o fluxo não está em modo leitura (`_IOREAD` ausente):
   - se não for leitura/escrita (`_IORW` ausente), retorna `WEOF`;
   - se estiver em modo escrita (`_IOWRT`), retorna `WEOF`.
5. Se `_base == NULL`, chama a rotina de alocação de buffer.
6. Se o fluxo não é de string (`_IOSTRG` ausente):
   - obtém o descritor `_file`;
   - se for `-1`, usa o bloco `ioinfo` padrão; caso contrário, indexa `_pioinfo`;
   - se o arquivo estiver em modo texto (`osfile & 0x80`, inferência `FTEXT`):
     - converte o caractere largo para multibyte;
     - se a conversão falhar (`-1`), define `errno = 42` e retorna `WEOF`;
     - se o ponteiro está na base do buffer:
       - se `_cnt != 0`, retorna `WEOF` (sem espaço para push-back);
       - avança `_ptr` por `iVar4` bytes;
     - se foram gerados 2 bytes, armazena primeiro o byte alto;
     - armazena o byte baixo;
     - incrementa `_cnt` por `iVar4`;
     - limpa `_IOEOF` e marca `_IOREAD`;
     - retorna `c & 0xffff`.
7. Caminho alternativo (fluxo de string ou arquivo não textual):
   - se `_ptr == _base`:
     - se `_cnt != 0`, retorna `WEOF`;
     - avança `_ptr` por 2 bytes;
   - incrementa `_cnt` por 2;
   - recua `_ptr` por 2 bytes;
   - limpa `_IOEOF` e marca `_IOREAD`;
   - armazena `sVar7` como `short` em `*_ptr`;
   - retorna o valor armazenado como `unsigned short`.

## Pseudocódigo limpo

```c
wint_t ungetwc(wint_t c, FILE *stream)
{
    if ((short)c == -1) {
        return 0xffff; /* WEOF */
    }

    if (!(stream->_flag & 0x0001)) {          /* !_IOREAD */
        if (!(stream->_flag & 0x0080)) {      /* !_IORW */
            return 0xffff;
        }
        if (stream->_flag & 0x0002) {         /* _IOWRT */
            return 0xffff;
        }
    }

    if (stream->_base == NULL) {
        _getbuf(stream);
    }

    if (!(stream->_flag & 0x0040)) {          /* not _IOSTRG */
        int fd = stream->_file;
        ioinfo *info = (fd == -1)
            ? &default_ioinfo   /* DAT_10114890 */
            : _pioinfo[fd >> 5][fd & 0x1f];

        if (info->osfile & 0x0080) {         /* FTEXT */
            int n = wide_to_multibyte(&c, c); /* FUN_100a5430 */

            if (n == -1) {
                *_errno() = 42;              /* EILSEQ, inferência */
                return 0xffff;
            }

            if (stream->_ptr == stream->_base) {
                if (stream->_cnt != 0) {
                    return 0xffff;
                }
                stream->_ptr += n;
            }

            if (n != 1) {
                stream->_ptr--;
                *(unsigned char *)stream->_ptr = (unsigned char)(c >> 8);
            }

            stream->_ptr--;
            *(unsigned char *)stream->_ptr = (unsigned char)c;

            stream->_cnt += n;
            stream->_flag = (stream->_flag & ~0x0010) | 0x0001; /* clear EOF, set READ */

            return c & 0xffff;
        }
    }

    /* Fluxo de string ou arquivo não textual: push-back de wchar_t */
    if (stream->_ptr == stream->_base) {
        if (stream->_cnt != 0) {
            return 0xffff;
        }
        stream->_ptr += 2;
    }

    stream->_cnt += 2;
    stream->_ptr -= 2;
    stream->_flag = (stream->_flag & ~0x0010) | 0x0001; /* clear EOF, set READ */

    *(short *)stream->_ptr = (short)c;
    return *(unsigned short *)stream->_ptr;
}
```