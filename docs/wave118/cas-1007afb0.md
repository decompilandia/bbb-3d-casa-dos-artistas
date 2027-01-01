# Relatório de tradução — `FUN_1007afb0`

## Nome provável
`FUN_1007afb0` — provável rotina de avanço/iteração em estrutura ligada ou árvore de nós (inferência), atualizando in-place o nó atual apontado por `param_1`.

## Assinatura
```c
void __fastcall FUN_1007afb0(int *param_1);
```

- `param_1`: ponteiro para uma variável `int` que contém o ponteiro do nó atual. A função modifica `*param_1`.

## Passo a passo
1. Lê o nó atual em `piVar3 = *param_1`.
2. Se `piVar3[5] == 0` e o campo no offset `+4` do nó pai (`piVar3[1]`) aponta de volta para `piVar3`, então avança para o próximo nó em `piVar3[2]` e retorna.
3. Caso contrário, lê `iVar1 = *piVar3` (primeiro campo do nó atual).
4. Se `iVar1` for igual à sentinela global `DAT_1013261c`:
   - move para o nó pai em `piVar3 = piVar3[1]`;
   - se o nó original ainda for igual a `*piVar3`, sobe repetidamente: define `*param_1` como o nó pai atual e avança para o próximo pai, enquanto `*param_1 == *piVar3`;
   - por fim define `*param_1` como o último `piVar3` e retorna.
5. Caso contrário, percorre a lista secundária começando em `*(iVar1 + 8)`, avançando por `+8`, até encontrar `DAT_1013261c`; mantém o último nó antes da sentinela em `iVar1`.
6. Define `*param_1 = iVar1` e retorna.

## Globais / estruturas (offsets observados)
- `DAT_1013261c`: sentinela/fim de lista (inferência).
- Estrutura de nó (inferência):
  - offset `0`: primeiro campo, usado como ponteiro/identificador de lista ou objeto (`*piVar3`).
  - offset `1`: ponteiro para nó pai (`piVar3[1]`).
  - offset `2`: ponteiro para próximo nó/irmão (`piVar3[2]`).
  - offset `4`: campo no nó pai que pode apontar para o nó atual (`*(piVar3[1] + 4)`).
  - offset `5`: flag/estado (`piVar3[5]`).
  - offset `8`: encadeamento secundário (`*(iVar1 + 8)`, `*(iVar2 + 8)`).

## Chamadas importantes
- Nenhuma chamada de função observada.
- Apenas leitura da global `DAT_1013261c`.

## Pseudocódigo limpo
```c
void __fastcall FUN_1007afb0(int *param_1)
{
    int *atual = (int *)*param_1;

    // Caso 1: nó atual é o primeiro filho do pai e flag em +5 é 0
    if (atual[5] == 0 && *(int **)(atual[1] + 4) == atual) {
        *param_1 = atual[2]; // avança para próximo irmão
        return;
    }

    int cabeca = *atual;

    // Caso 2: chegou a sentinela; sobe na hierarquia
    if (cabeca == DAT_1013261c) {
        int *pai = (int *)atual[1];

        if (*param_1 == *pai) {
            do {
                *param_1 = (int)pai;
                pai = (int *)pai[1];
            } while (*param_1 == *pai);
        }

        *param_1 = (int)pai;
        return;
    }

    // Caso 3: percorre lista secundária até a sentinela
    int *cursor = (int *)(cabeca + 8);
    int *ultimo = (int *)cabeca;

    for (; cursor != (int *)DAT_1013261c; cursor = (int *)cursor[8]) {
        ultimo = cursor;
    }

    *param_1 = (int)ultimo;
    return;
}
```