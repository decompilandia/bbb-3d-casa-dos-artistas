# Relatório de tradução: `FUN_100afd76`

## Nome provável
`LoadBMP_CoreHeader` / leitor de BMP com cabeçalho `BITMAPCOREHEADER` (OS/2), inferência.

## Assinatura inferida
```c
void* LoadBMP_CoreHeader(
    void* factory,        // EBP+0x08: objeto com vtable (criador/alocador de DIB)
    void* stream,         // EBP+0x0C: objeto de leitura com vtable
    void* fileHandle,     // EBP+0x10: handle/arquivo passado às operações de leitura/busca
    int   pixelDataOffset // EBP+0x18: offset absoluto dos pixels, usado nos formatos paletizados
);
```

## Parâmetros e variáveis locais
- `factory` (`EBP+0x08`): objeto cujo primeiro dword é vtable; cria e consulta DIBs.
- `stream` (`EBP+0x0C`): objeto cujo primeiro dword é vtable; métodos de leitura e seek.
- `fileHandle` (`EBP+0x10`): passado como último/primeiro argumento às chamadas de leitura/busca.
- `pixelDataOffset` (`EBP+0x18`): offset de dados de pixel; reutilizado como variável local em alguns ramos.
- Buffer de cabeçalho em `EBP-0x40`, 12 bytes (`BITMAPCOREHEADER`).
- `width` = `*(ushort*)(EBP-0x3C)` (`uVar11`).
- `height` = `*(ushort*)(EBP-0x3A)` (`uVar9`), salvo em `EBP-0x18`.
- `bitCount` = `*(ushort*)(EBP-0x36)` (`uVar8`).
- `rowBytes` = `((bitCount * width + 7) / 8 + 3) & ~3` (`uVar10`).
- Buffer temporário de paleta em `EBP-0x14`, 3 bytes.
- Ponteiro de DIB retornado em `iVar5`.

## Passo a passo
1. Chama `FUN_10099a6c()` (configuração/prológo, inferência).
2. Lê 12 bytes do cabeçalho via `stream->Read(buffer, 12, 1, fileHandle)`.
3. Extrai `width`, `height` e `bitCount` do cabeçalho OS/2.
4. Calcula `rowBytes`, o tamanho de uma linha de pixels com padding para 4 bytes.
5. Se `bitCount` for 1, 4 ou 8:
   - Calcula tamanho da paleta: `1 << bitCount`, aceitando apenas valores entre 2 e 256.
   - Cria DIB com `factory->CreateDIB(width, height, bitCount, 0, 0, 0)`.
   - Se falhar, lança exceção com `s_DIB_allocation_failed_10117a40`.
   - Zera campos `+0x18` e `+0x1C` da estrutura retornada por `factory->GetInfo(dib)`.
   - Obtém ponteiro de paleta via `factory->GetPalette(dib)`.
   - Para cada entrada, lê 3 bytes e armazena em formato de 4 bytes (`RGB`/`BGR` conforme leitura).
   - Faz seek para `pixelDataOffset`.
   - Se `height < 1`, percorre linhas usando `FUN_100f84ce(height)` e `factory->GetScanLine(dib, height - row - 1)`.
   - Caso contrário, lê todo o bloco de pixels de uma vez em `factory->GetPixels(dib)`.
6. Se `bitCount == 16`:
   - Cria DIB com máscaras `0x1F`, `0x3E0`, `0x7C00`.
   - Zera campos `+0x18` e `+0x1C` da info.
   - Lê `rowBytes * height` bytes diretamente em `factory->GetPixels(dib)`.
7. Se `bitCount` for 24 ou 32:
   - Cria DIB com máscaras `0xFF`, `0xFF00`, `0xFF0000`.
   - Zera campos `+0x18` e `+0x1C