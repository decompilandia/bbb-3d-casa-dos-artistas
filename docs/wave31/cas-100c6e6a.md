# Relatório de decompilação — `FUN_100c6e6a`

## Nome provável
`AtualizarBordasDeTextura` / `PreencherBordaDeTextura` (**inferência**) — rotina auxiliar de manipulação direta de buffer, sem chamadas externas.

## Assinatura
```c
void FUN_100c6e6a(void *param_1); // param_1 = ponteiro para estrutura/objeto de textura ou imagem (inferência)
```

## Campos/estrutura acessados (offsets)
| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `+0x104` | ponteiro base do buffer de pixels/linhas | base dos dados da textura (**inferência**) |
| `+0x10c` | índice/coluna base; usado no cálculo do stride e como posição de borda | largura/coluna de referência (**inferência**) |
| `+0x110` | usado para calcular coluna de origem/borda | coordenada ou início horizontal (**inferência**) |
| `+0x114` | somado a `+0x110` | largura/comprimento para borda direita (**inferência**) |
| `+0x118` | índice de coluna de borda; lido e depois sobrescrito | borda esquerda/direita atual (**inferência**) |
| `+0x120` | contador de linhas quando flag `0x4000000` está ativa | quantidade de linhas/frames (**inferência**) |
| `+0x124` | flags de formato/comportamento | flags da textura (**inferência**) |

### Flags observadas em `+0x124`
- `0x00000001` — ramo de preenchimento com zero em vez de cópia (**inferência**)
- `0x00000004` — altera cálculo da coluna de origem (**inferência**)
- `0x00000008` — habilita cópia de byte em certas condições (**inferência**)
- `0x00000010` — dobra o valor base usado no stride (**inferência**)
- `0x00000040` — dobra o valor base usado no stride e participa das condições (**inferência**)
- `0x04000000` — se ativo, usa `+0x120` como contador; senão usa `1` (**inferência**)
- `0x04000020` — combinação de flag interna com `0x00000020`; usada nas condições de cópia (**inferência**)

## Passo a passo
1. Lê `base = *(param_1 + 0x104)` e `flags = *(param_1 + 0x124)`.
2. Se `base == 0`, retorna.
3. Calcula `stride = *(param_1 + 0x10c)`.
4. Se `flags & 0x40`, dobra `stride`.
5. Se `flags & 0x10`, dobra `stride`.
6. Adiciona `8` ao `stride` (`stride += 8`).
7. Define `count = 1` se `!(flags & 0x04000000)`; senão `count = *(param_1 + 0x120)`.
8. **Primeira passada**, apenas se `*(param_1 + 0x118) >= 0` e `count > 0`:
   - Para cada linha, copia da coluna `*(param_1 + 0x10c)` (com deslocamento `+4`) para a coluna `*(param_1 + 0x118)`.
   - A cópia pode ocorrer em 16 bits, 32 bits e/ou 8 bits, conforme flags.
   - Avança `base` por `stride` a cada linha.
9. Calcula `novaColuna = *(param_1 + 0x110) + *(param_1 + 0x114)`.
10. Armazena `*(param_1 + 0x118) = novaColuna`.
11. **Segunda passada**, se `count > 0`:
    - Para cada linha, copia da coluna `novaColuna` para a coluna `*(param_1 + 0x10c)` (com deslocamento `+4`).
    - Novamente pode copiar 16 bits, 32 bits e/ou 8 bits conforme flags.
12. **Terceira passada**:
    - Se `!(flags & 0x01)`:
      - Define coluna de origem `src = *(param_1 + 0x110)` se `!(flags & 0x04)`;
      - Ou `src = *(param_1 + 0x110) - 1 + *(param_1 + 0x114)` se `flags & 0x04`.
      - Para cada linha, copia da coluna `src` para a coluna `*(param_1 + 0x118)`.
    - Se `flags & 0x01`:
      - Para cada linha, zera a coluna `*(param_1 + 0x10c)` em 16 bits, 32 bits e/ou 8 bits conforme flags.
13. Retorna.

## Chamadas importantes
- Nenhuma chamada de função externa é feita.
- A rotina atua diretamente sobre memória do buffer.

## Pseudocódigo limpo
```c
void FUN_100c6e6a(void *obj)
{
    unsigned char *base = *(unsigned char **)((char *)obj + 0x104);
    uint flags = *(uint *)((char *)obj + 0x124);

    if (base == NULL)
        return;

    int stride = *(int *)((char *)obj + 0x10c);
    int uVar1 = flags & 0x40;
    if (uVar1)
        stride <<= 1;

    int uVar2 = flags & 0x10;
    if (uVar2)
        stride <<= 1;

    stride += 8;

    int count = (flags & 0x04000000) ? *(int *)((char *)obj + 0x120) : 1;

    int oldBorder = *(int *)((char *)obj + 0x118);
    int baseCol = *(int *)((char *)obj + 0x10c);

    // Primeira passada: borda antiga <- coluna base + 4
    if (oldBorder >= 0 && count > 0) {
        unsigned char *row = base;
        for (int i = 0; i < count; i++) {
            if (((uVar2 && (flags & 0x04000020)) || ((flags & 8) && uVar1)))
                *(uint16_t *)(row + oldBorder * 2) = *(uint16_t *)(row + 4 + baseCol * 2);

            if (uVar2 && uVar1)
                *(uint32_t *)(row + oldBorder * 4) = *(uint32_t *)(row + 4 + baseCol * 4);

            if ((flags & 8) && (flags & 0x04000020))
                *(uint8_t *)(oldBorder + row) = *(uint8_t *)(baseCol + 4 + row);

            row += stride;
        }
    }

    // Segunda passada: coluna base + 4 <- nova borda direita
    int newBorder = *(int *)((char *)obj + 0x110) + *(int *)((char *)obj + 0x114);
    *(int *)((char *)obj + 0x118) = newBorder;

    if (count > 0) {
        unsigned char *row = base;
        for (int i = 0; i < count; i++) {
            if (((uVar2 && (flags & 0x04000020)) || ((flags & 8) && uVar1)))
                *(uint16_t *)(row + 4 + baseCol * 2) = *(uint16_t *)(row + newBorder * 2);

            if (uVar2 && uVar1)
                *(uint32_t *)(row + 4 + baseCol * 4) = *(uint32_t *)(row + newBorder * 4);

            if ((flags & 8) && (flags & 0x04000020))
                *(uint8_t *)(baseCol + 4 + row) = *(uint8_t *)(newBorder + row);

            row += stride;
        }
    }

    // Terceira passada: copia para borda ou zera
    if (!(flags & 0x01)) {
        int srcCol = *(int *)((char *)obj + 0x110);
        if (flags & 0x04)
            srcCol = *(int *)((char *)obj + 0x110) - 1 + *(int *)((char *)obj + 0x114);

        if (count > 0) {
            unsigned char *row = base;
            for (int i = 0; i < count; i++) {
                if (((uVar2 && (flags & 0x04000020)) || ((flags & 8) && uVar1)))
                    *(uint16_t *)(row + newBorder * 2) = *(uint16_t *)(row + srcCol * 2);

                if (uVar2 && uVar1)
                    *(uint32_t *)(row + newBorder * 4) = *(uint32_t *)(row + srcCol * 4);

                if ((flags & 8) && (flags & 0x04000020))
                    *(uint8_t *)(newBorder + row) = *(uint8_t *)(srcCol + row);

                row += stride;
            }
        }
    } else {
        if (count > 0) {
            unsigned char *row = base;
            for (int i = 0; i < count; i++) {
                if (((uVar2 && (flags & 0x04000020)) || ((flags & 8) && uVar1)))
                    *(uint16_t *)(row + baseCol * 2) = 0;

                if (uVar2 && uVar1)
                    *(uint32_t *)(row + baseCol * 4) = 0;

                if ((flags & 8) && (flags & 0x04000020))
                    *(uint8_t *)(baseCol + row) = 0;

                row += stride;
            }
        }
    }
}
```