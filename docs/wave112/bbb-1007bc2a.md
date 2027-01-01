# Relatório de tradução — `FUN_1007bc2a`

## Nome provável (inferência)
`EntityMatchesTypeAndFlags` / filtro de compatibilidade entre duas entidades/objetos e uma máscara de bits.

## Assinatura observada
```c
uint FUN_1007bc2a(byte *param_1, byte *param_2, uint *param_3);
```

## Parâmetros
- `param_1`: ponteiro para o primeiro objeto/entidade (`byte *`). Offset `0` contém flags; offset `+4` contém ponteiro para registro de tipo/nome.
- `param_2`: ponteiro para o segundo objeto/entidade (`byte *`), com a mesma estrutura.
- `param_3`: ponteiro para um `uint` usado como máscara/condições adicionais.

## Estruturas e offsets observados
- Objeto/entidade:
  - offset `0`: byte de flags/bitmask.
  - offset `+4`: ponteiro para registro associado (`int *`/struct *).
- Registro associado:
  - offset `+8`: string C (`char *`), possivelmente nome/classe/tipo do objeto.
- Nenhum símbolo global é referenciado diretamente no trecho; apenas a função importada `_strcmp`.

## Chamadas importantes
- `_strcmp`: compara as strings nos registros associados quando os ponteiros dos registros diferem.

## Passo a passo
1. Lê o ponteiro do registro associado de `param_1` em `iVar1 = *(int *)(param_1 + 4)`.
2. Se esse ponteiro for nulo ou a string em `iVar1 + 8` for vazia (`'\0'`), retorna `1` (verdadeiro).
3. Caso contrário, compara o registro de `param_1` com o de `param_2`:
   - Se os ponteiros forem iguais, segue para a verificação de flags.
   - Se forem diferentes, compara as strings com `_strcmp`; se forem diferentes, retorna `0` (falso).
4. Se os tipos/nomes forem compatíveis, aplica filtros de bits:
   - Se `*param_2` tiver o bit de valor `2` ativo, exige que `*param_1` tenha o bit de valor `8` ativo.
   - Se `*param_3` tiver o bit de valor `1` ativo, exige que `*param_1` tenha o bit de valor `1` ativo.
   - Se `*param_3` tiver o bit de valor `2` ativo, exige que `*param_1` tenha o bit de valor `2` ativo.
5. Se todas as condições aplicáveis forem satisfeitas, retorna `1`; caso contrário, retorna `0`.

## Pseudocódigo limpo
```c
uint EntityMatchesTypeAndFlags(byte *obj1, byte *obj2, uint *mask)
{
    int *record1 = *(int **)(obj1 + 4);

    // Tipo/nome ausente ou vazio: trata como compatível (inferência).
    if (record1 == NULL || ((char *)record1)[8] == '\0') {
        return 1;
    }

    int *record2 = *(int **)(obj2 + 4);

    if (record1 != record2) {
        if (strcmp((char *)record1 + 8, (char *)record2 + 8) != 0) {
            return 0;
        }
    }

    // Filtros de flags.
    if (((*obj2 & 2) == 0 || (*obj1 & 8) != 0) &&
        ((*mask & 1) == 0 || (*obj1 & 1) != 0) &&
        ((*mask & 2) == 0 || (*obj1 & 2) != 0)) {
        return 1;
    }

    return 0;
}
```