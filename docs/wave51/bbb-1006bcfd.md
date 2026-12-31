# Relatório de decompilação — `FUN_1006bcfd`

## Nome provável (inferência)
Helper interno de obtenção/criação de **facet de `std::locale`** (possivelmente caminho usado por `use_facet`/`_Getfacet`), dada a string de erro `"missing locale facet"` e a criação lazy de um facet padrão em `DAT_100fe5f4`.

## Assinatura observada
O Ghidra marca como `int FUN_1006bcfd(void)`, mas o código acessa `unaff_EBP + 0x10`, indicando que a assinatura real não foi recuperada corretamente.  
**Inferência:** existe ao menos um parâmetro/variável no frame em `EBP+0x10`, usado inicialmente como flag/ponteiro e depois como ponteiro para a string de exceção.

Retorno: `int` (inferência: ponteiro/handle para facet).

## Passo a passo
1. Executa prólogo/controle de exceção (`FUN_1007622c`, `FUN_100694b4`).
2. Define estado de exceção `EBP-4 = 0`.
3. Obtém um valor via `FUN_100174f0()` (inferência: id de facet/locale ou contexto atual).
4. Busca facet via `FUN_100698ea(valor, 1)`.
5. Se encontrado (`iVar3 != 0`), finaliza escopo e retorna o facet.
6. Se não encontrado:
   - Verifica se `EBP+0x10` é não nulo (inferência: flag/ponteiro de permissão ou contexto).
   - Se `FUN_10069940()` indicar que a criação lazy é permitida:
     - Lê cache global `DAT_100fe5f4`.
     - Se cache for `0`:
       - Aloca `0x18` bytes com `operator_new`.
       - Armazena o ponteiro em `EBP+0x10`.
       - Define estado de exceção `EBP-4 = 1`.
       - Constrói objeto via `FUN_1006bdc5(0, 0, 0)` (ou `0` se alocação falhar).
       - Restaura `EBP-4 = 0`.
       - Registra/obtém handle via `FUN_1006c37b(uVar2)`.
       - Salva em `DAT_100fe5f4`.
     - Finaliza escopo e retorna o facet criado/cacheado.
7. Se não houver criação permitida/encontrada, prepara exceção:
   - `EBP+0x10 = "missing locale facet"`.
   - Constrói objeto de exceção via `FUN_10077d37(EBP+0x10)`.
   - Define `EBP-0x1c = &PTR_LAB_100d1f80`.
   - Lança com `__CxxThrowException_8(EBP-0x1c, DAT_100d6ea0)` (não retorna).

## Globais e estruturas (offsets)
- `EBP-4`: estado de exceção/SEH (`0`, `1`, `-1`).
- `EBP-0xc`: `ExceptionList` anterior, restaurada no retorno.
- `EBP-0x1c`: objeto de exceção construído para o throw.
- `EBP+0x10`: slot de frame usado como flag/ponteiro e, no caminho de erro, ponteiro para string literal.
- `DAT_100fe5f4`: cache global de facet padrão (`0` = não inicializado).
- `s_missing_locale_facet_100e1c8c`: string literal `"missing locale facet"`.
- `PTR_LAB_100d1f80`: vtable/tipo da exceção lançada.
- `DAT_100d6ea0`: informação de tipo para `__CxxThrowException_8`.

## Chamadas importantes
- `FUN_1007622c()`: prólogo/controle de exceção (inferência).
- `FUN_100694b4()`: início de escopo protegido (inferência).
- `FUN_100174f0()`: obtém contexto/id usado na busca (inferência).
- `FUN_100698ea(uVar2, 1)`: busca facet; retorna ponteiro/handle ou `0`.
- `FUN_10069940()`: condição para criação lazy (inferência).
- `operator_new(0x18)`: aloca 24 bytes para novo facet.
- `FUN_1006bdc5(0, 0, 0)`: construtor do facet (inferência).
- `FUN_1006c37b(uVar2)`: registro/inserção do facet no cache/locale (inferência).
- `FUN_10077d37(EBP+0x10)`: constrói objeto de exceção a partir da string (inferência).
- `__CxxThrowException_8(...)`: lança exceção C++.

## Pseudocódigo limpo
```c
int FUN_1006bcfd(/* assinatura real não recuperada */)
{
    // prólogo SEH omitido
    EBP[-4] = 0;

    uVar2 = FUN_100174f0();
    iVar3 = FUN_100698ea(uVar2, 1);

    if (iVar3 != 0) {
        EBP[-4] = -1;
        FUN_10069550();
        ExceptionList = EBP[-0xc];
        return iVar3;
    }

    if (EBP[0x10] != 0) { // inferência: flag/ponteiro
        if (FUN_10069940() != 0) {
            iVar3 = DAT_100fe5f4;

            if (DAT_100fe5f4 == 0) {
                pvVar4 = operator_new(0x18);
                EBP[0x10] = pvVar4;
                EBP[-4] = 1;

                if (pvVar4 == NULL) {
                    uVar2 = 0;
                } else {
                    uVar2 = FUN_1006bdc5(0, 0, 0);
                }

                EBP[-4] = 0;
                iVar3 = FUN_1006c37b(uVar2);
                DAT_100fe5f4 = iVar3;
            }

            EBP[-4] = -1;
            FUN_10069550();
            ExceptionList = EBP[-0xc];
            return iVar3;
        }
    }

    EBP[0x10] = (char *)s_missing_locale_facet_100e1c8c;
    FUN_10077d37(&EBP[0x10]);

    EBP[-0x1c] = &PTR_LAB_100d1f80;
    __CxxThrowException_8(&EBP[-0x1c], &DAT_100d6ea0); // não retorna
}
```