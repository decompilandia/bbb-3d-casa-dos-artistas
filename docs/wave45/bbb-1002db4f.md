# Relatório de tradução — `FUN_1002db4f`

## Nome provável (inferência)
`Font::DesenharTexto` / rotina de renderização de string em imagem temporária e blit para destino.  
A função recebe um objeto-fonte (`this`), uma cor, coordenadas de destino e um descritor de texto, renderiza os glifos em um buffer interno e depois copia esse buffer para a tela/buffer atual.

## Assinatura provável
```c
void __thiscall Font_DrawText(
    void* this,          // param_1
    unused,              // param_2 (não usado no corpo)
    uint color,          // param_3, usado como cor e depois sobrescrito como índice
    int destX,           // param_4
    int destY,           // param_5
    TextDesc* text       // param_6
);
```

## Parâmetros
- `param_1` (`this`): objeto-fonte/renderizador.
- `param_2`: parâmetro não utilizado no corpo (inferência: pode ser modo/flags não usado nesta versão).
- `param_3`: inicialmente usado como cor; depois reutilizado como índice do loop.
- `param_4`: coordenada X de destino do texto renderizado.
- `param_5`: coordenada Y de destino do texto renderizado.
- `param_6`: descritor do texto.

## Estruturas e offsets

### Objeto `this` (`param_1`)
- `+0x04`: imagem/atlante de glifos de origem (`undefined4`).
- `+0x08`: imagem/buffer temporário do texto renderizado (`undefined4`).
- `+0x10`: formato/pitch/bpp usado nas operações de blit/limpeza (`undefined4`).
- `+0x14`: código do primeiro caractere válido (`int`).
- `+0x18`: limite superior exclusivo dos códigos válidos (`int`).
- `+0x1C`: índice de glifo padrão para caracteres fora da faixa (`uint`).
- `+0x20`: ponteiro para array de dados de glifo, provavelmente UV/offsets (`uint` por glifo).
- `+0x24`: ponteiro para array de larguras/avanços dos glifos (`int` por glifo).

### Descritor de texto `param_6`
- `+0x04`: ponteiro para bytes do texto, ou `0` (inferência).
- `+0x08`: quantidade de caracteres (`uint`).

### Global
- `DAT_100d1424`: byte padrão usado quando o ponteiro de texto é nulo (inferência: espaço ou caractere substituto).

## Passo a passo
1. Calcula a largura necessária do texto com `FUN_1002dc78(param_6)` em `iVar2`.
2. Obtém a capacidade/largura atual com `FUN_10025de7()`.
3. Se a capacidade atual for menor que a largura necessária:
   - libera a imagem temporária em `this+0x08` via `FUN_10026efc`;
   - aloca nova imagem temporária com `FUN_10026dd0(iVar2, this+0x10, 0)`;
   - armazena o resultado em `this+0x08`.
4. Define a cor/estado de desenho com `FUN_10025193(param_3)`.
5. Consulta estado atual com `FUN_10025e7f()`; se for zero, define estado `0x10` via `FUN_10025193(0x10)`.
6. Limpa/prepara retângulo de largura `iVar2` com `FUN_1002565f(0, 0, iVar2, this+0x10, 1)`.
7. Inicializa cursor horizontal `local_c = 0` e índice `param_3 = 0`.
8. Se `text->length != 0`, percorre cada caractere:
   - obtém ponteiro para o byte atual; se `text->data == 0`, usa `DAT_100d1424`;
   - lê o código do caractere;
   - se o código estiver fora de `[this+0x14, this+0x18)`, usa `this+0x1C` como glifo padrão;
   - calcula índice do glifo: `(codigo - this+0x14) * 4`;
   - lê `uVar6 = this->glyphUVs[idx]`;
   - faz blit do glifo da imagem de origem para o buffer temporário:
     - destino X = cursor atual;
     - destino Y = 0;
     - origem = `this+0x04`;
     - origem X = `uVar6 >> 16`;
     - origem Y = `uVar6 & 0xFFFF`;
     - largura = `this->glyphWidths[idx]`;
     - formato = `this+0x10`;
   - avança o cursor por `this->glyphWidths[idx]`;
   - incrementa o índice.
9. Ao final, faz blit do buffer temporário completo para o destino:
   - destino X = `param_4`;
   - destino Y = `param_5`;
   - origem = `this+0x08`;
   - origem X/Y = 0;
   - largura = `iVar2`;
   - formato = `this+0x10`.

## Chamadas importantes
- `FUN_1002dc78(param_6)`: calcula largura total do texto (inferência).
- `FUN_10025de7()`: obtém capacidade/largura atual do buffer (inferência).
- `FUN_10026efc(ptr)`: libera imagem/buffer (inferência).
- `FUN_10026dd0(width, format, 0)`: aloca imagem/buffer (inferência).
- `FUN_10025193(value)`: define cor/estado de desenho (inferência).
- `FUN_10025e7f()`: consulta estado/cor atual (inferência).
- `FUN_1002565f(x, y, width, format, flag)`: limpa/prepara área (inferência).
- `FUN_10025bc6(destX, destY, src, srcX, srcY, width, format, flag)`: blit de imagem (inferência).

## Pseudocódigo limpo
```c
void Font_DrawText(void* self, unused, uint color, int destX, int destY, TextDesc* text)
{
    int textWidth = CalcTextWidth(text);

    if (GetCurrentBufferWidth() < textWidth) {
        FreeImage(self->renderedImage);          // self+0x08
        self->renderedImage = AllocImage(textWidth, self->format, 0); // self+0x10
    }

    SetDrawColor(color);
    if (GetCurrentDrawColor() == 0) {
        SetDrawColor(0x10);
    }

    ClearRect(0, 0, textWidth, self->format, 1);

    int cursor = 0;
    uint i = 0;

    if (text->length != 0) {
        do {
            byte* p = (text->data != 0) ? (text->data + i) : &DAT_100d1424;
            uint code = *p;

            if (code < self->firstChar || code >= self->lastChar) {
                code = self->defaultGlyph;
            }

            int idx = (code - self->firstChar) * 4;
            uint uv = self->glyphUVs[idx];

            Blit(
                cursor, 0,
                self->glyphAtlas,            // self+0x04
                (int)(uv >> 16) & 0xFFFF,
                uv & 0xFFFF,
                self->glyphWidths[idx],      // self+0x24
                self->format,                // self+0x10
                0
            );

            cursor += self->glyphWidths[idx];
            i++;
        } while (i < text->length);
    }

    Blit(
        destX, destY,
        self->renderedImage,             // self+0x08
        0, 0,
        textWidth,
        self->format,                    // self+0x10
        0
    );
}
```