# Relatório de tradução da função `FUN_100ab6d6`

## Nome provável
`CriarSuperficieImagemDIB` / alocador de bloco de imagem com cabeçalho DIB embutido (inferência).

## Assinatura observada
```c
int *FUN_100ab6d6(int param_1, undefined4 param_2, int param_3,
                   undefined4 param_4, undefined4 param_5, undefined4 param_6)
```

## Parâmetros inferidos
- `param_1`: largura em pixels (inferência).
- `param_2`: fonte/objeto cuja altura é obtida por `FUN_100f84ce(param_2)` (inferência).
- `param_3`: profundidade de cor em bits por pixel (inferência), usada para calcular bytes por linha e paleta.
- `param_4`, `param_5`, `param_6`: valores armazenados no bloco-base nos offsets `+0`, `+4` e `+8` (sem nome semântico confirmado).

## Passo a passo
1. Aloca um handle de 4 bytes (`piVar1`).
2. Obtém `iVar2 = FUN_100f84ce(param_2)`, interpretado como altura (inferência).
3. Calcula `iVar3 = 1 << (param_3 & 0x1f)`, ou seja, número de cores da paleta para profundidades pequenas.
4. Define `local_8` como `iVar3` apenas se `2 <= iVar3 <= 0x100`; caso contrário, `0`.
5. Calcula o tamanho total do bloco:
   - bytes por linha: `((param_1 * param_3 + 7) / 8 + 3) & ~3`
   - área de pixels: `bytes_por_linha * iVar2`
   - mais `0x13c` bytes de cabeçalho/estrutura
   - mais `local_8 * 4` bytes de paleta
6. Aloca o bloco principal (`_Dst`) e zera com `memset`.
7. Preenche campos iniciais do bloco-base:
   - offset `+0`: `param_4`
   - offset `+4`: `param_5`
   - offset `+8`: `param_6`
   - offset `+12`: `0`
   - offset `+16` (byte): `0`
8. Obtém via `FUN_100abbd0(piVar1)` um ponteiro para um cabeçalho embutido, preenchido como `BITMAPINFOHEADER`:
   - `biSize = 0x28`
   - `biWidth = param_1`
   - `biHeight = iVar2`
   - `biPlanes = 1`
   - `biBitCount = param_3`
   - `biCompression = 0`
   - campos de paleta/quantidade em offsets `+8` e `+9` do cabeçalho recebem `iVar3` ou `0`
9. Retorna o handle `piVar1`.
10. Em caso de falha de alocação do bloco principal, libera o handle com `FUN_1009a7ab(piVar1)` e retorna `NULL`.

## Globais / estruturas e offsets observados
- Handle alocado: 4 bytes, contém ponteiro para o bloco principal em offset `+0`.
- Bloco principal:
  - `+0`: `param_4`
  - `+4`: `param_5`
  - `+8`: `param_6`
  - `+12`: `0`
  - `+16` (byte): `0`
- Cabeçalho retornado por `FUN_100abbd0` (offset interno do bloco não determinado pelo trecho):
  - `+0`: `0x28` (`biSize`)
  - `+4`: largura (`biWidth`)
  - `+8`: altura (`biHeight`)
  - `+12` (word): `1` (`biPlanes`)
  - `+14` (word): profundidade (`biBitCount`)
  - `+16`: `0` (`biCompression`)
  - `+8` (dword do cabeçalho, após os campos acima no layout observado): quantidade de paleta
  - `+9` (dword do cabeçalho): quantidade de paleta

## Chamadas importantes
- `_malloc`: alocação do handle e do bloco principal.
- `FUN_100f84ce`: obtém altura a partir de `param_2`.
- `FUN_100abbd0`: retorna ponteiro para cabeçalho embutido no bloco.
- `_memset`: zera o bloco alocado.
- `FUN_1009a7ab`: liberação do handle em caso de falha (inferência).

## Pseudocódigo limpo
```c
int *CriarSuperficieImagemDIB(int largura, void *fonteAltura, int bpp,
                             undefined4 campo0, undefined4 campo1, undefined4 campo2)
{
    int *handle = malloc(4);
    if (!handle) return NULL;

    int altura = FUN_100f84ce(fonteAltura);
    int paleta = 1 << (bpp & 0x1f);

    int qtdPaleta = paleta;
    if (paleta > 0x100 || paleta < 2)
        qtdPaleta = 0;

    size_t bytesPorLinha = ((largura * bpp + 7) / 8 + 3) & ~3;
    size_t tamanho = bytesPorLinha * altura + 0x13c + qtdPaleta * 4;

    void *bloco = malloc(tamanho);
    handle[0] = (int)bloco;
    if (!bloco) {
        FUN_1009a7ab(handle);
        return NULL;
    }

    memset(bloco, 0, tamanho);

    undefined4 *base = (undefined4 *)bloco;
    base[0] = campo0;
    base[1] = campo1;
    base[2] = campo2;
    base[3] = 0;
    ((unsigned char *)base)[16] = 0;

    undefined4 *hdr = (undefined4 *)FUN_100abbd0(handle);
    hdr[4] = 0;
    hdr[2] = altura;
    *(unsigned short *)((char *)hdr + 0x0e) = (unsigned short)bpp;
    hdr[0] = 0x28;
    hdr[1] = largura;
    *(unsigned short *)(hdr + 3) = 1;

    if (paleta > 0x100 || paleta < 2)
        paleta = 0;

    hdr[8] = paleta;
    hdr[9] = paleta;

    return handle;
}
```