# Relatório de tradução — `FUN_100bc6a2`

## Nome provável
`ResetarFinalizarEstadoEntidade` (inferência) — rotina que encerra/finaliza o estado atual de uma entidade/objeto e dispara callbacks de limpeza.

## Assinatura
```c
void FUN_100bc6a2(int *entidade, int contexto, int *saidaOpcional);
```

## Parâmetros
- `entidade` (`param_1`): ponteiro para estrutura de entidade/objeto com campos de estado.
- `contexto` (`param_2`): ponteiro para estrutura de contexto/sistema associado.
- `saidaOpcional` (`param_3`): ponteiro de saída opcional; se não nulo, recebe o valor anterior de `entidade[0xf]`.

## Passo a passo
1. Se `saidaOpcional != NULL`, copia `entidade[0xf]` para `*saidaOpcional`.
2. Se o estado atual (`entidade[0]`) for `4` ou `5`, chama a função apontada por `contexto[0x24]`, passando `contexto[0x28]` e `entidade[3]`.
3. Se o estado atual for `6`, chama `FUN_100c1f73(entidade[1], contexto)`.
4. Copia `entidade[10]` para `entidade[0xd]` e `entidade[0xc]`.
5. Zera `entidade[0]` (estado), `entidade[7]` e `entidade[8]`.
6. Se `entidade[0xe]` for um ponteiro de função válido, chama-o com `(0, 0, 0)`, armazena o retorno em `entidade[0xf]` e também em `contexto[0x30]`.

## Globais / estruturas (offsets)
Estrutura `entidade` (`int *`):
- `[0]`: estado/tipo atual (valores observados: 0, 4, 5, 6)
- `[1]`: parâmetro usado por `FUN_100c1f73`
- `[3]`: parâmetro passado ao callback de `contexto`
- `[7]`: campo zerado na finalização
- `[8]`: campo zerado na finalização
- `[10]`: valor base copiado para `[0xc]` e `[0xd]`
- `[0xc]`: campo de controle (recebe `[10]`)
- `[0xd]`: campo de controle (recebe `[10]`)
- `[0xe]`: ponteiro de função de callback (chamado com `(0,0,0)`)
- `[0xf]`: resultado do callback; também exposto via `saidaOpcional` e `contexto[0x30]`

Estrutura `contexto` (`int` base):
- `+0x24`: ponteiro de função (callback de finalização para estados 4/5)
- `+0x28`: primeiro argumento desse callback
- `+0x30`: campo que recebe o retorno do callback de `entidade[0xe]`

## Chamadas importantes
- Callback indireto em `contexto + 0x24`: `(*(code **)(contexto + 0x24))(contexto[0x28], entidade[3])` — usado quando estado é 4 ou 5.
- `FUN_100c1f73(entidade[1], contexto)` — usado quando estado é 6.
- Callback indireto em `entidade[0xe]`: `entidade[0xe](0, 0, 0)` — finalização pós-reset.

## Pseudocódigo limpo
```c
void ResetarFinalizarEstadoEntidade(Entidade *e, Contexto *ctx, int *saidaOpcional)
{
    if (saidaOpcional != NULL) {
        *saidaOpcional = e->campo_0f;
    }

    if (e->estado == 4 || e->estado == 5) {
        ctx->cb_finalizacao(ctx->arg_cb, e->campo_3);
    }

    if (e->estado == 6) {
        FUN_100c1f73(e->campo_1, ctx);
    }

    e->campo_0d = e->campo_10;
    e->campo_0c = e->campo_10;

    e->estado = 0;
    e->campo_7 = 0;
    e->campo_8 = 0;

    if (e->cb_pos_reset != NULL) {
        int r = e->cb_pos_reset(0, 0, 0);
        e->campo_0f = r;
        ctx->campo_30 = r;
    }
}
```