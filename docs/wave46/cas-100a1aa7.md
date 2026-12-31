# Relatório de tradução — `__trandisp2`

## Nome provável
`__trandisp2` — helper da CRT/MSVC para **dispatch de função transcendental de dois argumentos** (inferência), usado em operações com `ST0` e `ST1`.

## Assinatura observada
```c
void __fastcall __trandisp2(undefined4 param_1, int param_2)
```

- `param_1`: `undefined4`, recebido em `ECX`; **não aparece usado** no corpo visível (inferência: contexto/resultado/argumento auxiliar não referenciado no trecho).
- `param_2`: `int`, recebido em `EDX`; tratado como ponteiro para estrutura/tabela de dispatch.

## Passo a passo
1. Verifica o byte em `param_2 + 0x0E`.
   - Se for `5`, monta `uVar4` a partir do byte alto da word em `EBP-0xA4`, com máscara `& 0xFE | 2`, formando `...3F`.
   - Caso contrário, usa `0x133F`.
2. Grava esse valor em `EBP-0xA2`.
3. Grava `param_2` em `EBP-0x94`.
4. Classifica `ST0` contra zero, gravando bits de condição em `EBP-0xA0`:
   - bit 8: `NAN(ST0)`
   - bit 9: `ST0 < 0`
   - bit 10: `ST0 != 0`
   - bit 14: `ST0 == 0`
5. Zera o byte em `EBP-0x90`.
6. Sobrescreve `EBP-0xA0` com a classificação de `ST1` contra zero, usando os mesmos bits.
7. Extrai o byte alto de `EBP-0xA0` (`EBP-0x9F`) e deriva índices para a tabela global `DAT_101169AC`.
8. Calcula um deslocamento assinado a partir da tabela.
9. Chama indiretamente a função apontada por `param_2 + deslocamento + 0x10`.

## Globais / estruturas / offsets
- `param_2 + 0x0E`: byte de tipo/controle da estrutura de dispatch.
- `EBP-0xA4`: word usada para derivar parte do valor de controle quando `param_2+0x0E == 5`.
- `EBP-0xA2`: word de controle/status gravada.
- `EBP-0xA0`: word de bits de condição (classificação de `ST0`, depois sobrescrita por `ST1`).
- `EBP-0x9F`: byte alto de `EBP-0xA0`.
- `EBP-0x94`: cópia de `param_2`.
- `EBP-0x90`: byte zerado.
- `DAT_101169AC`: tabela global usada para mapear condição em deslocamento.

## Chamadas importantes
- Nenhuma chamada nomeada direta no trecho.
- Uma **chamada indireta**:
  ```c
  (*(void (**)())(param_2 + deslocamento + 0x10))();
  ```

## Pseudocódigo limpo
```c
void __fastcall __trandisp2(undefined4 param_1, int param_2)
{
    unsigned short uVar4;

    /* param_1 não é usado no trecho visível */
    if (*(char *)(param_2 + 0x0E) == 5) {
        unsigned char hi = (unsigned char)((*(unsigned short *)(ebp - 0xA4)) >> 8);
        uVar4 = (unsigned short)(((hi & 0xFE) | 2) << 8) | 0x3F;
    } else {
        uVar4 = 0x133F;
    }

    *(unsigned short *)(ebp - 0xA2) = uVar4;
    *(int *)(ebp - 0x94) = param_2;

    /* classificação inicial de ST0; será sobrescrita */
    *(unsigned short *)(ebp - 0xA0) =
        (unsigned short)(isnan(ST0) << 8) |
        (unsigned short)((ST0 < 0.0) << 9) |
        (unsigned short)((ST0 != 0.0) << 10) |
        (unsigned short)((ST0 == 0.0) << 14);

    *(unsigned char *)(ebp - 0x90) = 0;

    /* classificação final, baseada em ST1 */
    *(unsigned short *)(ebp - 0xA0) =
        (unsigned short)(isnan(ST1) << 8) |
        (unsigned short)((ST1 < 0.0) << 9) |
        (unsigned short)((ST1 != 0.0) << 10) |
        (unsigned short)((ST1 == 0.0) << 14);

    unsigned char hi = *(unsigned char *)(ebp - 0x9F);
    signed char a = (signed char)((hi << 1) >> 1); /* inferência: hi & 0x7F */

    unsigned char idx1 = (unsigned char)((a << 1) | (a < 0)) & 0x0F;
    unsigned char idx2 = (unsigned char)(((a & 7) << 1) | (a < 0));

    unsigned char t = DAT_101169AC[idx1];
    signed char deslocamento = (signed char)(t | (DAT_101169AC[idx2] << 2));

    void (*fn)() = *(void (**)())(param_2 + deslocamento + 0x10);
    fn();
}
```