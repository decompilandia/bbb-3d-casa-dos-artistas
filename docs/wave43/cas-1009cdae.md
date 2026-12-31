# Relatório de tradução — `FUN_1009cdae`

## Nome provável
**`fputwc` / `_fputwc_nolock` (inferência)** — rotina de escrita de um caractere largo (`wchar_t`/`wint_t`) em um fluxo `FILE*`, com bufferização e conversão para multibyte quando necessário.

## Assinatura provável
```c
uint fputwc_like(uint wc, FILE *stream);
```

- `param_1` (`wc`): caractere largo a escrever.
- `param_2` (`stream`): ponteiro para estrutura de fluxo no estilo MSVC `_iobuf`/`FILE`.

## Estrutura de `stream` (offsets observados)
Tratado como `int *`, ou seja, campos de 4 bytes:

| Offset | Campo provável | Uso no código |
|---|---|---|
| `+0` | `_ptr` | ponteiro atual do buffer |
| `+4` | `_cnt` | contador de bytes livres no buffer |
| `+12` | `_flag` (byte) | testado com `0x40` |
| `+16` | `_file` | descritor de arquivo, usado para buscar metadados |

## Globais/estruturas importantes
- `DAT_1016a4a0`: tabela de metadados por descritor de arquivo. Acesso:
  - índice: `fd >> 5`
  - deslocamento interno: `(fd & 0x1f) * 0x24`
  - byte em `+4` testado com `0x80` (inferência: indica necessidade de conversão texto/multibyte).
- `DAT_10114890`: entrada de metadados usada quando `_file == -1` (inferência: fluxo padrão/console).
- `FUN_1009dd1d`: obtém ponteiro para `errno`; recebe `0x2a` (42, inferência: `EILSEQ`) em erro de conversão.

## Chamadas importantes
- `FUN_100a5309(wc & 0xffff, stream)`: inferência de rotina de flush/escrita de 2 bytes (`_flswbuf`-like) para o caso direto.
- `FUN_100a5430(&stream, wc)`: inferência de conversão de caractere largo para multibyte (`_wctomb`-like). Retorna quantidade de bytes; os bytes convertidos são armazenados temporariamente no próprio slot da variável `stream`.
- `FUN_100a39e5(byte, stream)`: inferência de flush/escrita de 1 byte (`_flsbuf`-like).
- `FUN_1009dd1d()`: obtém endereço de `errno`.

## Passo a passo
1. Se `_flag & 0x40` for diferente de zero, escreve o caractere diretamente como 2 bytes no buffer:
   - decrementa `_cnt` em 2;
   - se `_cnt < 0`, chama rotina de flush/escrita de 2 bytes;
   - senão escreve `wc` em `*_ptr` e avança `_ptr` em 2.
   - retorna `wc`.
2. Obtém metadados do descritor `_file`.
   - Se `_file == -1`, usa `DAT_10114890`.
   - Caso contrário, indexa `DAT_1016a4a0`.
3. Se o byte `+4` dos metadados não tiver bit `0x80`, segue para a escrita direta de 2 bytes.
4. Caso contrário, converte `wc` para multibyte:
   - chama `FUN_100a5430(&stream, wc)`;
   - se retornar `-1`, define `errno = 0x2a` e retorna `0xffff` (`WEOF`).
5. Se a conversão produzir 1 byte:
   - decrementa `_cnt`;
   - se `_cnt < 0`, faz flush/escrita do byte via `FUN_100a39e5`;
   - senão escreve o byte no buffer e avança `_ptr`.
6. Se a conversão produzir mais de 1 byte (observado: caminho de 2 bytes):
   - escreve o primeiro byte, com flush se necessário;
   - se o primeiro byte falhar, retorna `0xffff`;
   - escreve o segundo byte, com flush se necessário;
   - se o segundo byte falhar, retorna `0xffff`.
7. Em sucesso, retorna `wc & 0xffff`.

## Pseudocódigo limpo
```c
uint fputwc_like(uint wc, FILE *stream)
{
    /* campos: ptr=stream[0], cnt=stream[1], flag=*(byte*)(stream+3), fd=stream[4] */
    if (*(byte *)(stream + 3) & 0x40) {
        goto write_wide_direct;
    }

    {
        unsigned char *info;
        uint fd = stream[4];

        if (fd == 0xffffffff) {
            info = &DAT_10114890;
        } else {
            info = (unsigned char *)((&DAT_1016a4a0)[fd >> 5] + (fd & 0x1f) * 0x24);
        }

        if (!(info[4] & 0x80)) {
            goto write_wide_direct;
        }
    }

    {
        /* FUN_100a5430 usa o slot de 'stream' como buffer temporário de bytes */
        int n = FUN_100a5430(&stream, wc);

        if (n == -1) {
            int *pe = FUN_1009dd1d();
            *pe = 0x2a;          /* inferência: EILSEQ */
            return 0xffff;
        }

        if (n == 1) {
            /* byte convertido está no byte baixo de 'stream' */
            stream[1]--;         /* _cnt */
            if (stream[1] < 0) {
                if (FUN_100a39e5((int)(signed char)(unsigned char)stream, stream) == 0xffffffff)
                    return 0xffff;
            } else {
                *(unsigned char *)stream[0] = (unsigned char)stream;
                stream[0]++;     /* _ptr */
            }
        } else {
            unsigned char first = (unsigned char)stream;
            unsigned char second;

            stream[1]--;
            if (stream[1] < 0) {
                if (FUN_100a39e5((int)(signed char)first, stream) == 0xffffffff)
                    return 0xffff;
            } else {
                *(unsigned char *)stream[0] = first;
                stream[0]++;
            }

            stream[1]--;
            second = ((unsigned char *)&stream)[1];

            if (stream[1] >= 0) {
                *(unsigned char *)stream[0] = second;
                ((unsigned char *)&stream)[0] = second;
                stream[0]++;
            } else {
                if (FUN_100a39e5((int)(signed char)second, stream) == 0xffffffff)
                    return 0xffff;
            }
        }
    }

    return wc & 0xffff;

write_wide_direct:
    stream[1] -= 2;             /* _cnt */
    if (stream[1] < 0) {
        wc = FUN_100a5309(wc & 0xffff, stream);
    } else {
        *(unsigned short *)stream[0] = (unsigned short)wc;
        stream[0] += 2;         /* _ptr */
    }
    return wc & 0xffff;         /* no original: return param_1; aqui normalizado */
}
```

## Observações
- O uso de `param_2` como buffer temporário de bytes é um artefato de otimização/aliasing do decompilador; o ponteiro original do fluxo é preservado em `piVar2`/`stream[0..]` antes da conversão.
- Os nomes exatos das funções auxiliares e constantes de `errno` são inferências, pois apenas endereços estão disponíveis no binário.