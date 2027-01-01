# Relatório de função decompilada

## Nome provável
`FUN_10009dec` — função wrapper/auxiliar de duas etapas (inferência), sem nome simbólico disponível no trecho fornecido.

## Parâmetros
- `param_1`: `undefined4` — valor/opaco de 4 bytes, provavelmente ponteiro ou handle de objeto/entidade (inferência).

## Passo a passo
1. Chama `FUN_10009e58(param_1)`.
2. Chama `FUN_10009e01(param_1)`.
3. Retorna sem valor.

## Globais / estruturas (offsets)
- Nenhuma global ou acesso a estrutura visível no trecho fornecido.
- Offsets não identificáveis a partir deste código.

## Chamadas importantes
- `FUN_10009e58(param_1)` — primeira etapa de processamento (inferência).
- `FUN_10009e01(param_1)` — segunda etapa de processamento (inferência).

## Pseudocódigo limpo
```c
void FUN_10009dec(void *param_1) // tipo inferido
{
    FUN_10009e58(param_1);
    FUN_10009e01(param_1);
}
```