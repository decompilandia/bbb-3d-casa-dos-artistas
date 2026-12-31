# Relatório de tradução — `FUN_1008dda6`

## Nome provável (inferência)

`ParseIntFromString` / equivalente a conversão de string para inteiro com sinal, extração de token e sinalização de erro.  
A função parece extrair um trecho numérico de uma fonte, convertê-lo com `strtol`-like, aplicar sinal negativo e devolver estado/erro em flags.

## Parâmetros inferidos (slots de pilha via `EBP`)

| Slot | Tipo inferido | Uso |
|---|---|---|
| `EBP+0x08` | `undefined4 **` | Saída: ponteiro para descritor/estrutura de 2 campos (`ptr`, `len`) |
| `EBP+0x0C` | `undefined4 *` | Entrada/saída: ponteiro para string/dados |
| `EBP+0x10` | `undefined4 *` | Entrada/saída: tamanho/comprimento associado |
| `EBP+0x14` | `undefined4 *` | Base/condição usada na extração e no teste de prefixo |
| `EBP+0x18` | — | Não usado diretamente no trecho (inferência: slot reservado/omitido) |
| `EBP+0x1C` | `int *` / objeto-fonte | Fonte cujo campo `+0x0C` é usado; passada para extração de caractere |
| `EBP+0x20` | `uint *` | Saída de flags de estado/erro |
| `EBP+0x24` | `int **` | Saída do valor inteiro convertido |

## Passo a passo

1. Chama `FUN_10099a6c()` — provável inicialização de frame/tratamento de exceção (inferência).
2. Obtém ponteiro global/local de erro via `FUN_1009dd1d()` e zera `*erro = 0`.
3. Lê a fonte em `EBP+0x1C`:
   - `iVar8 = *(int *)(EBP+0x1C)`
   - `uVar4 = FUN_1008dcbd(EBP+0x1C)` — provável extração de ponteiro de caracteres da fonte (inferência)
   - `uVar5 = *(undefined4 *)(iVar8 + 0x0C)` — campo de tamanho/comprimento da fonte
4. Marca estado SEH `EBP-4 = 0`.
5. Chama `FUN_1008e798(EBP-0x30, EBP+0x0C, EBP+0x14, uVar5, uVar4)`:
   - escreve um buffer temporário em `EBP-0x30`
   - retorna valor usado depois como base/limite (`uVar5`)
6. Restaura estado SEH `EBP-4 = -1`.
7. Chama `FUN_10025aa0()` — provável limpeza/finalização de bloco protegido (inferência).
8. Define ponteiro de início da conversão:
   - se `*(char *)(EBP-0x30) != '-'`, usa `EBP-0x30`
   - senão usa `EBP-0x2F`, pulando o sinal negativo
9. Chama `FUN_1009dc93(iVar8, EBP-0x10, uVar5)`:
   - provável conversão `strtol`-like
   - `iVar8` = início da string numérica
   - `EBP-0x10` = saída de ponteiro final (`endptr`)
   - `uVar5` = base
   - retorna `iVar6`
10. Chama `FUN_1008fb2e(EBP+0x14)`:
    - se resultado não zero, seta bit 0 em `*flags` (`*flags |= 1`)
11. Obtém `flags = *(uint **)(EBP+0x20)`.
12. Se não houve conversão (`endptr == início`) ou erro global `*erro != 0`:
    - seta bit 1 em `*flags` (`*flags |= 2`)
13. Caso contrário:
    - se o buffer original começava com `'-'`, nega `iVar6`
    - escreve `iVar6` em `**(int **)(EBP+0x24)`
14. Copia para o descritor de saída em `EBP+0x08`:
    - `desc[0] = *(EBP+0x0C)`
    - `desc[1] = *(EBP+0x10)`
15. Restaura `ExceptionList` de `EBP-0x0C` e retorna.

## Globais / estruturas / offsets observados

- `ExceptionList`: restaurada de `EBP-0x0C`.
- Estado SEH/local: `EBP-0x04`.
- Buffer temporário: `EBP-0x30` (tamanho não determinado pelo trecho; inferência: ao menos espaço para token + sinal).
- Ponteiro final de conversão: `EBP-0x10`.
- Erro global acessado indiretamente por `FUN_1009dd1d()` (ponteiro para `int`).
- Fonte: estrutura com campo `+0x0C` (inferência: comprimento/tamanho).
- Descritor de saída: estrutura de 2 campos (`+0x00`, `+0x04`), provavelmente ponteiro e comprimento.

## Chamadas importantes

- `FUN_10099a6c()` — setup de exceção/frame (inferência).
- `FUN_1009dd1d()` — obtém ponteiro para estado/erro global.
- `FUN_1008dcbd(EBP+0x1C)` — extrai ponteiro de caracteres da fonte (inferência).
- `FUN_1008e798(buf, EBP+0x0C, EBP+0x14, len, srcPtr)` — extrai/normaliza token numérico para buffer (inferência).
- `FUN_10025aa0()` — cleanup de bloco protegido (inferência).
- `FUN_1009dc93(str, &endptr, base)` — conversão string→inteiro (inferência: `strtol`).
- `FUN_1008fb2e(EBP+0x14)` — teste de prefixo/condição (inferência).

## Pseudocódigo limpo

```c
void FUN_1008dda6(void)
{
    int *pErr;
    char *srcPtr;
    int srcLen;
    char buf[?];
    char *start;
    char *endptr;
    int value;
    uint *flags;
    int **valueOut;
    SomeDesc **descOut;

    FUN_10099a6c();                 // setup (inferência)

    pErr = FUN_1009dd1d();
    *pErr = 0;

    srcLen = *(int *)(*(int *)(EBP + 0x1C) + 0x0C); // inferência
    srcPtr = FUN_1008dcbd(EBP + 0x1C);             // inferência

    EBP[-4] = 0; // estado SEH (inferência)

    /* extrai/normaliza token numérico para buf; retorna base/limite */
    int baseOrLimit = FUN_1008e798(buf, EBP + 0x0C, EBP + 0x14, srcLen, srcPtr);

    EBP[-4] = -1;
    FUN_10025aa0(); // cleanup (inferência)

    start = (buf[0] != '-') ? buf : buf + 1;

    value = FUN_1009dc93(start, &endptr, baseOrLimit); // inferência: strtol

    if (FUN_1008fb2e(EBP + 0x14) != 0) {
        flags = *(uint **)(EBP + 0x20);
        *flags |= 1;
    }

    flags = *(uint **)(EBP + 0x20);

    if (endptr == start || *pErr != 0) {
        *flags |= 2; // falha/sem dígitos convertidos
    } else {
        if (buf[0] == '-') {
            value = -value;
        }
        valueOut = *(int **)(EBP + 0x24);
        *valueOut = value;
    }

    descOut = *(SomeDesc **)(EBP + 0x08);
    descOut->ptr = *(undefined4 *)(EBP + 0x0C);
    descOut->len = *(undefined4 *)(EBP + 0x10);

    ExceptionList = *(void **)(EBP - 0x0C);
}
```