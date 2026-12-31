# Relatório de decompilação — `FUN_1007f7ee`

## Nome provável
`_filbuf` da MSVCRT: preenche o buffer de leitura de um stream `FILE` e retorna o primeiro caractere. *(inferência)*

## Assinatura provável
```c
int _filbuf(FILE *stream);   // decompilado como: uint FUN_1007f7ee(undefined4 *param_1)
```

## Parâmetros
- `param_1`: ponteiro para a estrutura de stream (`FILE`/`_iobuf`), acessada como array de `undefined4`.

## Estrutura do stream (`_iobuf`) — offsets observados
| Offset | Campo provável | Uso na função |
|---:|---|---|
| `+0x00` | `_ptr` | ponteiro atual no buffer |
| `+0x04` | `_cnt` | quantidade de bytes disponíveis no buffer |
| `+0x08` | `_base` | base do buffer |
| `+0x0C` | `_flag` | flags do stream |
| `+0x10` | `_file` | descritor de arquivo (`fd`) |
| `+0x14` | `_charbuf` | não usado diretamente aqui |
| `+0x18` | `_bufsiz` | tamanho do buffer |

## Globais / tabelas / chamadas importantes
- `FUN_1007f7aa(param_1)`: provavelmente `_getbuf`, aloca/associa buffer ao stream. *(inferência)*
- `FUN_100807a5(fd, base, bufsiz)`: provavelmente `_read`, lê bytes do descritor para o buffer. *(inferência)*
- `DAT_1012f820`: tabela de ponteiros para blocos de descritores de baixo nível; acesso por `fd >> 5`, depois `fd & 0x1f`, com stride `0x24` bytes por descritor. *(inferência)*
- `DAT_100e56c0`: descritor estático usado quando `fd == 0xffffffff`. *(inferência)*
- `puVar4[4]`: byte de flags no descritor de baixo nível, testado com máscara `0x82`.

## Passo a passo
1. Lê `flags = stream->_flag`.
2. Verifica se o stream é utilizável para leitura: `(flags & 0x83) != 0` e `(flags & 0x40) == 0`. Se não, retorna `0xffffffff` (EOF/erro).
3. Se o bit de escrita estiver ativo (`flags & 0x02`), marca erro com `stream->_flag |= 0x20` e retorna `0xffffffff`.
4. Caso contrário, marca modo leitura: `stream->_flag |= 0x01`.
5. Se não houver buffer associado (`(flags & 0x10c) == 0`), chama `FUN_1007f7aa` para obter buffer; senão redefine `stream->_ptr = stream->_base`.
6. Chama `FUN_100807a5(stream->_file, stream->_base, stream->_bufsiz)` para preencher o buffer.
7. Armazena o resultado em `stream->_cnt`.
8. Se a leitura retornou valor válido diferente de `0` e `-1`:
   - Se `(stream->_flag & 0x82) == 0`, consulta o descritor de baixo nível correspondente a `stream->_file`.
   - Se esse descritor tiver `(descriptor_flags & 0x82) == 0x82`, marca `stream->_flag |= 0x2000`.
   - Se `stream->_bufsiz == 0x200`, `(stream->_flag & 0x08) != 0` e `(stream->_flag & 0x400) == 0`, altera `stream->_bufsiz` para `0x1000`.
   - Decrementa `stream->_cnt`.
   - Lê o byte atual de `*stream->_ptr`, avança o ponteiro e retorna esse byte.
9. Se a leitura retornou `0` (EOF) ou `-1` (erro):
   - Se retornou `0`: marca `stream->_flag |= 0x10`.
   - Se retornou `-1`: marca `stream->_flag |= 0x20`.
   - Define `stream->_cnt = 0`.
   - Retorna `0xffffffff`.
10. Se a validação inicial falhar ou o stream estiver em modo de escrita, retorna `0xffffffff`.

## Pseudocódigo limpo
```c
uint _filbuf(FILE *stream)  // inferência de nome
{
    uint flags = stream->_flag;

    if (((flags & 0x83) != 0) && ((flags & 0x40) == 0)) {
        if ((flags & 0x02) != 0) {
            stream->_flag |= 0x20;          // erro
            return 0xFFFFFFFF;
        }

        stream->_flag |= 0x01;             // modo leitura

        if ((flags & 0x10c) == 0) {
            _getbuf(stream);               // inferência
        } else {
            stream->_ptr = stream->_base;
        }

        int n = _read(stream->_file, stream->_base, stream->_bufsiz); // inferência
        stream->_cnt = n;

        if (n != 0 && n != -1) {
            if ((stream->_flag & 0x82) == 0) {
                unsigned int fd = stream->_file;
                unsigned char *desc;

                if (fd == 0xFFFFFFFF) {
                    desc = (unsigned char *)&DAT_100e56c0; // inferência
                } else {
                    desc = (unsigned char *)(
                        ((void **)&DAT_1012f820)[fd >> 5] +
                        (fd & 0x1F) * 0x24
                    );
                }

                if ((desc[4] & 0x82) == 0x82) {
                    stream->_flag |= 0x2000;
                }
            }

            if (stream->_bufsiz == 0x200 &&
                (stream->_flag & 0x08) != 0 &&
                (stream->_flag & 0x400) == 0) {
                stream->_bufsiz = 0x1000;
            }

            stream->_cnt = n - 1;
            unsigned char c = *(unsigned char *)stream->_ptr;
            stream->_ptr = (char *)stream->_ptr + 1;
            return c;
        }

        stream->_flag |= ((n != 0) ? 0x20 : 0x10);
        stream->_cnt = 0;
    }

    return 0xFFFFFFFF;
}
```