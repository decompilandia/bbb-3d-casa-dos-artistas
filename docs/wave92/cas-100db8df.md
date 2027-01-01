# Relatório de tradução — `FUN_100db8df`

## Nome provável
`FUN_100db8df` — provável rotina de cálculo/consulta de valor ponderado por índice em uma estrutura de objeto (inferência: pode estar ligada a animação/keyframes do Blitz3D, dada a soma recursiva por índice e a divisão de campos de arrays).

## Parâmetros
- `param_1` (`float`, usado como ponteiro): referência a uma estrutura de objeto (cast para `int` em `iVar1`).
- `param_2` (`int`): índice solicitado; se `< 0`, a função soma os valores de todos os índices válidos.

## Passo a passo
1. Converte `param_1` para ponteiro inteiro `iVar1`.
2. Valida a estrutura:
   - Se o campo no offset `+0x58` for `< 2`, **ou**
   - o campo no offset `+0x04` for `== 0`, **ou**
   - `param_2 >=` o campo no offset `+0x34` (quantidade/limite),
   - então retorna a constante global `_DAT_10103ac4`.
3. Se `param_2 < 0`:
   - Inicializa acumulador `fVar3 = 0`.
   - Se o campo `+0x34` for `> 0`, itera `iVar2` de `0` até `< count`, chamando recursivamente `FUN_100db8df(iVar1, iVar2)` e acumulando o resultado.
   - Retorna a soma acumulada.
4. Caso contrário (`param_2 >= 0` e válido):
   - Lê um `longlong` do array apontado por `+0x44`, no elemento `param_2` (stride `0x10`), offset `+8` dentro do elemento.
   - Lê um `int` do array apontado por `+0x48`, no elemento `param_2` (stride `0x20`), offset `+8` dentro do elemento.
   - Retorna a divisão `longlong / int`.

## Globais / estruturas (offsets)
- Estrutura principal (apontada por `param_1`):
  - `+0x04`: `int` — flag/validade (se `== 0`, retorna constante).
  - `+0x34`: `int` — quantidade/limite de índices.
  - `+0x44`: `int` — ponteiro para array A (stride `0x10` bytes por elemento).
  - `+0x48`: `int` — ponteiro para array B (stride `0x20` bytes por elemento).
  - `+0x58`: `int` — campo de estado (se `< 2`, retorna constante).
- Array A (`+0x44`): elemento de `0x10` bytes; valor lido como `longlong` no offset `+8` do elemento.
- Array B (`+0x48`): elemento de `0x20` bytes; valor lido como `int` no offset `+8` do elemento.
- Global `_DAT_10103ac4`: constante retornada em casos inválidos (valor não determinado pelo decompilado).

## Chamadas importantes
- Recursão: `FUN_100db8df(iVar1, iVar2)` no ramo `param_2 < 0`.
- Leitura de constante global `_DAT_10103ac4`.

## Pseudocódigo limpo
```c
float10 FUN_100db8df(float objHandle, int index)
{
    Obj* obj = (Obj*)(int)objHandle;

    // validação
    if (obj->field_58 < 2 ||
        obj->field_04 == 0 ||
        index >= obj->count_34) {
        return (float10)_DAT_10103ac4;
    }

    // soma de todos os índices
    if (index < 0) {
        float10 sum = 0.0;
        if (obj->count_34 > 0) {
            for (int i = 0; i < obj->count_34; i++) {
                sum += FUN_100db8df((float)(int)obj, i);
            }
        }
        return sum;
    }

    // valor por índice
    longlong a = *(longlong*)((char*)obj->arrayA_44 + 8 + index * 0x10);
    int     b = *(int*)    ((char*)obj->arrayB_48 + 8 + index * 0x20);
    return (float10)a / (float10)b;
}
```