# Relatório de função (inferência)

## Nome provável
`LiberarEntidadeErecursosAssociados` / `DestroyEntityWithAssociatedResources` (inferência)

## Assinatura
```c
void FUN_100b8a5b(int *param_1, int *param_2, int *param_3);
```

## Parâmetros
- `param_1`: ponteiro para handle/ID da entidade ou objeto principal; pode ser `NULL`.
- `param_2`: ponteiro para handle/ID de um recurso associado (inferência: malha, textura, brush ou objeto filho); pode ser `NULL`.
- `param_3`: ponteiro para handle/ID de outro recurso associado; pode ser `NULL`.

Os valores são lidos uma vez em variáveis locais antes da liberação, e os ponteiros de origem são zerados ao final.

## Passo a passo
1. Inicializa `iVar1`, `iVar2` e `local_8` com `0`.
2. Se `param_1` não for nulo, copia `*param_1` para `iVar1`.
3. Se `param_2` não for nulo, copia `*param_2` para `iVar2`.
4. Se `param_3` não for nulo, copia `*param_3` para `local_8`.
5. Chama `FUN_100b8aef(iVar1, iVar2, local_8)`, provavelmente para desvincular/preparar os recursos antes da liberação (inferência).
6. Se `iVar2` for diferente de zero:
   - chama `FUN_100bcfc0(iVar1, iVar2, 0x4000, 0xffffffff)`, provavelmente removendo/desassociando o recurso da entidade principal com flags/parâmetros fixos (inferência);
   - chama `FUN_100b8d3d(iVar2)`, provavelmente liberando/destruindo o recurso;
   - zera `*param_2`.
7. Se `local_8` for diferente de zero:
   - chama `FUN_100bcfc0(iVar1, local_8, 0x4000, 0xffffffff)`;
   - chama `FUN_100b8d3d(local_8)`;
   - zera `*param_3`.
8. Se `iVar1` for diferente de zero:
   - chama `FUN_100b8d3d(iVar1)`, provavelmente liberando/destruindo a entidade principal;
   - zera `*param_1`.
9. Retorna sem valor.

## Globais / estruturas / offsets
- Não há acesso direto a globais nomeadas no trecho.
- Não há offsets de estrutura além da desreferenciação simples `*param_1`, `*param_2`, `*param_3`.
- Constantes observadas:
  - `0x4000` (16384), passada como terceiro argumento de `FUN_100bcfc0`;
  - `0xffffffff` (-1), passada como quarto argumento de `FUN_100bcfc0`.

## Chamadas importantes
- `FUN_100b8aef(iVar1, iVar2, local_8)`: provável etapa de desvinculação/preparação conjunta dos três handles (inferência).
- `FUN_100bcfc0(iVar1, recurso, 0x4000, 0xffffffff)`: provável remoção/desassociação do recurso secundário/terciário da entidade principal (inferência).
- `FUN_100b8d3d(handle)`: provável liberação/destruição efetiva do handle (inferência).

## Pseudocódigo limpo
```c
void LiberarEntidadeErecursosAssociados(int *entidadePtr,
                                       int *recurso1Ptr,
                                       int *recurso2Ptr)
{
    int entidade = 0;
    int recurso1 = 0;
    int recurso2 = 0;

    if (entidadePtr != NULL) entidade = *entidadePtr;
    if (recurso1Ptr != NULL) recurso1 = *recurso1Ptr;
    if (recurso2Ptr != NULL) recurso2 = *recurso2Ptr;

    // Provável desvinculação/preparação conjunta.
    DesvincularOuPreparar(entidade, recurso1, recurso2);

    if (recurso1 != 0) {
        RemoverOuDesassociar(entidade, recurso1, 0x4000, -1);
        LiberarHandle(recurso1);
        if (recurso1Ptr != NULL) *recurso1Ptr = 0;
    }

    if (recurso2 != 0) {
        RemoverOuDesassociar(entidade, recurso2, 0x4000, -1);
        LiberarHandle(recurso2);
        if (recurso2Ptr != NULL) *recurso2Ptr = 0;
    }

    if (entidade != 0) {
        LiberarHandle(entidade);
        if (entidadePtr != NULL) *entidadePtr = 0;
    }
}
```