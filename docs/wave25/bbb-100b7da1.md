# Relatório de reversão – `FUN_100b7da1`

## Nome provável

`png_read_info` / rotina de leitura do cabeçalho PNG até o primeiro chunk `IDAT` (inferência).

## Assinatura provável

```c
void FUN_100b7da1(png_state *png_ptr, input_state *src);
```

- `param_1` (`png_ptr`): ponteiro para a estrutura de estado do decodificador PNG.
- `param_2` (`src`): ponteiro para a estrutura/fonte de entrada; os bytes são lidos a partir de `src + 0x20` (inferência).

## Visão geral

A função valida a assinatura PNG, lê chunks de cabeçalho (`IHDR`, `PLTE` e chunks auxiliares), despacha cada tipo para um handler específico e para ao encontrar o primeiro chunk `IDAT`. Antes de retornar, valida se `IHDR` e, quando necessário, `PLTE` já foram processados, marca o estado como “IDAT encontrado” e armazena o tamanho do chunk `IDAT`.

## Passo a passo

1. Se menos de 8 bytes da assinatura PNG já foram consumidos (`png_ptr + 300 < 8`):
   - Calcula quantos bytes faltam.
   - Lê esses bytes para `src + 0x20 + bytes_ja_lidos`.
   - Marca `png_ptr + 300 = 8`.
   - Verifica a assinatura; se inválida, emite erro:
     - `"Not a PNG file"` se menos de 4 bytes já haviam sido lidos;
     - `"PNG file corrupted by ASCII conversion"` caso contrário.
   - Se menos de 3 bytes da assinatura já haviam sido lidos, seta bit `0x10` em `png_ptr + 0x69`.

2. Entra no laço principal de leitura de chunks.

3. Para cada chunk:
   - Lê 4 bytes de comprimento.
   - Converte de big-endian para valor nativo.
   - Inicializa/atualiza o CRC.
   - Lê 4 bytes do tipo do chunk para `png_ptr + 0x11c`.

4. Se o tipo for o chunk `IHDR` (constante em `0x100d3bd4`, inferência), chama o handler correspondente e continua.

5. Se o tipo for o chunk tratado por `FUN_100bff00` (constante em `0x100d3be4`, provavelmente `PLTE` ou chunk equivalente, inferência), chama esse handler e continua.

6. Para outros tipos:
   - Chama `FUN_100bd38d`; se retornar `0`, interrompe o laço interno.
   - Se o tipo for `IDAT` (constante em `0x100d3bdc`, inferência), seta bit `0x04` em `png_ptr + 0x68`.
   - Chama `FUN_100c14db` para ler/ignorar dados e CRC do chunk.
   - Se o tipo for a constante em `0x100d3bec`, seta bit `0x02` em `png_ptr + 0x68`.
   - Caso contrário, se for `IDAT`, valida ausência de `IHDR`/`PLTE` e pode retornar com erro.

7. Se o tipo for a constante em `0x100d3bec`, chama `FUN_100bfdbd` e continua.

8. Se o tipo for `IDAT`, sai do laço principal.

9. Caso contrário, despacha chunks auxiliares conhecidos para handlers específicos (`FUN_100c0bcc`, `FUN_100c015f`, `FUN_100bff43`, `FUN_100c0d4c`, `FUN_100c0eba`, `FUN_100c0f5d`, `FUN_100c1126`, `FUN_100c0e17`, `FUN_100c0056`, `FUN_100c053f`, `FUN_100c070e`, `FUN_100c0878`, `FUN_100c131d`, `FUN_100c126b`, `FUN_100c0a37`, `FUN_100c13d9`); tipos não reconhecidos são ignorados via `FUN_100c14db`.

10. Ao sair do laço por encontrar `IDAT`:
    - Se bit `0x01` de `png_ptr + 0x68` não estiver setado, erro `"Missing IHDR before IDAT"`.
    - Se o tipo de cor em `png_ptr + 0x126` for `3` (paleta) e bit `0x02` não estiver setado, erro `"Missing PLTE before IDAT"`.
    - Caso contrário, segue.

11. Seta bit `0x04` em `png_ptr + 0x68`.

12. Armazena o comprimento do chunk `IDAT` em `png_ptr + 0x10c`.

13. Retorna.

## Estruturas e offsets

| Offset | Tipo | Interpretação (inferência) |
|---|---:|---|
| `png_ptr + 0x68` | `uint32` | Flags/modo: bit `0x01` = `IHDR` processado; bit `0x02` = `PLTE`/chunk equivalente processado; bit `0x04` = `IDAT` encontrado/processado |
| `png_ptr + 0x69` | `byte` | Flags auxiliares; bit `0x10` setado se menos de 3 bytes da assinatura já haviam sido lidos |
| `png_ptr + 0x10c` | `uint32` | Comprimento do chunk `IDAT` atual |
| `png_ptr + 0x11c` | `char[4]` | Tipo/nome do chunk atual |
| `png_ptr + 0x126` | `byte` | Tipo de cor PNG (`color_type`) |
| `png_ptr + 0x12c` (300) | `byte` | Quantidade de bytes da assinatura PNG já lidos (0..8) |
| `src + 0x20` | buffer | Área usada para assinatura/leitura inicial |

Constantes comparadas (tipos de chunk, inferência):

- `0x100d3bd4`: provavelmente `IHDR`
- `0x100d3bdc`: provavelmente `IDAT`
- `0x100d3be4`: chunk tratado por `FUN_100bff00`
- `0x100d3bec`: chunk tratado por `FUN_100bfdbd`
- `0x100d3bf4`, `0x100d3bfc`, `0x100d3c04`, `0x100d3c0c`, `0x100d3c14`, `0x100d3c24`, `0x100d3c2c`, `0x100d3c34`, `0x100d3c3c`, `0x100d3c44`, `0x100d3c4c`, `0x100d3c54`, `0x100d3c5c`, `0x100d3c64`, `0x100d3c6c`, `0x100d3c74`: chunks auxiliares despachados individualmente

Strings de erro relevantes:

- `"Not a PNG file"`
- `"PNG file corrupted by ASCII conversion"`
- `"Missing IHDR before IDAT"`
- `"Missing PLTE before IDAT"`

## Chamadas importantes

- `FUN_100bd3de`: leitura de bytes da fonte para memória.
- `FUN_100bce38`: verificação da assinatura PNG.
- `FUN_100bf750`: emissão de erro PNG.
- `FUN_100bf8db`: conversão big-endian de 32 bits.
- `FUN_100bcf05`: inicialização/atualização de CRC.
- `FUN_100bf911`: leitura do tipo do chunk.
- `FUN_100bd38d`: verificação/condição de parada para o chunk atual.
- `FUN_100c14db`: leitura/ignorar dados e CRC de um chunk.
- `FUN_100bfcb1`: handler do chunk `IHDR`.
- `FUN_100bff00`: handler do chunk associado à constante `0x100d3be4`.
- `FUN_100bfdbd`: handler do chunk associado à constante `0x100d3bec`.
- Handlers auxiliares: `FUN_100c0bcc`, `FUN_100c015f`, `FUN_100bff43`, `FUN_100c0d4c`, `FUN_100c0eba`, `FUN_100c0f5d`, `FUN_100c1126`, `FUN_100c0e17`, `FUN_100c0056`, `FUN_100c053f`, `FUN_100c070e`, `FUN_100c0878`, `FUN_100c131d`, `FUN_100c126b`, `FUN_100c0a37`, `FUN_100c13d9`.
- `_memcmp`: comparação do tipo do chunk com constantes.

## Pseudocódigo limpo

```c
void png_read_header(png_state *png, input_state *src)
{
    /* Verificação da assinatura PNG */
    if (png->sig_bytes_read < 8) {
        uint8 n = png->sig_bytes_read;
        uint8 remaining = 8 - n;

        read_bytes(png, src->buf + 0x20 + n, remaining);
        png->sig_bytes_read = 8;

        if (check_sig(src->buf + 0x20, n, remaining) != 0) {
            if (n < 4)
                png