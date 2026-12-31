# Relatório de tradução — `FUN_1008e2be`

## Nome provável (inferência)
`std::num_put<...>::do_put` para valor `bool`, ou rotina equivalente de formatação/escrita de booleano em stream buffer.

## Assinatura provável (inferência)
```c
ostreambuf_iterator<char,char_traits<char>> *
do_put_bool(
    ostreambuf_iterator<char,char_traits<char>> * __result, // EBP+0x08 (retorno oculto)
    ostreambuf_iterator<char,char_traits<char>>   out,      // EBP+0x0C / EBP+0x10
    ios_base_like *                               ios,     // EBP+0x14
    char                                          fill,     // EBP+0x18
    bool                                          value     // EBP+0x1C
);
```

## Passo a passo
1. Obtém o ponteiro de estado/formatação em `iVar6 = *(EBP+0x14)`.
2. Chama auxiliares de preparação (`FUN_1008dcbd`, `FUN_1008f7a3`, `FUN_10025aa0`) e inicializa controle de exceção/estado.
3. Copia o byte de `EBP+0x1F` para o local `EBP-0x2C` (papel exato não confirmado).
4. Testa a flag de boolalpha no byte `iVar6+0x0D`, bit `0x40`:
   - Se **não** for boolalpha: formata o valor como `'0'` ou `'1'`.
   - Se for boolalpha: formata como string `"false"` ou `"true"` (via `FUN_10094720` / `FUN_100930bf`).
5. Define `EBP-0x24` como quantidade de caracteres do valor formatado e `EBP-0x28` como ponteiro para esse valor (inferência).
6. Calcula o padding a partir da largura em `iVar6+0x14`:
   - se largura <= tamanho do valor: sem padding;
   - caso contrário: `padding = largura - tamanho_do_valor`.
7. Se o ajuste **não** for à esquerda (`(flags & 0x1C0) != 0x40`), escreve primeiro os caracteres de enchimento (`fill`) e zera o padding restante.
8. Escreve o valor formatado caractere por caractere no iterator de saída.
9. Se o ajuste for à esquerda, escreve o padding restante após o valor.
10. Zera a largura em `iVar6+0x14`.
11. Copia o iterator final para o ponteiro de retorno oculto e retorna esse ponteiro.

## Globais / estruturas (offsets)
- `iVar6` aponta para estrutura de estado/formatação:
  - `+0x0C`: flags (`uint`), incluindo adjustfield (`0x1C0`) e boolalpha no byte alto.
  - `+0x0D`: byte de flags; bit `0x40` indica boolalpha (inferência).
  - `+0x14`: largura (`uint`).
- Iterator de saída representado por dois campos de 32 bits:
  - `EBP+0x0C`, `EBP+0x10`.
- Locais inferidos:
  - `EBP-0x24`: tamanho do valor formatado.
  - `EBP-0x28`: ponteiro para o valor formatado.
  - `EBP-0x2C`: cópia de `EBP+0x1F`, papel não confirmado.
- Globais:
  - `DAT_10100440`: provável locale/numpunct ou parâmetro global auxiliar (inferência).
  - `DAT_10100444`: provável buffer/string padrão (inferência).

## Chamadas importantes
- `FUN_10099a6c`: setup/proteção de frame (inferência).
- `FUN_1008dcbd`: preparação/obtenção de largura