# Relatório de função (inferência)

## Nome provável
`png_handle_hIST` — tratador do chunk `hIST` de PNG (inferência).

## Assinatura provável
```c
void png_handle_hIST(void *png_ptr, void *info_ptr, int length);
```

## Parâmetros
- `param_1` (`png_ptr`): estrutura principal do decodificador PNG.
- `param_2` (`info_ptr`): estrutura de informações do PNG; pode ser nulo.
- `param_3` (`length`): tamanho do chunk `hIST` em bytes.

## Passo a passo
1. Lê flags de estado em `png_ptr + 0x68`.
2. Verifica se o chunk `IHDR` já foi processado (`bit 0`); se não, chama erro fatal `Missing IHDR before hIST`.
3. Verifica se `IDAT` já foi processado (`bit 2`, valor `4`); se sim, avisa `Invalid hIST after IDAT` e ignora o chunk.
4. Verifica se `PLTE` já foi processado (`bit 1`, valor `2`); se não, avisa `Missing PLTE before hIST` e ignora o chunk.
5. Se `info_ptr` não for nulo e o byte em `info_ptr + 8` tiver o bit `0x40`, avisa `Duplicate hIST chunk` e ignora o chunk.
6. Nos casos de aviso acima, chama a rotina de finalização/ignoração do chunk com o tamanho original.
7. Calcula `entries = length / 2`.
8. Compara `entries` com o `ushort` em `png_ptr + 0x118`, provável número de entradas da paleta.
9. Se forem diferentes, avisa `Incorrect hIST chunk length` e ignora o chunk.
10. Se `entries > 0`, lê `entries` valores de 2 bytes, converte cada par para `ushort` e armazena em buffer temporário de 256 `ushort` na pilha.
11. Chama a rotina de verificação/finalização CRC com parâmetro `0`; se retornar diferente de zero, retorna sem armazenar.
12. Chama a rotina de armazenamento do `hIST` em `info_ptr`, passando o buffer temporário.

## Globais / estruturas (offsets)
- `param_1 + 0x68`: `uint` de flags de estado (inferência):
  - bit `0x01`: `IHDR` visto;
  - bit `0x02`: `PLTE` visto;
  - bit `0x04`: `IDAT` visto.
- `param_1 + 0x118`: `ushort` com quantidade esperada de entradas do histograma / tamanho da paleta (inferência).
- `param_2 + 8`: byte de flags da estrutura de info; bit `0x40` indica `hIST` já presente (inferência).
- `local_204`: buffer temporário `ushort[256]` na pilha.
- Strings de diagnóstico referenciadas:
  - `Missing IHDR before hIST`
  - `Invalid hIST after IDAT`
  - `Missing PLTE before hIST`
  - `Duplicate hIST chunk`
  - `Incorrect hIST chunk length`

## Chamadas importantes
- `FUN_100bf750`: erro fatal, provável `png_error`, usado quando falta `IHDR`.
- `FUN_100bf773`: aviso, provável `png_warning`, usado nos demais erros de validação.
- `FUN_100bf911`: leitura de bytes do chunk.
- `FUN_100bf8fe`: conversão de 2 bytes para `ushort`, provável leitura big-endian.
- `FUN_100bf935`: finalização/verificação CRC do chunk; chamada com `0`.
- `FUN_100c45a4`: armazenamento do `hIST` na estrutura de info, provável `png_set_hIST`.

## Pseudocódigo limpo
```c
void png_handle_hIST(png_ptr, info_ptr, length)
{
    uint flags = png_ptr->flags; /* +0x68 */

    if (!(flags & 0x01)) {
        png_error(png_ptr, "Missing IHDR before hIST");
    }

    if (flags & 0x04) {
        png_warning(png_ptr, "Invalid hIST after IDAT");
        skip_chunk(png_ptr, length);
        return;
    }

    if (!(flags & 0x02)) {
        png_warning(png_ptr, "Missing PLTE before hIST");
        skip_chunk(png_ptr, length);
        return;
    }

    if (info_ptr != NULL && (((unsigned char *)info_ptr)[8] & 0x40)) {
        png_warning(png_ptr, "Duplicate hIST chunk");
        skip_chunk(png_ptr, length);
        return;
    }

    unsigned int entries = (unsigned int)length / 2;

    if (entries != png_ptr->num_palette) { /* +0x118 */
        png_warning(png_ptr, "Incorrect hIST chunk length");
        skip_chunk(png_ptr, length);
        return;
    }

    unsigned short hist[256];

    for (unsigned int i = 0; i < entries; i++) {
        unsigned short tmp;
        read_chunk_bytes(png_ptr, &tmp, 2); /* artefato do decompilador no original */
        hist[i] = convert_be16(&tmp);
    }

    if (crc_finish(png_ptr, 0) != 0) {
        return;
    }

    png_set_hIST(png_ptr, info_ptr, hist);
}
```