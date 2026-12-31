# Relatório de tradução — `FUN_1008f5eb`

## Nome provável (inferência)
Rotina de obtenção/criação lazy de um *facet* de locale (padrão MSVC STL), possivelmente ligada a `std::locale` / `use_facet` / `_Getfacet`. A presença da string `"missing locale facet"` e do cache global `DAT_101331b8` reforça essa interpretação.

## Assinatura observada
Ghidra mostra `int FUN_1008f5eb(void)`, mas o código usa `unaff_EBP`, indicando prólogo/quadro não totalmente reconhecido. Há acesso a um slot/parâmetro em `EBP+0x10`, portanto a assinatura real não é recuperável com segurança a partir do snippet.

## Parâmetros / slots relevantes
- `EBP+0x10`: byte lido como flag/condição (`*(char *)(EBP + 0x10)`); também é sobrescrito com o ponteiro alocado em `operator_new(8)` (inferência: slot temporário do compilador para limpeza em caso de exceção).
- `EBP-4`: estado de exceção local (`EH state`).
- `EBP-0x1c`: objeto de exceção C++ montado antes de `__CxxThrowException_8`.
- `EBP-0xc`: `ExceptionList` salvo, restaurado no epílogo.

## Passo a passo
1. Executa rotinas de prólogo/configuração de exceção (`FUN_10099a6c`, `FUN_1008cbab`).
2. Define o estado de exceção local `EBP-4 = 0`.
3. Obtém um locale/global via `FUN_1008d6c6()`.
4. Busca um facet nesse locale com `FUN_1008d09c(locale, 1)`.
5. Se o facet for encontrado (`iVar3 != 0`), segue para o epílogo e retorna esse ponteiro.
6. Se não for encontrado:
   - Verifica se deve lançar exceção: se `EBP+0x10 == 0` ou `FUN_1008d0f2() == 0`, monta a mensagem `"missing locale facet"`, prepara objeto de exceção com vtable `PTR_FUN_10100fa0` e lança via `__CxxThrowException_8`.
   - Caso contrário, tenta usar o cache global `DAT_101331b8`.
   - Se o cache estiver vazio:
     - Aloca 8 bytes com `operator_new(8)`.
     - Se a alocação for válida:
       - Inicializa `puVar4[1] = 0`.
       - Define `EBP-4 = 2`.
       - Define `*puVar4 = &PTR_FUN_10100f28`.
       - Chama `FUN_1008d9e5(&DAT_10110ea4)`.
       - Chama `FUN_1008da9e()`.
     - Restaura `EBP-4 = 0`.
     - Chama `FUN_1008fc14(puVar4)`, armazena o resultado em `DAT_101331b8` e em `iVar3`.
7. Define `EBP-4 = -1`.
8. Executa epílogo (`FUN_1008cc47`), restaura `ExceptionList` e retorna `iVar3`.

## Globais / estruturas / offsets
- `DAT_101331b8`: ponteiro global/cache para facet criado (inferência).
- `DAT_10110ea4`: argumento passado a `FUN_1008d9e5` (inferência: nome/dados de locale, possivelmente `"C"`).
- `s_missing_locale_facet_10110e8c`: string de erro `"missing locale facet"`.
- `PTR_FUN_10100f28`: vtable do facet alocado.
- `PTR_FUN_10100fa0`: vtable do objeto de exceção lançado.
- `DAT_10106120`: informação de lançamento usada por `__CxxThrowException_8`.
- `ExceptionList` (`FS:[0]`): lista de tratamento de exceção, restaurada em `EBP-0xc`.

## Chamadas importantes
- `FUN_10099a6c`, `FUN_1008cbab`: prólogo/configuração de exceção (inferência).
- `FUN_1008d6c6`: obtém locale/global (inferência).
- `FUN_1008d09c(locale, 1)`: busca facet (inferência).
- `FUN_1008d0f2`: condição auxiliar para decidir se lança exceção (inferência).
- `FUN_1009b5b7(&msg)`: prepara mensagem/objeto de exceção (inferência).
- `__CxxThrowException_8`: lança exceção C++.
- `operator_new(8)`: aloca facet.
- `FUN_1008d9e5(&DAT_10110ea4)`: inicialização/construção do facet (inferência).
- `FUN_1008da9e`: finalização/registro auxiliar (inferência).
- `FUN_1008fc14(puVar4)`: registra/retorna facet criado (inferência).
- `FUN_1008cc47`: epílogo/limpeza de exceção (inferência).

## Pseudocódigo limpo
```c
int FUN_1008f5eb(/* slot/flag em EBP+0x10, conforme decompilação */)
{
    // prólogo de exceção omitido
    EH_STATE = 0;

    locale = FUN_1008d6c6();
    facet = FUN_1008d09c(locale, 1);

    if (facet == 0) {
        if (flag == 0 || !FUN_1008d0f2()) {
            msg = "missing locale facet";
            FUN_1009b5b7(&msg);

            exc.vtable = &PTR_FUN_10100fa0;
            __CxxThrowException_8(&exc, &DAT_10106120);
            // não retorna
        }

        facet = DAT_101331b8;
        if (facet == 0) {
            puVar4 = operator_new(8);

            if (puVar4 != NULL) {
                puVar4[1] = 0;
                EH_STATE = 2;
                puVar4[0] = &PTR_FUN_10100f28;

                FUN_1008d9e5(&DAT_10110ea4);
                FUN_1008da9e();
            }

            EH_STATE = 0;
            facet = FUN_1008fc14(puVar4);
            DAT_101331b8 = facet;
        }
    }

    EH_STATE = -1;
    // epílogo de exceção omitido
    return facet;
}
```