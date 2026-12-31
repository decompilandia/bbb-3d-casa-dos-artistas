# Relatório de tradução — `FUN_1006aaa1`

## Nome provável (inferência)
`ParseTwoItemsOrTypeDecl` / rotina de parsing com até dois resultados e flags de estado. O nome exato não pode ser determinado apenas pelo decompilado; a função parece pertencer ao parser/compilador do Blitz3D e processa uma construção com possivelmente dois itens, usando `:` como separador em um ramo aparentemente presente no código.

## Assinatura inferida
A função não recebe parâmetros formais visíveis no decompilado, mas opera sobre a frame do chamador via `EBP`. Equivalente aproximado:

```c
void FUN_1006aaa1(
    void **out,          // EBP+0x08
    int valueA,          // EBP+0x0C
    int valueB,          // EBP+0x10
    void *context,       // EBP+0x14
    /* EBP+0x18 não usado visivelmente */
    uint **flagsPtr,     // EBP+0x20
    void ***resultPtr    // EBP+0x24
);
```

## Parâmetros e slots da frame

| Offset | Papel inferido |
|---|---|
| `EBP+0x08` | Ponteiro para estrutura de saída de 2 campos (`out`) |
| `EBP+0x0C` | Valor/campo A, também usado como argumento de parsing |
| `EBP+0x10` | Valor/campo B; verificado como caractere e usado em comparação com `':'` |
| `EBP+0x14` | Contexto/token usado por `FUN_1006b001` e `FUN_1006c2e3` |
| `EBP+0x20` | Ponteiro para ponteiro de flags (`uint *flags`) |
| `EBP+0x24` | Ponteiro para ponteiro de resultado (`void **result`) |
| `EBP-0x38` | Buffer/estrutura temporária de parsing |
| `EBP-0x18` | Primeiro slot de resultado parseado |
| `EBP-0x14` | Segundo slot/indicador de fim de parsing |
| `EBP-0x10` | Contador de itens adicionais |
| `EBP-0x0C` | `ExceptionList` (SEH) |
| `EBP-0x04` | Estado de exceção |

## Passo a passo

1. Chama `FUN_1007622c()`, provavelmente inicialização/configuração de frame de exceção (inferência).
2. Obtém `flags = *(EBP+0x20)`.
3. Zera o contador `EBP-0x10`.
4. Faz `puVar6` apontar para `EBP-0x18`, primeiro slot de saída.
5. Entra em loop infinito:
   1. Aloca/obtém um nó com `FUN_1007ab41()` e zera seu primeiro campo.
   2. Chama `FUN_1006a596(EBP+0x20)`.
   3. Define `EBP-0x04 = 0`.
   4. Chama `FUN_1006b001(EBP-0x38, EBP+0x0C, EBP+0x14, 0x800, uVar4)`.
   5. Chama `FUN_1007aab7(EBP-0x38, EBP-0x14, uVar4)`.
   6. Define `EBP-0x04 = -1`.
   7. Armazena o resultado em `*puVar6`.
   8. Chama `FUN_10015fce()`, provável limpeza (inferência).
   9. Se `FUN_1006c2e3(EBP+0x14)` for verdadeiro, ativa bit 0 em `*flags`.
   10. Se `EBP-0x14 == EBP-0x38`, encerra o loop.
   11. Obtém outro ponteiro via `FUN_1007ab41()`; se `*piVar5 != 0`, encerra o loop.
   12. Incrementa o contador.
   13. Avança `puVar6` para o próximo slot.
   14. Se o contador for maior que 0, salta para o final (`LAB_1006ab6b`).
   15. Se `FUN_1006c2e3(EBP+0x14)` for verdadeiro, encerra o loop.
   16. Se `*(char *)(EBP+0x10) == '\0'`, chama `Peek()`.
   17. Se `*(char *)(EBP+0x11) != ':'`, encerra o loop.
   18. Chama `FUN_1006bc41()`, provável consumo de `:` (inferência).
6. Ao sair normalmente do loop, ativa bit 1 em `*flags`: `*flags |= 2`.
7. Em `LAB_1006ab6b`:
   - Se bit 1 não estiver ativo, armazena o primeiro resultado parseado em `**(EBP+0x24)`.
   - Obtém `out = *(EBP+0x08)`.
   - Define `out[0] = *(EBP+0x0C)`.
   - Define `out[1] = *(EBP+0x10)`.
8. Restaura `ExceptionList = *(EBP-0x0C)`.
9. Retorna.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_1007622c()` | Configuração inicial/frame de exceção (inferência) |
| `FUN_1007ab41()` | Alocação/obtenção de nó/estrutura |
| `FUN_1006a596(EBP+0x20)` | Parsing/obtenção de valor auxiliar |
| `FUN_1006b001(..., 0x800, ...)` | Parsing principal com flags `0x800` |
| `FUN_1007aab7(...)` | Finalização/combinação do resultado |
| `FUN_10015fce()` | Limpeza (inferência) |
| `FUN_1006c2e3(EBP+0x14)` | Teste de condição sobre contexto/token |
| `Peek()` | Leitura/avanço do lexer (inferência) |
| `FUN_1006bc41()` | Consumo de separador `:` (inferência) |

## Observações sobre controle de fluxo

- O decompilado contém um ramo após `count++` que salta para o final quando `count > 0`. Isso torna o bloco posterior com `Peek()` e verificação de `':'` aparentemente inalcançável no fluxo mostrado (inferência: pode ser artefato de decompilação ou condição original diferente).
- A função parece limitar o processamento a no máximo dois resultados: `EBP-0x18` e `EBP-0x14`.
- Bit 0 de `*flags` indica condição verdadeira de `FUN_1006c2e3(EBP+0x14)`.
- Bit 1 de `*flags` indica saída por `break` do loop.

## Pseudocódigo limpo

```c
void FUN_1006aaa1(void)
{
    FUN_1007622c(); // setup (inferência)

    uint *flags = *(uint **)(EBP + 0x20);
    int count = 0;
    void **outSlot = (void **)(EBP - 0x18);

    while (1) {
        void *node = FUN_1007ab41();
        *node = 0;

        undefined4 u = FUN_1006a596(EBP + 0x20);

        *(int *)(EBP - 0x04) = 0;
        u = FUN_1006b001(EBP - 0x38, EBP + 0x0C, EBP + 0x14, 0x800, u);
        u = FUN_1007aab7(EBP - 0x38, EBP - 0x14, u);
        *(int *)(EBP - 0x04) = -1;

        *outSlot = u;

        FUN_10015fce();

        if (FUN_1006c2e3(EBP + 0x14)) {
            *flags |= 1;
        }

        if (*(int *)(EBP - 0x14) == (EBP - 0x38)) {
            break;
        }

        int *p = FUN_1007ab41();
        if (*p != 0) {
            break;
        }

        count++;
        outSlot++;

        if (count > 0) {
            goto end;
        }

        if (FUN_1006c2e3(EBP + 0x14)) {
            break;
        }

        if (*(char *)(EBP + 0x10) == '\0') {
            Peek();
        }

        if (*(char *)(EBP + 0x11) != ':') {
            break;
        }

        FUN_1006bc41();
    }

    *flags |= 2;

end:
    if ((*flags & 2) == 0) {
        **(void ***)(EBP + 0x24) = *(void **)(EBP - 0x18);
    }

    void **out = *(void ***)(EBP + 0x08);
    out[0] = *(void **)(EBP + 0x0C);
    out[1] = *(void **)(EBP + 0x10);

    ExceptionList = *(void **)(EBP - 0x0C);
    return;
}
```