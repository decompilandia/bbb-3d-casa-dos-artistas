# Relatório de tradução — `FUN_100a3ced`

## Nome provável
`_filbuf` da CRT/MSVCRT (função interna de preenchimento de buffer de `FILE*`), **inferência**.

## Assinatura provável
```c
uint _filbuf(FILE *stream);
```
- `param_1`: ponteiro para estrutura `FILE` (MSVCRT), **inferência**.
- Retorno: próximo byte lido como `unsigned char`, ou `0xFFFFFFFF` (`EOF`), **inferência**.

## Estrutura inferida de `FILE*` (`param_1`)
Offsets em palavras de 4 bytes:

| Offset | Campo provável | Uso na função |
|---|---|---|
| `+0x00` | `_ptr` | ponteiro atual no buffer |
| `+0x04` | `_cnt` | quantidade de bytes restantes no buffer |
| `+0x08` | `_base` | base do buffer |
| `+0x0C` | `_flag` | flags do stream |
| `+0x10` | `_file` | descritor de arquivo de baixo nível |
| `+0x14` | `_charbuf` | não usado aqui |
| `+0x18` | `_bufsiz` | tamanho do buffer |
| `+0x1C` | `_tmpfname` | não usado aqui |

## Globais/estruturas importantes
- `DAT_1016a4a0`: provável tabela de blocos de informações de baixo nível (`_pioinfo`), onde cada bloco contém 32 entradas de descritor; cada entrada tem tamanho `0x24` bytes, **inferência**.
- `DAT_10114890`: estrutura de informações de baixo nível usada quando `_file == -1`, **inferência**.
- `puVar4[4]`: byte de flags do descritor de baixo nível; máscara `0x82` indica modo texto, **inferência**.
- `FUN_100a3dc9`: provável `_getbuf`, responsável por obter/alocar buffer quando `_base` ainda não existe, **inferência**.
- `FUN_100a4cd5`: provável `_read`, leitura de baixo nível no descritor, **inferência**.

## Passo a passo
1. Lê `flags = param_1[3]` (`_flag`).
2. Verifica se o stream é utilizável para leitura/escrita (`flags & 0x83 != 0`) e não é stream de string (`flags & 0x40 == 0`).
3. Se o bit de escrita (`flags & 0x02`) estiver ativo, marca erro (`flags |= 0x20`) e retorna `EOF`.
4. Caso contrário, marca leitura (`flags |= 0x01`).
5. Se não houver buffer base disponível (`flags & 0x10c == 0`), chama `FUN_100a3dc9` para obter/alocar buffer; senão usa `param_1[2]` como base.
6. Chama `FUN_100a4cd5(fd, base, bufsiz)` para encher o buffer.
7. Armazena o resultado em `_cnt`.
8. Se a leitura retornou mais que zero bytes e não `-1`:
   - Se o stream não tiver bits `0x82`, consulta informações de baixo nível do descritor.
   - Se o descritor estiver em modo texto (`osfile flags & 0x82 == 0x82`), marca o stream como texto (`_flag |= 0x2000`).
   - Se `_bufsiz == 0x200`, o stream tiver bit `0x08` e não tiver bit `0x400`, aumenta `_bufsiz` para `0x1000`.
   - Decrementa `_cnt`.
   - Lê o byte atual de `_ptr`, avança `_ptr` e retorna esse byte.
9. Se a leitura retornou `0` ou `-1`:
   - Se `0`: marca EOF (`_flag |= 0x10`).
   - Se `-1`: marca erro (`_flag |= 0x20`).
   - Zera `_cnt`.
10. Se o stream não for utilizável, retorna `EOF`.

## Pseudocódigo limpo
```c
uint _filbuf(FILE *stream)  /* inferência */
{
    uint flags = stream->_flag;

    if ((flags & 0x83) != 0 && (flags & 0x40) == 0) {
        if ((flags & 0x02) == 0) {
            stream->_flag = flags | 0x01;

            if ((flags & 0x10c) == 0) {
                _getbuf(stream);          /* inferência: FUN_100a3dc9 */
            } else {
                stream->_ptr = stream->_base;
            }

            int n = _read(stream->_file, stream->_base, stream->_bufsiz); /* inferência */

            stream->_cnt = n;

            if (n != 0 && n != -1) {
                if ((stream->_flag & 0x82) == 0) {
                    unsigned char *info;

                    if (stream->_file == -1) {
                        info = (unsigned char *)&DAT_10114890;
                    } else {
                        info = (unsigned char *)(
                            pioinfo_blocks[stream->_file >> 5] +
                            (stream->_file & 0x1f) * 0x24
                        );
                    }

                    if ((info[4] & 0x82) == 0x82) {
                        stream->_flag |= 0x2000;
                    }
                }

                if (stream->_bufsiz == 0x200 &&
                    (stream->_flag & 0x08) != 0 &&
                    (stream->_flag & 0x400) == 0) {
                    stream->_bufsiz = 0x1000;
                }

                stream->_cnt = n - 1;

                unsigned char c = *stream->_ptr;
                stream->_ptr++;
                return c;
            }

            stream->_flag |= ((n != 0) ? 0x20 : 0x10);
            stream->_cnt = 0;
        } else {
            stream->_flag |= 0x20;
        }
    }

    return 0xFFFFFFFF;
}
```