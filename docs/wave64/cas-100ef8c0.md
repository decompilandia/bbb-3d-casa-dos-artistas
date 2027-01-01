# Relatório de tradução — `FUN_100ef8c0`

## Nome provável
`AtualizaChecksumCRC32` (inferência), possivelmente rotina de cálculo/armazenamento de CRC-32 sobre dois buffers.

## Parâmetros
- `param_1`: ponteiro para uma estrutura de controle com dois buffers (inferência).
  - `param_1[0]`: ponteiro para o buffer principal.
  - `param_1[1]`: tamanho, em bytes, do buffer principal.
  - `param_1[2]`: ponteiro para o buffer secundário.
  - `param_1[3]`: tamanho, em bytes, do buffer secundário.

## Passo a passo
1. Se `param_1` for nulo, a função retorna sem fazer nada.
2. Zera 4 bytes no offset `0x16` do buffer principal (`*param_1 + 0x16` até `+0x19`), tratados como campo de checksum.
3. Inicializa o acumulador CRC em `0`.
4. Percorre o buffer principal byte a byte, atualizando o CRC com a tabela `DAT_1012346c`.
5. Percorre o buffer secundário byte a byte, continuando o mesmo acumulador CRC.
6. Escreve o CRC resultante nos 4 bytes do offset `0x16` do buffer principal, em ordem little-endian:
   - `+0x16`: byte menos significativo;
   - `+0x17`: segundo byte;
   - `+0x18`: terceiro byte;
   - `+0x19`: byte mais significativo.
7. Retorna.

## Globais e estruturas
- `DAT_1012346c`: tabela de 256 valores `uint32`, usada como tabela CRC (inferência: polinômio `0x04C11DB7`, variante CRC-32/MPEG-2).
- Estrutura apontada por `param_1` (inferência):
  - offset `0`: ponteiro para buffer principal;
  - offset `4`: tamanho do buffer principal;
  - offset `8`: ponteiro para buffer secundário;
  - offset `12`: tamanho do buffer secundário.
- Buffer principal:
  - offset `0x16` a `0x19`: campo de checksum de 4 bytes.

## Chamadas importantes
- Nenhuma chamada de função externa.
- Apenas acesso à tabela global `DAT_1012346c`.

## Pseudocódigo limpo

```c
void AtualizaChecksumCRC32(ControladorBuffers *ctrl)
{
    uint32_t crc = 0;
    int i;

    if (ctrl == NULL)
        return;

    /* Zera o campo de checksum antes do cálculo */
    ctrl->bufferPrincipal[0x16] = 0;
    ctrl->bufferPrincipal[0x17] = 0;
    ctrl->bufferPrincipal[0x18] = 0;
    ctrl->bufferPrincipal[0x19] = 0;

    /* CRC sobre o buffer principal */
    for (i = 0; i < ctrl->tamanhoPrincipal; i++) {
        crc = (crc << 8) ^
              tabelaCRC[((crc >> 24) ^ ctrl->bufferPrincipal[i]) & 0xFF];
    }

    /* CRC sobre o buffer secundário */
    for (i = 0; i < ctrl->tamanhoSecundario; i++) {
        crc = (crc << 8) ^
              tabelaCRC[((crc >> 24) ^ ctrl->bufferSecundario[i]) & 0xFF];
    }

    /* Armazena o resultado em little-endian no offset 0x16 */
    ctrl->bufferPrincipal[0x16] = (uint8_t)(crc);
    ctrl->bufferPrincipal[0x17] = (uint8_t)(crc >> 8);
    ctrl->bufferPrincipal[0x18] = (uint8_t)(crc >> 16);
    ctrl->bufferPrincipal[0x19] = (uint8_t)(crc >> 24);
}
```