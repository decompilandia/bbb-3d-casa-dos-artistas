# Relatório de função decompilada

## Nome provável
`Adler32_Update` / atualização de checksum Adler-32 (inferência).

## Assinatura provável
```c
uint Adler32_Update(uint adler, const byte *buf, uint len);
```

## Parâmetros
- `param_1` (`uint`): checksum Adler-32 anterior, codificado como `(s2 << 16) | s1`.
- `param_2` (`byte *`): ponteiro para buffer de entrada.
- `param_3` (`uint`): quantidade de bytes a processar.

## Retorno
- `uint`: novo checksum Adler-32, codificado como `(s2 << 16) | s1`.
- Se `param_2 == NULL`, retorna `1` (inferência: comportamento compatível com zlib).

## Passo a passo
1. Separa o estado combinado em dois acumuladores:
   - `s1 = param_1 & 0xFFFF`
   - `s2 = param_1 >> 16`
2. Se o buffer for nulo, define `s1 = 1` e retorna esse valor.
3. Enquanto ainda houver bytes (`param_3 != 0`):
   1. Define o tamanho do bloco como `min(param_3, 0x15B0)`.
   2. Subtrai esse tamanho de `param_3`.
   3. Se o bloco tiver mais de 15 bytes, processa em grupos de 16 bytes com laço desenrolado:
      - acumula cada byte em `s1`;
      - acumula os valores intermediários de `s1` em `s2`;
      - avança o ponteiro em 16 bytes.
   4. Processa os bytes restantes do bloco, um por um:
      - `s1 += *buf`
      - `buf++`
      - `s2 += s1`
   5. Reduz os acumuladores módulo `0xFFF1`:
      - `s1 %= 0xFFF1`
      - `s2 %= 0xFFF1`
4. Recombina e retorna `(s2 << 16) | s1`.

## Constantes relevantes
- `0x15B0` (`5552`): tamanho máximo de bloco por iteração (inferência: `NMAX` do Adler-32).
- `0xFFF1` (`65521`): módulo primo usado pelo Adler-32.
- `0x10` (`16`): tamanho do grupo processado de forma desenrolada.

## Globais / estruturas
- Nenhuma global ou estrutura identificada no código fornecido.
- A função opera apenas sobre parâmetros locais e ponteiro de buffer.

## Chamadas importantes
- Nenhuma chamada de função externa identificada.
- Apenas operações aritméticas, leitura de bytes e redução modular.

## Pseudocódigo limpo
```c
uint Adler32_Update(uint adler, const byte *buf, uint len)
{
    uint s1 = adler & 0xFFFF;
    uint s2 = adler >> 16;

    if (buf == NULL) {
        return 1;
    }

    while (len != 0) {
        uint block = (len < 0x15B0) ? len : 0x15B0;
        len -= block;

        if (block > 0x0F) {
            uint groups = block >> 4;
            block -= groups << 4;

            do {
                int a0 = s1 + buf[0];
                int a1 = a0 + buf[1];
                int a2 = a1 + buf[2];
                int a3 = a2 + buf[3];
                int a4 = a3 + buf[4];
                int a5 = a4 + buf[5];
                int a6 = a5 + buf[6];
                int a7 = a6 + buf[7];
                int a8 = a7 + buf[8];
                int a9 = a8 + buf[9];
                int a10 = a9 + buf[10];
                int a11 = a10 + buf[11];
                int a12 = a11 + buf[12];
                int a13 = a12 + buf[13];
                int a14 = a13 + buf[14];
                int a15 = a14 + buf[15];

                s1 = a15;
                s2 += a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7 +
                      a8 + a9 + a10 + a11 + a12 + a13 + a14 + a15;

                buf += 16;
                groups--;
            } while (groups != 0);
        }

        while (block != 0) {
            s1 += *buf;
            buf++;
            s2 += s1;
            block--;
        }

        s1 %= 0xFFF1;
        s2 %= 0xFFF1;
    }

    return (s2 << 16) | s1;
}
```