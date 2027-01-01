# Relatório de tradução — `FUN_1008da9e`

## Nome provável
**Rotina de limpeza/unwind de exceção (SEH) gerada pelo compilador** (inferência).  
Não parece ser uma função de gameplay diretamente; usa `EBP` do chamador, manipula estado de exceção e restaura `ExceptionList`.

## Parâmetros
- **Sem parâmetros formais** na assinatura.
- Opera implicitamente sobre o frame do chamador via `unaff_EBP`.
- Usa `ECX` retornado/alterado por `FUN_10099a6c` (inferência).

## Passo a passo
1. Chama `FUN_10099a6c()`.
2. Armazena o valor de `ECX` em `[EBP-0x10]`.
3. Lê `iVar1 = [ECX + 0x28]`.
4. Define o estado de exceção `[EBP-4] = 2`.
5. Se `iVar1 != 0`:
   - Lê `puVar2 = [ECX + 0x24]`.
   - Se `puVar2 == NULL`, usa `&DAT_10100444`.
   - Chama `FUN_1009d0d2(0, puVar2)`.
6. Chama `FUN_10001fd0(1)`.
7. Define `[EBP-4] = 1`.
8. Chama `FUN_10001fd0(1)`.
9. Define `[EBP-4] = 0`.
10. Chama `FUN_10001fd0(1)`.
11. Define `[EBP-4] = -1`.
12. Chama `FUN_10001fd0(1)`.
13. Restaura `ExceptionList = [EBP-0xC]`.
14. Retorna.

## Globais / estruturas (offsets)
- `ExceptionList`: global/ponteiro de registro de exceção restaurado de `[EBP-0xC]`.
- `DAT_10100444`: fallback global usado quando `[ECX + 0x24] == NULL`.
- Estrutura apontada por `ECX` (inferência):
  - `+0x24`: ponteiro (`undefined1 *`), possivelmente string/objeto.
  - `+0x28`: inteiro/flag de condição.
- Frame do chamador (inferência de layout SEH):
  - `[EBP-0x04]`: estado de exceção (`__ehstate`).
  - `[EBP-0x0C]`: registro de exceção anterior.
  - `[EBP-0x10]`: ponteiro/contexto local.

## Chamadas importantes
- `FUN_10099a6c()`: obtém/contextualiza `ECX` (inferência).
- `FUN_1009d0d2(0, puVar2)`: chamada condicional com ponteiro de `+0x24` ou fallback `DAT_10100444`.
- `FUN_10001fd0(1)`: chamada repetida; provável helper de transição/destruição/unwind (inferência, função não identificada).

## Pseudocódigo limpo
```c
// Provável rotina de limpeza/unwind SEH (inferência)
void FUN_1008da9e(void)
{
    void *ctx = FUN_10099a6c();          // ECX
    local_ctx = ctx;                     // [EBP-0x10]

    int flag = *(int *)((char *)ctx + 0x28);

    eh_state = 2;                        // [EBP-4]

    if (flag != 0) {
        unsigned char *p = *(unsigned char **)((char *)ctx + 0x24);
        if (p == NULL) {
            p = (unsigned char *)0x10100444; // DAT_10100444
        }
        FUN_1009d0d2(0, p);
    }

    FUN_10001fd0(1);
    eh_state = 1;

    FUN_10001fd0(1);
    eh_state = 0;

    FUN_10001fd0(1);
    eh_state = -1;

    FUN_10001fd0(1);

    ExceptionList = saved_prev_exception_list; // [EBP-0xC]
}
```