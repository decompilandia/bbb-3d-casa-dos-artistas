# Relatório de função decompilada

## Nome provável
`crc32_update` / `CalcularCRC32` (inferência): atualização de CRC-32 padrão (polinômio 0xEDB88320, tabela pré-calculada), usando `param_1` como valor CRC anterior/seed.

## Assinatura inferida
```c
uint crc32_update(uint crc, const byte *dados, uint tamanho);
```

## Parâmetros
- `param_1` (`uint`): valor CRC anterior ou seed inicial. É invertido internamente (`~param_1`), padrão do CRC-32.
- `param_2` (`byte *`): ponteiro para buffer de bytes a processar.
- `param_3` (`uint`): quantidade de bytes a processar.

## Retorno
- `uint`: novo valor CRC-32 após processar o buffer.
- Se `param_2 == NULL`, retorna `0`.

## Passo a passo
1. Se o ponteiro de dados for nulo, retorna `0`.
2. Inverte `param_1` (`param_1 = ~param_1`), preparando o estado interno do CRC.
3. Se houver pelo menos 8 bytes (`param_3 >= 8`):
   - Calcula `uVar2 = param_3 >> 3` (número de blocos de 8 bytes).
   - Para cada bloco de 8 bytes, aplica 8 passos do CRC usando a tabela global:
     - `estado = tabela[(estado & 0xFF) ^ byte] ^ (estado >> 8)`.
   - Avança `param_2` em 8 bytes.
   - Decrementa `param_3` em 8 bytes.
   - Repete até consumir todos os blocos completos.
4. Processa os bytes restantes (0 a 7) um a um com a mesma fórmula.
5. Retorna `~param_1`, invertendo novamente o estado final.

## Globais / estruturas
- `DAT_10102c10`: tabela global de 256 entradas `uint32`, usada como lookup table do CRC-32.
  - Acesso: `DAT_10102c10 + índice * 4`.
  - Índice calculado como `(estado & 0xFF) ^ byte`.
- Não há estrutura complexa identificável além do array de 256 `uint32`.

## Chamadas importantes
- Nenhuma chamada de função externa identificada no corpo.
- Apenas acesso à tabela global `DAT_10102c10`.

## Pseudocódigo limpo
```c
uint crc32_update(uint crc, const byte *data, uint len)
{
    uint state;
    uint blocks;
    uint i;

    if (data == NULL) {
        return 0;
    }

    state = ~crc;

    if (len >= 8) {
        blocks = len >> 3;
        do {
            state = CRC_TABLE[(state & 0xFF) ^ data[0]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[1]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[2]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[3]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[4]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[5]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[6]] ^ (state >> 8);
            state = CRC_TABLE[(state & 0xFF) ^ data[7]] ^ (state >> 8);

            data += 8;
            len -= 8;
            blocks--;
        } while (blocks != 0);
    }

    for (i = 0; i < len; i++) {
        state = CRC_TABLE[(state & 0xFF) ^ data[i]] ^ (state >> 8);
    }

    return ~state;
}
```