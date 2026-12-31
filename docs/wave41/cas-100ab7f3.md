# Relatório de tradução — `FUN_100ab7f3`

## Nome provável (inferência)
`ClassificarImagem` / `ValidarFormatoImagem` — função que classifica/valida uma imagem (ou textura) conforme sua profundidade de bits e conteúdo de paleta/alfa.

## Parâmetros
- `param_1` (`uint`): handle/ponteiro opaco para a imagem (inferência). É preservado em `uVar2` antes de ser reutilizado como índice no ramo de 32 bits.

## Retorno
Código inteiro com significado provável (inferência):
- `0`: imagem 1-bit com paleta invertida (branco → preto).
- `1`: imagem 1-bit normal (preto → branco), ou imagem 4/8-bit com rampa de cinza válida, ou formato não suportado.
- `2`: imagem 16/24/32-bit sem alfa não-zero.
- `3`: paleta inválida.
- `4`: imagem 32-bit com pelo menos um pixel com alfa não-zero.

## Passo a passo
1. Obtém a profundidade/formato da imagem via `FUN_100aba3f(param_1)`.
2. Se o formato não for um dos valores esperados (`1`, `4`, `8`, `0x10`, `0x18`, `0x20`), retorna `1`.
3. **1 bit (`1`)**:
   - Obtém ponteiro de dados/paleta via `FUN_100abb8a`.
   - Verifica se a primeira entrada é preta (`RGB = 0,0,0`) e a segunda é branca (`RGB = 255,255,255`); nesse caso retorna `1`.
   - Verifica o caso invertido (primeira branca, segunda preta); nesse caso retorna `0`.
   - Caso contrário retorna `3`.
4. **4 ou 8 bits (`4`, `8`)**:
   - Obtém ponteiro da paleta via `FUN_100abb8a`.
   - Obtém quantidade de entradas via `FUN_100aba9b`.
   - Para cada entrada, exige que os três primeiros bytes sejam iguais entre si e iguais ao índice da entrada (rampa de cinza).
   - Se alguma entrada falhar, retorna `3`; se todas passarem, retorna `1`.
5. **16 ou 24 bits (`0x10`, `0x18`)**:
   - Retorna `2`.
6. **32 bits (`0x20`)**:
   - Obtém altura via `FUN_100aba29`.
   - Para cada linha, obtém ponteiro da linha via `FUN_100abb33`.
   - Obtém largura via `FUN_100aba13`.
   - Verifica o byte de alfa em offset `+3` de cada pixel; se algum for diferente de zero, retorna `4`.
   - Se nenhum alfa não-zero for encontrado, retorna `2`.

## Globais / estruturas (offsets observados)
Nenhuma global direta aparece no decompilado. Estruturas inferidas:
- Handle de imagem passado como `param_1`.
- Entrada de paleta com 4 bytes:
  - offset `0`: componente 0 (inferência: R ou B)
  - offset `1`: componente 1
  - offset `2`: componente 2
  - offset `3`: reservado/alfa não verificado no ramo de paleta
- Pixel 32-bit com 4 bytes:
  - offset `+3`: canal alfa (inferência)
- Linha de pixels acessada por ponteiro retornado por `FUN_100abb33`.

## Chamadas importantes
- `FUN_100aba3f`: obtém profundidade/formato da imagem (inferência).
- `FUN_100abb8a`: obtém ponteiro para dados/paleta da imagem (inferência).
- `FUN_100aba9b`: obtém quantidade de entradas da paleta (inferência).
- `FUN_100aba29`: obtém altura da imagem (inferência).
- `FUN_100abb33`: obtém ponteiro de uma linha/scanline (inferência).
- `FUN_100aba13`: obtém largura da imagem (inferência).

## Pseudocódigo limpo

```c
int ClassificarImagem(Image *img)
{
    int bits = ObterProfundidadeBits(img); // FUN_100aba3f

    if (bits == 1) {
        PaletteEntry *p = ObterDados(img); // FUN_100abb8a

        // Caso normal: primeira entrada preta, segunda branca
        if (p[0].c0 == 0 && p[0].c1 == 0 && p[0].c2 == 0) {
            if (p[1].c2 != 255) return 3;
            if (p[1].c1 == 255 && p[1].c0 == 255) return 1;
        }

        // Caso invertido: primeira entrada branca, segunda preta
        if (p[0].c2 == 255 && p[0].c1 == 255 && p[0].c0 == 255 &&
            p[1].c0 == 0 && p[1].c1 == 0 && p[1].c2 == 0) {
            return 0;
        }

        return 3;
    }

    if (bits == 4 || bits == 8) {
        byte *pal = ObterDados(img); // FUN_100abb8a
        int count = ObterTamanhoPaleta(img); // FUN_100aba9b

        for (int i = 0; i < count; i++) {
            if (pal[2] != pal[1] || pal[2] != pal[0] || pal[2] != (byte)i)
                return 3;
            pal += 4;
        }
        return 1;
    }

    if (bits == 0x10 || bits == 0x18) {
        return 2;
    }

    if (bits == 0x20) {
        int height = ObterAltura(img); // FUN_100aba29
        for (int y = 0; y < height; y++) {
            Pixel32 *row = ObterLinha(img, y); // FUN_100abb33
            int width = ObterLargura(img); // FUN_100aba13

            for (int x = 0; x < width; x++) {
                if (row[x].a != 0) // offset +3
                    return 4;
            }
        }
        return 2;
    }

    return 1; // formato não suportado (inferência)
}
```