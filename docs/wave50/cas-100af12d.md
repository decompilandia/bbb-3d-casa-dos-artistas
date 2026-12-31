# Relatório de tradução — `FUN_100af12d`

## Nome provável
`LoadBMPFromStream` / `ReadBMPHeaderAndDispatch` (inferência): localiza um cabeçalho BMP em um stream, lê o `BITMAPFILEHEADER`, identifica o tamanho do cabeçalho DIB (`biSize`) e delega a decodificação ao decodificador correspondente.

## Assinatura provável
```c
int LoadBMPFromStream(void *dstOrImage, StreamOps *stream, int streamHandle,
                      int unusedParam, int flags);
```

- `param_1`: objeto/imagem/destino passado aos decodificadores (inferência).
- `param_2`: ponteiro para tabela de operações do stream (`read`, `seek`, `tell`).
- `param_3`: handle/identificador do stream/arquivo.
- `param_4`: não usado nesta função (inferência).
- `param_5`: repassado aos decodificadores (provavelmente flags/opções) (inferência).

## Operações do stream usadas
- `param_2[0]`: leitura (`fread`-like).
- `param_2[2]`: seek/posicionamento.
- `param_2[3]`: tell/posição atual.

## Passo a passo
1. Se `streamHandle == 0`, retorna `0`.
2. Salva a posição inicial do stream em `startPos`.
3. Lê 2 bytes para uma assinatura temporária.
4. Enquanto essa assinatura for igual a `DAT_10117bb8`, pula um bloco de 14 bytes e lê a próxima assinatura de 2 bytes.
5. Recua 2 bytes, voltando ao início do bloco não reconhecido.
6. Lê 14 bytes para a estrutura equivalente a `BITMAPFILEHEADER`:
   - 2 bytes: tipo/assinatura (`bfType`);
   - 4 bytes: tamanho do arquivo (`bfSize`);
   - 2 bytes: reservado (`bfReserved1`);
   - 2 bytes: reservado (`bfReserved2`);
   - 4 bytes: offset dos pixels (`bfOffBits`).
7. Lê 4 bytes para `biSize` (tamanho do cabeçalho DIB).
8. Recua 4 bytes, posicionando no início do cabeçalho DIB.
9. Despacha conforme `biSize`:
   - `0x28`: chama `FUN_100af246`;
   - `0x0c`: chama `FUN_100afd76`;
   - menor que `0x41`: chama `FUN_100af7c3`.
10. Em todos os casos de despacho, passa `startPos + bfOffBits` como offset absoluto dos dados de pixel.
11. Se nenhum caso se aplicar, retorna `0`.

## Globais / estruturas
- `DAT_10117bb8`: assinatura de 2 bytes usada para pular blocos anteriores ao BMP (valor exato não determinado pelo decompilado) (inferência).
- Estrutura lida em 14 bytes: equivalente a `BITMAPFILEHEADER`.
- `local_8` (`uint`): `biSize`, tamanho do cabeçalho DIB.
- `local_e` (`int`): `bfOffBits`, offset dos pixels relativo ao início do BMP.

## Chamadas importantes
- `FUN_100af246`: decodificador para cabeçalho DIB de 40 bytes (`BITMAPINFOHEADER`).
- `FUN_100afd76`: decodificador para cabeçalho DIB de 12 bytes (`BITMAPCOREHEADER`).
- `FUN_100af7c3`: decodificador para outros cabeçalhos DIB menores que `0x41`.
- `_memcmp`: compara a assinatura lida com `DAT_10117bb8`.

## Pseudocódigo limpo
```c
uint32_t ReadBMPHeaderAndDispatch(void *dst, StreamOps *stream, int handle,
                                  int unused, int flags)
{
    int startPos;
    uint16_t signature;
    BitmapFileHeader fileHeader;
    uint32_t dibHeaderSize;

    if (handle == 0)
        return 0;

    startPos = stream->tell(handle);

    stream->read(&signature, 2, 1, handle);
    while (memcmp(&signature, &DAT_10117bb8, 2) == 0) {
        stream->read(&fileHeader.bfSize, 4, 1, handle);
        stream->read(&fileHeader.bfReserved1, 2, 1, handle);
        stream->read(&fileHeader.bfReserved2, 2, 1, handle);
        stream->read(&fileHeader.bfOffBits, 4, 1, handle);
        stream->read(&signature, 2, 1, handle);
    }

    stream->seek(handle, -2, 1);
    stream->read(&fileHeader, 14, 1, handle);
    stream->read(&dibHeaderSize, 4, 1, handle);
    stream->seek(handle, -4, 1);

    if (dibHeaderSize == 0x28)
        return FUN_100af246(dst, stream, handle, flags, startPos + fileHeader.bfOffBits);

    if (dibHeaderSize == 0x0c)
        return FUN_100afd76(dst, stream, handle, flags, startPos + fileHeader.bfOffBits);

    if (dibHeaderSize < 0x41)
        return FUN_100af7c3(dst, stream, handle, flags, startPos + fileHeader.bfOffBits);

    return 0;
}
```