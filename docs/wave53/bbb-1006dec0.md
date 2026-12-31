# Relatório de decompilação — `FUN_1006dec0`

## Nome provável (inferência)
Rotina de desenho de texto formatado com preenchimento/alinhamento, retornando a posição final em `param_1`.

## Parâmetros
1. `param_1: undefined4*` — ponteiro de saída para duas coordenadas/valores (`x`, `y`) finais (inferência).
2. `param_2: undefined4` — posição inicial X (inferência).
3. `param_3: undefined4` — posição inicial Y (inferência).
4. `param_4: int* / struct*` — estado/estrutura associada ao texto/fonte.
5. `param_5: undefined4` — glifo/código usado no preenchimento (inferência).
6. `param_6: undefined4` — argumento formatado pela string `DAT_100d1f48` (inferência).

## Passo a passo
1. Formata `param_6` em `local_50[68]` usando `FUN_1007ab53`; `iVar2` recebe o comprimento resultante (inferência: `sprintf` + retorno de tamanho).
2. Lê `iVar3 = *(int*)(param_4 + 0x14)`.
3. Se `iVar3 < 1` ou `iVar3 <= iVar2`, zera `iVar3`; caso contrário, `iVar3 -= iVar2`. Assim, `iVar3` vira a quantidade de preenchimento restante após o texto formatado.
4. Se `(flags & 0x1c0) != 0x40`:
   - desenha `param_5` `iVar3` vezes antes do texto, atualizando a posição atual;
   - zera `iVar3`.
5. Percorre cada caractere de `local_50`:
   - converte o caractere com `FUN_1006c9bd`;
   - desenha o glifo resultante com `FUN_1006eb2c`;
   - captura a posição atualizada em `local_c`/`local_8`.
6. Define `*(param_4 + 0x14) = 0`.
7. Se ainda houver `iVar3` restante (caso do modo `0x40`), desenha `param_5` mais `iVar3` vezes.
8. Escreve a posição final em `*param_1` e `param_1[1]`.

## Globais / estruturas (offsets)
- `DAT_100d1f48`: string de formato usada por `FUN_1007ab53` (conteúdo não fornecido; inferência).
- `param_4 + 0x0c`: `uint` de flags; máscara usada `0x1c0`; valor especial `0x40` (inferência de modo de alinhamento/padding).
- `param_4 + 0x14`: `int` contador/comprimento restante associado ao estado (inferência).

## Chamadas importantes
- `FUN_1007ab53(local_50, &DAT_100d1f48, param_6)` — provável formatação de string e retorno do comprimento (inferência).
- `FUN_1006c9bd((int)*pcVar5)` — provável mapeamento de caractere para glifo/código (inferência).
- `FUN_1006eb2c(...)` — provável desenho de um glifo e avanço/atualização da posição atual (inferência; chamada com um argumento).

## Pseudocódigo limpo
```c
void DrawFormattedText(int *outPos, int x, int y, State *st, int padGlyph, int arg)
{
    char buf[68];
    int len = format_string(buf, FMT, arg);          // FUN_1007ab53 (inferência)
    int remain = st->field_14;                      // offset +0x14

    if (remain < 1 || remain <= len)
        remain = 0;
    else
        remain -= len;

    int curX = x;
    int curY = y;

    // Modo diferente de 0x40: preenchimento antes do texto
    if ((st->flags & 0x1c0) != 0x40) {             // offset +0x0c
        for (; remain != 0; --remain) {
            curX = x;
            curY = y;
            draw_glyph(padGlyph);                   // FUN_1006eb2c (inferência)
            x = curX;
            y = curY;
        }
        remain = 0;
    }

    // Desenha o texto formatado
    char *p = buf;
    for (; len != 0; --len) {
        x = curX;
        y = curY;
        int glyph = char_to_glyph(*p++);            // FUN_1006c9bd (inferência)
        draw_glyph(glyph);                          // FUN_1006eb2c (inferência)
        curX = x;
        curY = y;
    }

    st->field_14 = 0;

    // Modo 0x40: preenchimento após o texto
    for (; remain != 0; --remain) {
        draw_glyph(padGlyph);                       // FUN_1006eb2c (inferência)
    }

    outPos[0] = curX;
    outPos[1] = curY;
}
```