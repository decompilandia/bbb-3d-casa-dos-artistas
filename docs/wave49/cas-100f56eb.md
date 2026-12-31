# Relatório de função decompilada

## Nome provável
`DecodeCanonicalHuffmanSymbol` (inferência): decodifica um símbodo a partir de uma tabela de Huffman canônico e de um fluxo de bits.

## Assinatura provável
```c
uint DecodeCanonicalHuffmanSymbol(void *table, void *bitstream);
```
- `table` (`param_1`): ponteiro para estrutura/tabela de decodificação.
- `bitstream` (`param_2`): contexto ou fluxo de bits.
- Retorno: índice do símbodo decodificado, ou `0xffffffff` em caso de erro/EOF (inferência).

## Passo a passo
1. Lê `minBits` da estrutura (`+0x20`) e tenta ler essa quantidade de bits do fluxo.
2. Se a leitura inicial falhar (`< 0`), define o intervalo de busca como `[0, total)`, onde `total = *(int *)(table + 0x08)`.
3. Se a leitura inicial for bem-sucedida, consulta a tabela rápida em `+0x1c` usando o valor lido.
   - Se o bit mais alto da entrada estiver limpo, trata-se de caso terminal: obtém um comprimento em `+0x18`, ajusta o fluxo de bits e retorna `entrada - 1`.
   - Se o bit mais alto estiver setado, extrai `low` e `high` do intervalo de símbodos a pesquisar.
4. Lê até `maxBits` (`+0x24`) bits do fluxo.
   - Se falhar, tenta quantidades menores de bits, até pelo menos 2.
   - Se nenhuma leitura funcionar, retorna `0xffffffff`.
5. Transforma o valor lido com `FUN_100f57f0`.
6. Faz busca binária no array de códigos em `+0x10`, restringindo o intervalo `[low, high)`.
7. Obtém o comprimento do código do símbodo encontrado em `+0x18`.
8. Se a quantidade de bits efetivamente lida for menor que esse comprimento, ajusta o fluxo e retorna `0xffffffff`.
9. Caso contrário, ajusta o fluxo pelo comprimento do código e retorna o índice `low`.

## Estrutura / offsets observados
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x08` | `int` | total de símbodos/entradas da tabela |
| `+0x10` | `uint *` | array de códigos para busca binária |
| `+0x18` | `signed char *` | array de comprimentos de código por símbodo |
| `+0x1c` | `uint *` | tabela rápida indexada pelos primeiros `minBits` |
| `+0x20` | `int` | quantidade mínima de bits lidos inicialmente |
| `+0x24` | `int` | quantidade máxima de bits lidos |

## Chamadas importantes
- `FUN_100f5319(bitstream, n)`: lê `n` bits do fluxo; retorna valor lido ou negativo em falha/EOF (inferência).
- `FUN_100f53ad(bitstream, n)`: ajusta/avança/devolve bits no fluxo (inferência; papel exato não confirmado).
- `FUN_100f57f0(valor)`: transforma o valor lido em código comparável à tabela (inferência).

## Pseudocódigo limpo
```c
uint DecodeCanonicalHuffmanSymbol(DecoderTable *t, BitReader *bs)
{
    int minBits = t->minBits;          // +0x20
    int maxBits = t->maxBits;          // +0x24
    int total   = t->numSymbols;       // +0x08

    int low = 0;
    int high = total;

    int first = ReadBits(bs, minBits); // FUN_100f5319
    if (first < 0) {
        low = 0;
        high = total;
    } else {
        uint entry = t->fastTable[first]; // +0x1c
        if ((entry & 0x80000000) == 0) {
            int len = t->lengths[entry - 1]; // +0x18
            AdjustBits(bs, len);             // FUN_100f53ad
            return entry - 1;
        }
        low  = (entry >> 15) & 0x7fff;
        high = total - (entry & 0x7fff);
    }

    int bitsRead = maxBits;
    int code = ReadBits(bs, bitsRead); // FUN_100f5319
    if (code < 0) {
        do {
            if (bitsRead < 2) break;
            bitsRead--;
            code = ReadBits(bs, bitsRead);
        } while (code < 0);

        if (code < 0)
            return 0xffffffff;
    }

    uint value = Transform(code); // FUN_100f57f0

    int remaining = high - low;
    if (remaining > 1) {
        do {
            int half = remaining >> 1;
            int less = (value < t->codes[low + half]); // +0x10

            high -= (less ? half : 0);
            low  += (less ? 0 : half);

            remaining = high - low;
        } while (remaining > 1);
    }

    int len = t->lengths[low]; // +0x18
    if (bitsRead < len) {
        AdjustBits(bs, bitsRead); // FUN_100f53ad
        return 0xffffffff;
    }

    AdjustBits(bs, len); // FUN_100f53ad
    return (uint)low;
}
```