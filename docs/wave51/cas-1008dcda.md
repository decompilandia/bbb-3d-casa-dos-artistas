# Relatório de `FUN_1008dcda`

## Nome provável
`ParseShortToken` / conversão de token textual para inteiro de 16 bits (inferência). Provável helper de parser do runtime Blitz3D.

## Assinatura inferida
A função usa `unaff_EBP`, operando no frame do chamador. Parâmetros/variáveis inferidos:

- `EBP+0x08`: ponteiro para contexto/estrutura de saída com dois campos ponteiro.
- `EBP+0x0c`: variável do chamador usada como entrada/saída por `FUN_1008e798`.
- `EBP+0x10`: variável do chamador copiada para o contexto de saída.
- `EBP+0x14`: valor/flag passado a `FUN_1008e798` e `FUN_1008fb2e`.
- `EBP+0x1c`: ponteiro para objeto fonte; campo `+0x0c` usado como tamanho/comprimento.
- `EBP+0x20`: ponteiro para `uint` de flags de status.
- `EBP+0x24`: ponteiro para ponteiro para `short` de saída.
- Locais: `EBP-0x30` buffer de token, `EBP-0x2f` posição após sinal `-`, `EBP-0x10` ponteiro de fim da conversão, `EBP-0x04` estado SEH, `EBP-0x0c` `ExceptionList` salvo.

## Passo a passo
1. `FUN_10099a6c()` é chamada (inferência: setup/auxiliar).
2. Obtém ponteiro via `FUN_1009dd1d()` e zera `*ptr = 0`, limpando erro global/thread-local.
3. Lê objeto fonte em `EBP+0x1c`; obtém `uVar4 = FUN_1008dcbd(EBP+0x1c)` e `uVar5 = fonte->+0x0c`.
4. Chama `FUN_1008e798(EBP-0x30, EBP+0x0c, EBP+0x14, uVar5, uVar4)` para extrair token para o buffer; retorna base/radix/comprimento em `uVar5`.
5. Define `EBP-0x04 = -1` e chama `FUN_10025aa0()` (inferência: cleanup).
6. Se o primeiro caractere do buffer não for `-`, inicia conversão em `EBP-0x30`; caso contrário, em `EBP-0x2f`.
7. `uVar6 = FUN_1009dc93(inicio, EBP-0x10, uVar5)` converte o token para inteiro sem sinal.
8. `cVar2 = FUN_1008fb2e(EBP+0x14)`; se verdadeiro, seta bit 0 em `*flags`.
9. Se a conversão consumiu caracteres (`endptr != inicio`), erro global é 0 e valor `< 0x10000`:
   - se o buffer começava com `-`, nega `uVar6`;
   - escreve `(short)uVar6` em `**(EBP+0x24)`;
   - não seta flag de erro.
10. Caso contrário, seta bit 1 (valor 2) em `*flags`.
11. Copia `EBP+0x0c` e `EBP+0x10` para `*(EBP+0x08)` e `*(EBP+0x08)+1`.
12. Restaura `ExceptionList` e retorna.

## Globais/estruturas/offsets
- `ExceptionList`: global SEH restaurada de `EBP-0x0c`.
- Objeto fonte: campo `+0x0c` (inferência: tamanho/comprimento).
- Buffer local: `EBP-0x30` (token), `EBP-0x2f` (após sinal).
- `EBP-0x10`: ponteiro de fim da conversão.
- `EBP-0x04`: estado de exceção.
- Flags: bit 0 = resultado de `FUN_1008fb2e`; bit 1 (valor 2) = falha de parse/faixa.
- Saída short: `**(EBP+0x24)`.
- Contexto de saída: `*(EBP+0x08)` com campos `[0]` e `[1]`.

## Chamadas importantes
- `FUN_10099a6c` (setup/auxiliar, inferência)
- `FUN_1009dd1d` (obtém ponteiro de erro global/thread-local)
- `FUN_1008dcbd` (obtém dados/posição da fonte, inferência)
- `FUN_1008e798` (extrai token para buffer, inferência)
- `FUN_10025aa0` (cleanup, inferência)
- `FUN_1009dc93` (conversão string→inteiro, provável estilo `strtoul`)
- `FUN_1008fb2e` (teste de propriedade do token/flag, inferência)

## Pseudocódigo limpo
```c
void FUN_1008dcda(void) // opera no frame do chamador (unaff_EBP)
{
    int *err = FUN_1009dd1d();
    *err = 0;

    src = *(void **)(EBP + 0x1c);
    uVar4 = FUN_1008dcbd(EBP + 0x1c);
    len = src->field_0c; // +0x0c

    EBP[-4] = 0;
    base = FUN_1008e798(EBP - 0x30, EBP + 0x0c, EBP + 0x14, len, uVar4);
    EBP[-4] = -1;
    FUN_10025aa0();

    char *start = (EBP[-0x30] != '-') ? (EBP - 0x30) : (EBP - 0x2f);
    char *endptr;
    unsigned int value = FUN_1009dc93(start, &endptr, base);

    char flagChar = FUN_1008fb2e(EBP + 0x14);
    uint *flags = *(uint **)(EBP + 0x20);
    if (flagChar) *flags |= 1;

    if (endptr != start && *err == 0 && value < 0x10000) {
        if (EBP[-0x30] == '-') value = -value;
        **(short **)(EBP + 0x24) = (short)value;
    } else {
        *flags |= 2;
    }

    outCtx = *(void **)(EBP + 0x08);
    outCtx[0] = EBP + 0x0c;
    outCtx[1] = EBP + 0x10;

    ExceptionList = *(void **)(EBP - 0x0c);
}
```