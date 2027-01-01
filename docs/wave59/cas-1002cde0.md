# Relatório de tradução — `FUN_1002cde0`

## Nome provável (inferência)
`AssignOrCreateRefCountedObject` / atribuição com contagem de referências de objeto.

## Assinatura observada
```c
int *FUN_1002cde0(int *param_1, uint param_2, undefined4 param_3)
```

## Parâmetros (inferência)
- `param_1`: ponteiro de destino onde será armazenado o ponteiro do objeto resultante.
- `param_2`: ponteiro do objeto anterior/antigo a ser liberado, se não for `0`.
- `param_3`: chave/identificador/tipo usado para obter ou criar o novo objeto.

## Globais observadas
- `DAT_10133198`: contador global usado para inicializar `DAT_101331a0` quando este vale `0`.
- `DAT_101331a0`: identificador/contexto global passado para `FUN_1008d3cf`.

## Estrutura/offsets observados
- Objeto em `iVar1`:
  - offset `+0`: ponteiro de vtable/estrutura base, usado indiretamente via `*piVar2`.
  - offset `+4`: contador de referências; valor `-1` parece indicar “não contável/estático”.
- Objeto antigo em `param_2`:
  - offset `+4`: contador de referências.

## Chamadas importantes
- `FUN_1008cbab`: provável entrada em seção crítica/lock (inferência).
- `FUN_1008cc47`: provável saída de seção crítica/unlock (inferência).
- `FUN_1008d3cf(param_3, iVar1, 2)`: provável busca/criação de objeto a partir de `param_3` e do contexto global (inferência).
- `(**(code **)*puVar3)(1)`: chamada virtual, provável destrutor/liberação do objeto antigo quando a contagem chega a zero (inferência).

## Passo a passo
1. Configura tratamento de exceções/SEH.
2. Entra em região protegida (`FUN_1008cbab`).
3. Se `DAT_101331a0 == 0`, incrementa `DAT_10133198` e copia esse valor para `DAT_101331a0`.
4. Guarda `iVar1 = DAT_101331a0`.
5. Sai da região protegida (`FUN_1008cc47`).
6. Chama `FUN_1008d3cf(param_3, iVar1, 2)` e obtém `piVar2`.
7. Extrai `iVar1 = *piVar2`.
8. Armazena `*param_1 = iVar1`.
9. Entra em região protegida.
10. Se `*(int *)(iVar1 + 4) != -1`, incrementa o contador de referências em `iVar1 + 4`.
11. Sai da região protegida.
12. Se `param_2 != 0`, processa o objeto antigo:
    - entra em região protegida;
    - lê `iVar1 = *(int *)(param_2 + 4)`;
    - se `iVar1 != 0` e `iVar1 != -1`, decrementa `*(int *)(param_2 + 4)`;
    - calcula `puVar3 = param_2` se o contador ainda for diferente de zero, senão `NULL`;
    - sai da região protegida;
    - se `puVar3 != NULL`, chama o primeiro método virtual com argumento `1`.
13. Restaura `ExceptionList`.
14. Retorna `param_1`.

## Pseudocódigo limpo
```c
int *FUN_1002cde0(int *dest, uint old_obj, undefined4 key)
{
    int *result_ptr;
    int obj;
    int *old_ptr;
    int refcount;

    /* proteção de concorrência inferida */
    lock();

    if (DAT_101331a0 == 0) {
        DAT_10133198++;
        DAT_101331a0 = DAT_10133198;
    }

    int context = DAT_101331a0;
    unlock();

    result_ptr = FUN_1008d3cf(key, context, 2);
    obj = *result_ptr;
    *dest = obj;

    lock();
    if (*(int *)(obj + 4) != -1) {
        (*(int *)(obj + 4))++;
    }
    unlock();

    if (old_obj != 0) {
        lock();
        refcount = *(int *)(old_obj + 4);
        if (refcount != 0 && refcount != -1) {
            *(int *)(old_obj + 4) = refcount - 1;
        }
        old_ptr = (*(int *)(old_obj + 4) != 0) ? (int *)old_obj : NULL;
        unlock();

        if (old_ptr != NULL) {
            (*(void (**)(int))old_ptr[0])(1); /* chamada virtual inferida */
        }
    }

    return dest;
}
```