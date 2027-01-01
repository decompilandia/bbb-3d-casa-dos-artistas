# Relatório de tradução — `FUN_1009ee0a`

## Nome provável (inferência)
`MatchCommandOrBinding` / comparador de compatibilidade entre duas entradas nomeadas com flags.

## Assinatura provável
```c
int FUN_1009ee0a(byte *param_1, byte *param_2, uint *param_3);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto de entrada A.
- `param_2`: ponteiro para estrutura/objeto de entrada B.
- `param_3`: ponteiro para flags/modificadores externos.

## Passo a passo
1. Lê o ponteiro armazenado em `param_1 + 4`.
2. Se esse ponteiro for nulo ou o nome em `ponteiro + 8` for string vazia, retorna `1` (caso compatível/curinga).
3. Se o ponteiro de `param_1` for igual ao ponteiro de `param_2`, pula para a verificação de flags.
4. Caso contrário, compara os nomes com `_strcmp`; se forem iguais, segue para a verificação de flags.
5. Se os nomes forem diferentes, retorna `0`.
6. Na verificação de flags, exige:
   - se `*param_2` tiver bit `2` (`0x02`) ativo, então `*param_1` deve ter bit `8` (`0x08`) ativo;
   - se `*param_3` tiver bit `1` (`0x01`) ativo, então `*param_1` deve ter bit `1` (`0x01`) ativo;
   - se `*param_3` tiver bit `2` (`0x02`) ativo, então `*param_1` deve ter bit `2` (`0x02`) ativo.
7. Se todas as condições forem satisfeitas, retorna `1`; caso contrário, retorna `0`.

## Globais/estruturas (offsets observados)
- `param_1 + 0`: byte de flags da entrada A.
- `param_1 + 4`: ponteiro para estrutura associada à entrada A.
- `estrutura_A + 8`: nome em C-string da entrada A.
- `param_2 + 0`: byte de flags da entrada B.
- `param_2 + 4`: ponteiro para estrutura associada à entrada B.
- `estrutura_B + 8`: nome em C-string da entrada B.
- `param_3 + 0`: `uint` com flags/modificadores externos.

## Chamadas importantes
- `_strcmp`: compara os nomes das estruturas associadas quando os ponteiros não são idênticos.

## Pseudocódigo limpo
```c
int MatchCommandOrBinding(byte *entryA, byte *entryB, uint *flags)
{
    void *objA = *(void **)(entryA + 4);

    /* Entrada A sem objeto/nome: considerada compatível. */
    if (objA == NULL || ((char *)objA)[8] == '\0')
        return 1;

    void *objB = *(void **)(entryB + 4);

    /* Mesmo objeto ou mesmo nome: aplica regras de flags. */
    if (objA == objB ||
        strcmp((char *)objA + 8, (char *)objB + 8) == 0)
    {
        if ((((*entryB & 0x02) == 0) || ((*entryA & 0x08) != 0)) &&
            (((*flags & 0x01) == 0) || ((*entryA & 0x01) != 0)) &&
            (((*flags & 0x02) == 0) || ((*entryA & 0x02) != 0)))
        {
            return 1;
        }
    }

    return 0;
}
```