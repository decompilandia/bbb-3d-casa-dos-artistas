# Relatório de decompilação — `FUN_100acdf3`

## Nome provável
**Carregador de imagem TGA → DIB** (inferência).  
A função lê um cabeçalho TGA de 18 bytes, interpreta largura, altura, profundidade, descritor, mapa de cores e tipo de imagem, aloca um DIB via fábrica fornecida e decodifica os pixels, com suporte a RLE.

## Assinatura inferida
```c
void* LoadTGA(void* dibFactory,        // [EBP+0x08]
              void* fileReaderVTable,  // [EBP+0x0C]
              void* fileHandle,        // [EBP+0x10]
              unsigned char flags);     // [EBP+0x18] (inferência)
```
Retorno: handle do DIB criado, ou `0` em caso de formato não suportado/falha.  
Em falha de alocação do DIB, lança exceção C++ com a string `s_DIB_allocation_failed_10117a40`.

## Parâmetros e offsets observados
| Offset | Uso |
|---|---|
| `[EBP+0x08]` | Fábrica/gerenciador de DIB. Vtable usada: `+0` criar DIB, `+8` liberar DIB, `+0x34` (`[13]`) obter ponteiro de bits/paleta. |
| `[EBP+0x0C]` | Vtable de leitura de arquivo: `[0]` leitura, `[2]` seek, `[3]` tell/posição. |
| `[EBP+0x10]` | Handle/fluxo de arquivo passado às funções da vtable. |
| `[EBP+0x18]` | Flags/opções (inferência); também reutilizado como buffer temporário de 3 bytes para leitura de paleta. |

## Variáveis locais/offsets importantes
| Offset | Significado inferido |
|---|---|
| `EBP-0x60` | Buffer do cabeçalho TGA (18 bytes). |
| `EBP-0x54` | Largura (`ushort`). |
| `EBP-0x52` | Altura (`ushort`). |
| `EBP-0x50` | Profundidade em bits (`byte`): 8, 15/16, 24, 32. |
| `EBP-0x4F` | Descritor TGA (`byte`): bits de alfa, orientação. |
| `EBP-0x5E` | Tipo de imagem TGA (`byte`): 1/3/9/11 para 8 bpp; 2/10 para true-color. |
| `EBP-0x5F` | Tipo de mapa de cores (`byte`). |
| `EBP-0x5D` | Origem do mapa de cores (`ushort`). |
| `EBP-0x5B` | Tamanho do mapa de cores (`ushort`). |
| `EBP-0x59` | Tamanho da entrada do mapa de cores (`byte`). |
| `EBP-0x2C` | Flag derivada do descritor: `(~descritor >> 4) & 1`. |
| `EBP-0x24` | Flag de orientação vertical: `descritor >> 5 & 1`. |
| `EBP-0x30` | Bytes por linha (stride) do DIB/imagem. |
| `EBP-0x28` | Posição inicial no arquivo; reutilizada como offset X dentro da linha em decodificação RLE. |
| `EBP-0x20` | Handle do DIB alocado/retornado. |
| `EBP-0x24`/`EBP-0x2C` | Usados para seleção de ordem de linhas e chamada a `FUN_100ada83`. |

## Fluxo passo a passo
1. Chama `FUN_10099a6c()` (prólogo/cookie de segurança — inferência).
2. Se `fileHandle == 0`, retorna `0`.
3. Obtém a vtable de leitura e salva a posição atual do arquivo em `EBP-0x28` via `reader[3]`.
4. Lê 18 bytes do cabeçalho TGA em `EBP-0x60`.
5. Calcula:
   - `EBP-0x2C = (~descritor >> 4) & 1`;
   - `EBP-0x30 = (largura * profundidade + 7) / 8`;
   - `EBP-0x24 = descritor >> 5 & 1`.
6. Faz seek relativo para pular o campo de ID (`idLength` bytes), se houver.
7. Conforme a profundidade:
   - **8 bpp**: aloca DIB 8 bits; preenche paleta (escala de cinza se não houver mapa de cores; caso contrário lê entradas do arquivo).
   - **15/16 bpp**: aloca DIB 16 ou 24 bits conforme flags; converte canais de 5 bits para 8 bits quando necessário.
   - **24 bpp**: aloca DIB 24 bits.
   - **32 bpp**: aloca DIB 16/24/32 bits conforme flags e orientação.
8. Se a alocação falhar, lança exceção `DIB allocation failed`.
9. Para formatos true-color, reposiciona o arquivo no início dos pixels, pulando cabeçalho, ID e mapa de cores.
10. Decodifica conforme o tipo de imagem:
    - Tipos não comprimidos: lê linhas diretamente, respeitando ordem normal ou invertida.
    - Tipos RLE (9, 10, 11): decodifica runs literais/repetidos, escrevendo nas linhas obtidas por `FUN_100ada83`.
11. Em formato não suportado, libera o DIB via `factory[2]` e retorna `0`.
12. Em sucesso, retorna o handle do DIB (`EBP-0x20`).

## Formatos/ramos suportados (inferência)
- 8 bpp: tipos TGA 1, 3, 9, 11.
- 15/16 bpp: tipos TGA 2, 10.
- 24 bpp: tipo TGA 2 ou 10.
- 32 bpp: tipo TGA 2 ou 10.
- Mapa de cores opcional para 8 bpp.
- Orientação horizontal/vertical derivada do descritor TGA.

## Chamadas importantes
- `FUN_10099a6c()` — prólogo/segurança (inferência).
- `FUN_100ada83(factory, dib, row, flipFlag)` — retorna ponteiro para a linha solicitada do DIB (inferência).
- `factory[0]` — criação do DIB.
- `factory[2]` — liberação do DIB.
- `factory[13]` — obtenção de ponteiro de bits/paleta.
- `reader[0]` — leitura de bytes.
- `reader[2]` — seek.
- `reader[3]` — tell/posição atual.
- `__CxxThrowException_8` — lançamento da exceção de falha de alocação.

## Pseudocódigo limpo
```c
void* LoadTGA(void* factory, Reader* reader, File* file, unsigned char flags)
{
    if (!file) return 0;

    long startPos = reader->tell(file);
    TgaHeader h;
    reader->read(&h, 18, 1, file);

    int flipH = (~h.descriptor >> 4) & 1;
    int bytesPerRow = (h.width * h.bitsPerPixel + 7) / 8;
    int flipV = (h.descriptor >> 5) & 1;

    reader->seek(file, h.idLength, SEEK