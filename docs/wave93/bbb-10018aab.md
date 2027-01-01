# Relatório de tradução — `FUN_10018aab`

## Nome provável
`FUN_10018aab` — provavelmente uma rotina de **processamento/liberação de dois objetos temporários e chamada de operação sobre cópias locais** (inferência). O nome exato não pode ser determinado apenas pelo decompilado.

## Parâmetros (inferência)
A assinatura decompilada aparece como `void FUN_10018aab(void)`, mas o código acessa a pilha via `unaff_EBP`:

- `EBP + 0x8` → `puVar1`: ponteiro para o primeiro objeto/estrutura (`undefined1 *`).
- `EBP + 0xC` → `puVar2`: ponteiro para o segundo objeto/estrutura (`undefined1 *`).

Inferência: a função recebe, na prática, **dois ponteiros** como parâmetros, embora a assinatura exibida não os declare.

## Variáveis locais relevantes
- `EBP - 0x2C`: primeira estrutura/objeto local de 16 bytes (inferência pelo deslocamento até `EBP - 0x1C`).
- `EBP - 0x1C`: segunda estrutura/objeto local de 16 bytes (inferência).
- `EBP - 0x4`: estado de exceção/trylevel ou controle de destruição (inferência).
- `EBP - 0xC`: ponteiro salvo da cadeia de exceção (`ExceptionList`).

## Passo a passo
1. Chama `FUN_1007622c()`, provavelmente prólogo de tratamento de exceção/SEH (inferência).
2. Obtém `puVar1 = *(EBP + 8)`.
3. Copia o primeiro byte de `*puVar1` para a estrutura local em `EBP - 0x2C`.
4. Chama `FUN_10001fd7(0)`, provavelmente ajuste de estado de exceção (inferência).
5. Chama `FUN_10001e5b(puVar1, 0, DAT_100d1420)`, provavelmente inicialização/construção/associação do objeto apontado por `puVar1` com o global `DAT_100d1420` (inferência).
6. Obtém `puVar2 = *(EBP + 0xC)`.
7. Define `*(EBP - 4) = 0`.
8. Copia o primeiro byte de `*puVar2` para a estrutura local em `EBP - 0x1C`.
9. Chama `FUN_10001fd7(0)`.
10. Chama `FUN_10001e5b(puVar2, 0, DAT_100d1420)`.
11. Define `*(EBP - 4) = 1`.
12. Se `puVar1 != NULL`, chama `FUN_10004083()` e depois `FUN_10003f9a(puVar1)`, provavelmente limpeza/destruição/liberação do primeiro objeto (inferência).
13. Se `puVar2 != NULL`, chama `FUN_10004083()` e depois `FUN_10003f9a(puVar2)`, provavelmente limpeza/destruição/liberação do segundo objeto (inferência).
14. Chama `FUN_1002df7a(EBP - 0x2C, EBP - 0x1C)`, provavelmente operação sobre as duas estruturas locais (inferência).
15. Define `*(EBP - 4) = 0`.
16. Chama `FUN_10001fd7(1)`.
17. Define `*(EBP - 4) = -1`.
18. Chama `FUN_10001fd7(1)`.
19. Restaura `ExceptionList = *(EBP - 0xC)`.
20. Retorna.

## Globais / estruturas / offsets
- `DAT_100d1420`: global usado como terceiro argumento de `FUN_10001e5b`; provavelmente tabela de tipo, vtable, descritor ou dado global associado à construção/inicialização (inferência).
- `ExceptionList`: global de cadeia de exceção SEH; restaurada ao final.
- `EBP + 0x8`: parâmetro 1, ponteiro para objeto.
- `EBP + 0xC`: parâmetro 2, ponteiro para objeto.
- `EBP - 0x2C`: início da primeira estrutura local.
- `EBP - 0x1C`: início da segunda estrutura local.
- `EBP - 0x4`: estado de exceção/trylevel.
- `EBP - 0xC`: ponteiro salvo de `ExceptionList`.

## Chamadas importantes
- `FUN_1007622c()`: provável prólogo de tratamento de exceção (inferência).
- `FUN_10001fd7(int)`: provável ajuste/epílogo de estado de exceção (inferência).
- `FUN_10001e5b(ptr, 0, DAT_100d1420)`: provável inicialização/construção/associação de objeto (inferência).
- `FUN_10004083()`: provável preparação para liberação/destruição (inferência).
- `FUN_10003f9a(ptr)`: provável destruição/liberação do objeto (inferência).
- `FUN_1002df7a(&local1, &local2)`: provável operação principal sobre as duas estruturas locais (inferência).

## Pseudocódigo limpo (inferência)

```c
void FUN_10018aab(void *obj1, void *obj2)  // assinatura inferida
{
    unsigned char local1[16];  // EBP - 0x2C, tamanho inferido
    unsigned char local2[16];  // EBP - 0x1C, tamanho inferido

    EH_Prolog();  // FUN_1007622c, inferência

    local1[0] = *(unsigned char *)obj1;
    EH_State(0);  // FUN_10001fd7(0), inferência
    InitOrBind(obj1, 0, DAT_100d1420);  // FUN_10001e5b, inferência

    local2[0] = *(unsigned char *)obj2;
    EH_State(0);
    InitOrBind(obj2, 0, DAT_100d1420);

    trylevel = 1;  // *(EBP - 4) = 1

    if (obj1 != NULL) {
        PrepareRelease();  // FUN_10004083, inferência
        ReleaseOrDestroy(obj1);  // FUN_10003f9a, inferência
    }

    if (obj2 != NULL) {
        PrepareRelease();
        ReleaseOrDestroy(obj2);
    }

    ProcessLocals(local1, local2);  // FUN_1002df7a, inferência

    trylevel = 0;
    EH_State(1);

    trylevel = -1;
    EH_State(1);

    ExceptionList = savedExceptionList;
}
```