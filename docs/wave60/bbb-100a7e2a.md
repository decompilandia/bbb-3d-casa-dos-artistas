# Relatório de Tradução — `FUN_100a7e2a`

## Nome provável
`CalcularChecksumCRC` / `AtualizarCRCDoAsset` (inferência) — função que calcula um CRC/checksum de 32 bits sobre dois buffers associados a uma estrutura de asset/arquivo em memória e grava o resultado no próprio buffer primário.

## Parâmetros
- `param_1` (`int *`): ponteiro para estrutura de 4 campos (inferência):
  - `[0]` (`int`): ponteiro para o buffer primário de bytes (`dados1`).
  - `[1]` (`int`): tamanho em bytes do buffer primário (`len1`).
  - `[2]` (`int`): ponteiro para o buffer secundário de bytes (`dados2`).
  - `[3]` (`int`): tamanho em bytes do buffer secundário (`len2`).

## Passo a passo
1. Inicializa o acumulador `uVar1 = 0`.
2. Se `param_1` for nulo, retorna sem fazer nada.
3. Zera os 4 bytes de checksum no buffer primário nos offsets `0x16..0x19` (para que o valor antigo não participe do cálculo).
4. Itera sobre o buffer primário (`*param_1`, `param_1[1]` bytes), atualizando `uVar1` com a fórmula de CRC baseada em tabela: `uVar1 = (uVar1 << 8) ^ tabela[((byte ^ (uVar1 >> 24)) & 0xFF)]`.
5. Itera sobre o buffer secundário (`param_1[2]`, `param_1[3]` bytes) com a mesma fórmula, continuando o acumulador.
6. Grava o resultado de 32 bits no buffer primário nos offsets `0x16..0x19` em ordem little-endian (byte 0 = LSB).

## Globais / estruturas (offsets)
- `DAT_100ef02c`: tabela de lookup de CRC de 256 entradas × 4 bytes (1024 bytes) (inferência: tabela de polinômio CRC).
- Estrutura apontada por `param_1`: campos em índices 0..3 (ponteiros/tamanhos).
- Buffer primário: offsets `0x16`, `0x17`, `0x18`, `0x19` = campo de checksum de 4 bytes.

## Chamadas importantes
- Nenhuma chamada de função; apenas acesso à tabela global `DAT_100ef02c`.

## Pseudocódigo limpo

```c
void CalcularChecksumCRC(AssetMem *asset)
{
    uint32_t crc = 0;

    if (asset == NULL) return;

    // zera checksum antigo para não afetar o cálculo
    asset->dados1[0x16] = 0;
    asset->dados1[0x17] = 0;
    asset->dados1[0x18] = 0;
    asset->dados1[0x19] = 0;

    // buffer primário
    for (int i = 0; i < asset->len1; i++) {
        uint8_t b = asset->dados1[i];
        crc = (crc << 8) ^ CRC_TABLE[((b ^ (crc >> 24)) & 0xFF)];
    }

    // buffer secundário
    for (int i = 0; i < asset->len2; i++) {
        uint8_t b = asset->dados2[i];
        crc = (crc << 8) ^ CRC_TABLE[((b ^ (crc >> 24)) & 0xFF)];
    }

    // grava resultado little-endian
    asset->dados1[0x16] = (uint8_t)(crc);
    asset->dados1[0x17] = (uint8_t)(crc >> 8);
    asset->dados1[0x18] = (uint8_t)(crc >> 16);
    asset->dados1[0x19] = (uint8_t)(crc >> 24);
}
```