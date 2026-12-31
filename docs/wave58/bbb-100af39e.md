# Relatório de função decompilada

## Nome provável
`LerBits` / `BitStream_ReadBits` — leitor de N bits de um fluxo de bits (inferência).

## Assinatura
```c
uint LerBits(int *stream, uint numBits);
```

## Parâmetros
- `stream` (`param_1`): ponteiro para estrutura de estado do bitstream.
- `numBits` (`param_2`): quantidade de bits a ler.

## Campos da estrutura `stream` (offsets em `int`)
- `stream[0]` (offset `0`): posição atual em bytes.
- `stream[1]` (offset `4`): deslocamento de bit dentro do byte atual, 0..7.
- `stream[2]` (offset `8`): não usado nesta função.
- `stream[3]` (offset `12`): ponteiro para o byte atual de leitura (`byte *`).
- `stream[4]` (offset `16`): tamanho total do fluxo em bytes (inferência).

## Passo a passo
1. Guarda o deslocamento de bit atual em `bitOffset = stream[1]`.
2. Calcula `totalBits = numBits + bitOffset`.
3. Calcula `maskIndex = numBits * 4` para acessar a tabela global de máscaras.
4. Verifica limites:
   - Se `stream[0] + 4 < stream[4]`, considera que há bytes suficientes à frente.
   - Caso contrário, testa se os bits solicitados cabem no restante do fluxo: `totalBits + stream[0] * 8 <= stream[4] * 8`.
   - Se não couberem, define retorno como `0xffffffff` e não lê os bits.
5. Se a leitura for permitida:
   - Lê o byte atual e desloca para a direita por `bitOffset`.
   - Se `totalBits > 8`, incorpora o próximo byte deslocado por `8 - bitOffset`.
   - Se `totalBits > 16`, incorpora o terceiro byte deslocado por `16 - bitOffset`.
   - Se `totalBits > 24`, incorpora o quarto byte deslocado por `24 - bitOffset`.
   - Se `totalBits > 32` e `bitOffset != 0`, incorpora o quinto byte deslocado por `32 - bitOffset`.
   - Aplica a máscara `DAT_100f5b50[numBits]`, limitando o resultado a `numBits` bits.
6. Atualiza o estado:
   - `stream[3] += totalBits / 8`
   - `stream[0] += totalBits / 8`
   - `stream[1] = totalBits & 7`
7. Retorna o valor lido ou `0xffffffff` se não houve bits suficientes.

## Globais / estruturas
- `DAT_100f5b50`: tabela global de máscaras de bits, acessada em `DAT_100f5b50 + numBits * 4`. Provavelmente contém valores do tipo `(1 << n) - 1` (inferência).

## Chamadas importantes
- Nenhuma chamada de função externa; apenas acesso à tabela global de máscaras.

## Pseudocódigo limpo
```c
uint LerBits(int *stream, uint numBits)
{
    int bitOffset = stream[1];
    uint totalBits = numBits + bitOffset;
    int maskIndex = numBits * 4;
    uint result = 0xffffffff;

    if (stream[0] + 4 < stream[4] ||
        (result = 0xffffffff, (int)(totalBits + stream[0] * 8) <= stream[4] * 8))
    {
        byte *p = (byte *)stream[3];

        result = (uint)(*p >> (bitOffset & 0x1f));

        if ((int)totalBits > 8) {
            result |= (uint)p[1] << ((8 - bitOffset) & 0x1f);

            if ((int)totalBits > 16) {
                result |= (uint)p[2] << ((16 - bitOffset) & 0x1f);

                if ((int)totalBits > 24) {
                    result |= (uint)p[3] << ((24 - bitOffset) & 0x1f);

                    if ((int)totalBits > 32 && bitOffset != 0) {
                        result |= (uint)p[4] << ((32 - bitOffset) & 0x1f);
                    }
                }
            }
        }

        result &= *(uint *)(&DAT_100f5b50 + maskIndex);
    }

    stream[3] += (int)totalBits / 8;
    stream[0] += (int)totalBits / 8;
    stream[1] = totalBits & 7;

    return result;
}
```