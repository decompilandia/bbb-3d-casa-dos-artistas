# Relatório de tradução — `FUN_100bf2ec`

## Nome provável (inferência)
`InicializarRecursoOuContexto` / rotina de criação e validação de um objeto interno associado a `param_1`.

## Assinatura observada
```c
undefined4 FUN_100bf2ec(int param_1, int param_2, char *param_3, int param_4)
```

## Parâmetros
- `param_1`: ponteiro para estrutura/contexto principal. Deve ser não nulo.
- `param_2`: valor inteiro usado como expoente de tamanho. Deve ter valor absoluto entre `8` e `15`. O sinal define uma flag interna.
- `param_3`: ponteiro para string de versão/identificador. Deve ser não nulo e seu primeiro caractere deve ser igual ao primeiro caractere de `s_1_1_3_100f6a98` (observado como `'1'`).
- `param_4`: tamanho esperado da estrutura/contexto, deve ser `0x38` (56).

## Retornos observados
- `0`: sucesso.
- `0xfffffffa` (`-6`): versão/identificador inválido ou tamanho inesperado.
- `0xfffffffe` (`-2`): `param_1 == 0` ou `param_2` fora da faixa `8..15`.
- `0xfffffffc` (`-4`): falha de alocação.

## Passo a passo
1. Valida `param_3`, seu primeiro caractere e `param_4 == 0x38`.
2. Se `param_1 == 0`, retorna erro.
3. Zera o campo `+0x18` da estrutura principal.
4. Se o alocador em `+0x20` for nulo, instala `FUN_100c4304` e zera `+0x28`.
5. Se o liberador em `+0x24` for nulo, instala `FUN_100c4314`.
6. Aloca uma subestrutura de `0x18` bytes usando o alocador de `+0x20`, com argumentos `(userdata=+0x28, count=1, size=0x18)`.
7. Armazena o ponteiro alocado em `+0x1c`.
8. Se a alocação falhar, retorna erro de alocação.
9. Zera os campos `+0x14` e `+0x0c` da subestrutura.
10. Se `param_2 < 0`, torna-o positivo e marca a flag `+0x0c = 1`.
11. Valida se o valor absoluto de `param_2` está entre `8` e `15`.
12. Armazena esse valor em `+0x10` da subestrutura.
13. Chama `FUN_100c3915` com:
    - `param_1`;
    - `0` se a flag `+0x0c` for verdadeira, ou `0x100c41eb` caso contrário;
    - `1 << param_2`, ou seja, tamanho potência de dois entre `256` e `32768`.
14. Armazena o resultado em `+0x14` da subestrutura.
15. Se o resultado for não nulo, chama `FUN_100bf26f(param_1)` e retorna `0`.
16. Caso contrário, chama `FUN_100bf2ae(param_1)` para limpeza e retorna erro de alocação.

## Globais / estruturas e offsets

### Global
- `s_1_1_3_100f6a98`: string global usada para validar o primeiro caractere de `param_3`. Inferência: versão/identificador esperado, possivelmente `"1..."`.

### Estrutura principal apontada por `param_1`
- `+0x18`: campo zerado na inicialização. Semântica exata não determinada.
- `+0x1c`: ponteiro para subestrutura alocada de `0x18` bytes.
- `+0x20`: ponteiro de função alocador. Padrão: `FUN_100c4304`.
- `+0x24`: ponteiro de função liberador/auxiliar. Padrão: `FUN_100c4314`.
- `+0x28`: dado/contexto passado ao alocador.

### Subestrutura alocada, tamanho `0x18`
- `+0x0c`: flag derivada do sinal de `param_2` (`1` se originalmente negativo).
- `+0x10`: valor absoluto validado de `param_2` (`8..15`).
- `+0x14`: resultado de `FUN_100c3915`; ponteiro/handle do recurso criado ou `0` em falha.

## Chamadas importantes
- `FUN_100c4304`: alocador padrão instalado em `+0x20`. Chamado indiretamente.
- `FUN_100c4314`: liberador/auxiliar padrão instalado em `+0x24`.
- `FUN_100c3915`: rotina de criação/alocação do recurso principal, recebe `param_1`, callback/flag e tamanho potência de dois.
- `FUN_100bf26f`: finalização/configuração adicional chamada em caso de sucesso.
- `FUN_100bf2ae`: limpeza chamada em caso de falha.

## Pseudocódigo limpo
```c
uint inicializar_recurso(int ctx, int param2, char *versao, int tamanho_esperado)
{
    if (versao == NULL || *versao != s_1_1_3_100f6a98[0] || tamanho_esperado != 0x38)
        return 0xfffffffa; // -6

    if (ctx == 0)
        return 0xfffffffe; // -2

    *(int *)(ctx + 0x18) = 0;

    if (*(void **)(ctx + 0x20) == NULL) {
        *(void **)(ctx + 0x20) = FUN_100c4304;
        *(int *)(ctx + 0x28) = 0;
    }

    if (*(void **)(ctx + 0x24) == NULL) {
        *(void **)(ctx + 0x24) = FUN_100c4314;
    }

    void *sub = (*(alloc_fn)(ctx + 0x20))(*(void **)(ctx + 0x28), 1, 0x18);
    *(void **)(ctx + 0x1c) = sub;

    if (sub == NULL)
        return 0xfffffffc; // -4

    *(int *)(sub + 0x14) = 0;
    *(int *)(sub + 0x0c) = 0;

    if (param2 < 0) {
        param2 = -param2;
        *(int *)(sub + 0x0c) = 1;
    }

    if (param2 < 8 || param2 > 15)
        return 0xfffffffe; // -2

    *(int *)(sub + 0x10) = param2;

    void *callback_ou_zero = (*(int *)(sub + 0x0c) != 0) ? 0 : 0x100c41eb;

    void *recurso = FUN_100c3915(ctx, callback_ou_zero, 1 << param2);
    *(void **)(sub + 0x14) = recurso;

    if (recurso != NULL) {
        FUN_100bf26f(ctx);
        return 0;
    }

    FUN_100bf2ae(ctx);
    return 0xfffffffc; // -4
}
```