# Relatório de decompilação — `FUN_1008df1c`

## Nome provável
Rotina de **picking/colisão** (wrapper de resultado), provavelmente associada a `LinePick`/`EntityPick`/`CameraPick` do Blitz3D.  
**Inferência:** o fluxo resolve um objeto, executa uma rotina central de pick, pós-processa o resultado e publica flags/valores de saída.

## Parâmetros / variáveis acessadas via `EBP`
A função usa `unaff_EBP`, portanto os offsets abaixo são relativos ao frame recuperado (inferência de convenção MSVC/SEH).

| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `EBP+0x08` | `*(undefined4 **)(EBP+8)`; recebe `*(EBP+0x0c)` e `*(EBP+0x10)` | Ponteiro de saída para par de valores (`outPair[0]`, `outPair[1]`) |
| `EBP+0x0c` | Passado por endereço para `FUN_1008e798`; lido no final | Variável local/parâmetro de saída #1 |
| `EBP+0x10` | Passado por endereço para `FUN_1008e798`; lido no final | Variável local/parâmetro de saída #2 |
| `EBP+0x14` | Passado por endereço para `FUN_1008e798` e `FUN_1008fb2e` | Estrutura/estado de pick testado por `FUN_1008fb2e` |
| `EBP+0x18` | Não referenciado | Reservado/não usado (inferência) |
| `EBP+0x1c` | `iVar1 = *(EBP+0x1c)`; endereço passado para `FUN_1008dcbd` | Handle/objeto de entrada resolvido pela rotina |
| `EBP+0x20` | `puVar2 = *(uint **)(EBP+0x20)` | Ponteiro de saída para flags `uint` |
| `EBP+0x24` | `**(undefined4 **)(EBP+0x24) = uVar6` em caso de sucesso | Ponteiro de saída para resultado (`undefined4 **`) |
| `EBP-0x30` | Buffer/estrutura local passada para `FUN_1008e798` e `FUN_1009dc93` | Estrutura local de pick, tamanho mínimo de `0x20` bytes (inferência) |
| `EBP-0x10` | Comparado com `EBP-0x30`; passado para `FUN_1009dc93` | Ponteiro/índice local de resultado |
| `EBP-0x04` | Recebe `0`, depois `-1` | Estado de tratamento de exceção/SEH (inferência) |
| `EBP-0x0c` | Restaurado em `ExceptionList` | Cabeçalho SEH salvo |

## Passo a passo
1. Chama `FUN_10099a6c()` — provável prólogo/SEH/stack check (inferência).
2. Obtém ponteiro via `FUN_1009dd1d()` e zera `*ptr = 0` — provável limpeza de estado de erro/status (inferência).
3. Lê `iVar1 = *(EBP+0x1c)`.
4. Chama `uVar5 = FUN_1008dcbd(EBP+0x1c)` — provável resolução/validação do objeto/handle de entrada (inferência).
5. Lê `uVar6 = *(iVar1 + 0x0c)` — campo no offset `+0x0c` do objeto original (inferência).
6. Define `*(EBP-0x04) = 0` — início de bloco protegido (inferência).
7. Chama `uVar6 = FUN_1008e798(EBP-0x30, EBP+0x0c, EBP+0x14, uVar6, uVar5)` — rotina central de pick/colisão (inferência).
8. Chama `uVar6 = FUN_1009dc93(EBP-0x30, EBP-0x10, uVar6)` — pós-processamento/conversão do resultado (inferência).
9. Define `*(EBP-0x04) = -1`.
10. Chama `FUN_10025aa0()` — provável destruição/limpeza do objeto local (inferência).
11. Chama `cVar3 = FUN_1008fb2e(EBP+0x14)` — teste de estado/flag da estrutura de pick (inferência).
12. Obtém `puVar2 = *(uint **)(EBP+0x20)`.
13. Se `cVar3 != 0`, executa `*puVar2 |= 1` — seta bit 0 nas flags de saída.
14. Se `*(EBP-0x10) != EBP-0x30`:
    - obtém ponteiro de status via `FUN_1009dd1d()`;
    - se `*status == 0`:
      - escreve `**(EBP+0x24) = uVar6` — publica resultado de sucesso;
      - segue para final.
15. Caso contrário, executa `*puVar2 |= 2` — seta bit 1, provável caminho de falha/sem hit (inferência).
16. No final:
    - `puVar4 = *(undefined4 **)(EBP+8)`;
    - `*puVar4 = *(EBP+0x0c)`;
    - `puVar4[1] = *(EBP+0x10)`;
    - restaura `ExceptionList = *(EBP-0x0c)`;
    - retorna.

## Chamadas importantes
- `FUN_10099a6c()` — provável prólogo SEH/stack (inferência).
- `FUN_1009dd1d()` — provável acesso a estado global/thread-local de erro/status (inferência).
- `FUN_1008dcbd(EBP+0x1c)` — provável resolução/validação do objeto de entrada (inferência).
- `FUN_1008e798(...)` — rotina central de pick/colisão (inferência).
- `FUN_1009dc93(...)` — pós-processamento do resultado de pick (inferência).
- `FUN_10025aa0()` — provável cleanup/destrutor de objeto local (inferência).
- `FUN_1008fb2e(EBP+0x14)` — teste de flag/estado da estrutura de pick (inferência).

## Flags de saída observadas
- Bit `0x1`: setado se `FUN_1008fb2e(EBP+0x14)` retornar não-zero.
- Bit `0x2`: setado no caminho de falha/sem publicação de resultado (inferência).

## Pseudocódigo limpo
```c
void FUN_1008df1c(void)
{
    // provável prólogo SEH/stack
    FUN_10099a6c();

    // limpa estado de erro/status
    {
        undefined4 *statusPtr = FUN_1009dd1d();
        *statusPtr = 0;
    }

    int original = *(int *)(EBP + 0x1c);
    void *resolved = FUN_1008dcbd(EBP + 0x1c);
    undefined4 field_0c = *(undefined4 *)(original + 0x0c);

    *(int *)(EBP - 0x04) = 0;

    undefined4 result = FUN_1008e798(
        EBP - 0x30,
        EBP + 0x0c,
        EBP + 0x14,
        field_0c,
        resolved
    );

    result = FUN_1009dc93(EBP - 0x30, EBP - 0x10, result);

    *(int *)(EBP - 0x04) = -1;
    FUN_10025aa0();

    char hasFlag = FUN_1008fb2e(EBP + 0x14);
    uint *flagsPtr = *(uint **)(EBP + 0x20);

    if (hasFlag != 0) {
        *flagsPtr |= 1;
    }

    if (*(int *)(EBP - 0x10) != (EBP - 0x30)) {
        int *statusPtr = FUN_1009dd1d();
        if (*statusPtr == 0) {
            **(undefined4 **)(EBP + 0x24) = result;
            goto publish_outputs;
        }
    }

    *flagsPtr |= 2;

publish_outputs:
    undefined4 *outPair = *(undefined4 **)(EBP + 0x08);
    *outPair = *(undefined4 *)(EBP + 0x0c);
    outPair[1] = *(undefined4 *)(EBP + 0x10);

    ExceptionList = *(void **)(EBP - 0x0c);
    return;
}
```