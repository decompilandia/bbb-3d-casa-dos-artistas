# Relatório de tradução — `FUN_100da25e`

## Nome provável
`DecodeDeltaShortArray` / decodificador de array de `short` com delta adaptativo por bitstream.  
*(inferência: a função preenche um array de `short`, usa deltas acumulados e ajusta dinamicamente a largura de bits.)*

## Parâmetros
| Parâmetro | Tipo no decompilado | Uso inferido |
|---|---|---|
| `param_1` | `int` / ponteiro opaco | Fonte/bitstream de entrada; passado por endereço para `FUN_100da092`, que provavelmente inicializa/lê cabeçalho de bloco e avança a fonte. |
| `param_2` | `undefined2 *` inicialmente | Ponteiro de saída para array de `short`; depois da inicialização é reutilizado como estado inteiro de largura de bits (`bits`). |
| `param_3` | `uint` | Quantidade de `short` a decodificar. É consumida em blocos de até `0x4000`. |
| `param_4` | `char` | Modo de saída: `0` grava o delta atual (`iVar11`); diferente de `0` grava o acumulado (`iVar10`). *(inferência)* |

Retorno: `1` em sucesso, `0` em falha/entrada inválida.

## Passo a passo
1. Valida `param_2` e `param_1`; se algum for nulo, retorna `0`.
2. Zera o buffer de saída com `memset(param_2, 0, param_3 * 2)`.
3. Enquanto houver elementos restantes (`param_3 != 0`):
   1. Inicializa/lê um bloco com `FUN_100da092(&param_1)`; se falhar, retorna `0`.
   2. Define o tamanho do bloco como `min(param_3, 0x4000)`.
   3. Reinicia estado do bloco:
      - `delta = 0` (`iVar11`);
      - `accum = 0` (`iVar10`);
      - `outIndex = 0` (`uVar1`);
      - `bits = 17` (`param_2` reutilizado como inteiro).
   4. Para cada saída do bloco:
      1. Lê `bits` bits: `value = FUN_100da01f(bits)`.
      2. Se `bits < 7`:
         - Se `value == 1 << (bits - 1)`, lê 4 bits extras e faz `value = extra + 1`; então ajusta `bits`:
           - se `bits <= value`, `bits = value + 1`;
           - senão `bits = value`.
         - Caso contrário, estende sinal de `value` de `bits` para 16 bits.
      3. Se `7 <= bits <= 16`:
         - Calcula banda central em torno do máximo de `bits` bits.
         - Se `value` estiver fora dessa banda, estende sinal para 16 bits.
         - Se estiver na banda central, subtrai o limite inferior e ajusta `bits` como acima.
      4. Se `bits == 17`:
         - Se o bit 16 de `value` estiver limpo, usa `value` diretamente.
         - Se estiver setado, trata como escape e define `bits = (value & 0xff) + 1`.
      5. Se `bits > 17`, chama `FUN_100da0f4()` e falha (`return 0`).
      6. Acumula:
         - `delta += value` (com sinal quando aplicável);
         - `accum += delta`;
         - grava `accum` se `param_4 != 0`, senão grava `delta`;
         - avança cursor de saída.
   5. Chama `FUN_100da0f4()` para finalizar/alinhar o bloco.
   6. Subtrai o bloco processado de `param_3`.
4. Retorna `1`.

## Globais / estruturas / offsets
- Não há offsets explícitos de estrutura visíveis nesta função.
- O estado do bitstream não aparece como global nomeado no trecho; é manipulado indiretamente por `FUN_100da092`, `FUN_100da01f` e `FUN_100da0f4`. *(inferência)*
- Constantes relevantes:
  - `0x4000`: tamanho máximo de bloco.
  - `0x11` (17): largura inicial de bits.
  - `0x10000`: teste do bit 16 no modo de 17 bits.
  - `0xffff`: máscara/limite de 16 bits.

## Chamadas importantes
- `FUN_100da092(&param_1)`: inicialização/leitura de cabeçalho de bloco; retorna sucesso/falha e atualiza a fonte. *(inferência)*
- `FUN_100da01f(bits)`: leitura de `bits` bits do bitstream atual. *(inferência)*
- `FUN_100da0f4()`: finalização/flush/alinhamiento do bitstream após bloco ou em erro. *(inferência)*
- `_memset`: zera buffer de saída.

## Pseudocódigo limpo
```c
int DecodeDeltaShortArray(void *src, short *dst, uint count, char mode)
{
    if (src == NULL || dst == NULL)
        return 0;

    memset(dst, 0, count * sizeof(short));

    uint remaining = count;
    short *out = dst;

    while (remaining != 0) {
        if (!InitBitstreamBlock(&src))
            return 0;

        uint blockCount = (remaining < 0x4000) ? remaining : 0x4000;

        int delta = 0;
        int accum = 0;
        uint produced = 0;
        int bits = 17;

        while (produced < blockCount) {
            uint value = ReadBits(bits);

            if (bits < 7) {
                if (value == (1u << (bits - 1))) {
                    uint extra = ReadBits(4);
                    value = extra + 1;

                    if (bits <= value)
                        bits = value + 1;
                    else
                        bits = value;
                } else {
                    value = (uint)(short)(value << (16 - bits)) >> (16 - bits);
                }
            } else if (bits < 17) {
                int maxv = 0xffff >> (17 - bits);
                uint lowBand = (maxv - 8) & 0xffff;
                uint highBand = (maxv + 8) & 0xffff;

                if (value <= lowBand || highBand < value) {
                    value = (uint)(short)(value << (16 - bits)) >> (16 - bits);
                } else {
                    value -= lowBand;

                    if (bits <= value)
                        bits = value + 1;
                    else
                        bits = value;
                }
            } else if (bits == 17) {
                if ((value & 0x10000) != 0) {
                    bits = (value & 0xff) + 1;
                }
            } else {
                FlushBitstream();
                return 0;
            }

            delta += (int)value;
            accum += delta;

            *out++ = (mode == 0) ? (short)delta : (short)accum;
            produced++;
        }

        FlushBitstream();
        remaining -= blockCount;
    }

    return 1;
}
```