# Relatório de tradução — `FUN_100ccdf7`

## Nome provável
`TryPlayAnimation` / `TriggerAction` (inferência) — tenta disparar uma ação/animação em uma entidade e retorna status de sucesso/falha.

## Parâmetros
- `param_1` (`int`): ponteiro para entidade/objeto alvo (inferência).
- `param_2` (`int`): índice/ID da animação ou ação a executar (inferência).

## Retorno
- `undefined1` (byte/bool): `1` = não executou/falhou (ou condição não atendida); `0` = executou com sucesso (inferência, pela lógica de `uVar4`).

## Passo a passo
1. Inicializa `uVar4 = 1` (resultado padrão = não executado).
2. Adquire lock global `DAT_1015b1c0` via `FUN_100cea24`.
3. Se `param_1 + 0x5c == 0` (sub-objeto ausente), pula para o fim e retorna `1`.
4. Lê flags `uVar1` em `*(param_1+0x5c) + 0x124`.
5. Se `(uVar1 & 0x100000) == 0` **ou** `DAT_1011d6cc > 8`, executa o bloco de disparo:
   - Obtém ponteiro `piVar2 = *(param_1 + 0xc4)` (objeto com vtable).
   - Se `piVar2 == NULL`, pula para o fim (retorna `1`).
   - Se `(uVar1 & 0x1000) != 0`, clampa `param_2` entre `DAT_1011d6d0` (mín) e `DAT_1011d6d4` (máx).
   - Chama método de vtable em `*piVar2 + 0x44`: `iVar3 = piVar2->vtable[0x44/4](piVar2, param_2)`.
   - Se `iVar3 == 0` (falha), pula para o fim (retorna `1`).
6. Se chegou aqui (sucesso ou condição de disparo não aplicável), seta `uVar4 = 0` e `DAT_101337d8 = 0xe` (estado global = 14, inferência).
7. Libera lock via `FUN_100cea36(DAT_1015b1c0)`.
8. Retorna `uVar4`.

## Globais / Estruturas (offsets)
- `DAT_1015b1c0`: lock/mutex global (inferência).
- `DAT_1011d6cc`: contador/limite global (inferência) — comparado com `8`.
- `DAT_1011d6d0`: limite inferior para `param_2` (inferência).
- `DAT_1011d6d4`: limite superior para `param_2` (inferência).
- `DAT_101337d8`: estado global setado a `0xe` (14) em sucesso (inferência).
- `param_1 + 0x5c`: ponteiro para sub-objeto (mesh/animador?) (inferência).
- `sub + 0x124`: flags do sub-objeto (inferência).
- `param_1 + 0xc4`: ponteiro para objeto com vtable (inferência) (animator/controlador).
- `vtable + 0x44`: método chamado com `param_2` (inferência) (ex.: `Play`/`SetSequence`).

## Chamadas importantes
- `FUN_100cea24(DAT_1015b1c0)`: adquire lock (inferência).
- `FUN_100cea36(DAT_1015b1c0)`: libera lock (inferência).
- `(**(code **)(*piVar2 + 0x44))(piVar2, param_2)`: chamada virtual (inferência) — execução da ação/animação.

## Pseudocódigo limpo
```c
// inferência: retorna 0 em sucesso, 1 caso contrário
unsigned char TryPlayAnimation(void *entity, int animId)
{
    unsigned char result = 1;

    Lock(DAT_1015b1c0);

    if (entity->field_5c != NULL) {
        uint flags = entity->field_5c->flags_124;

        // executa se flag 0x100000 não setada OU contador global > 8
        if (((flags & 0x100000) == 0) || (DAT_1011d6cc > 8)) {
            void **animator = entity->field_c4;
            if (animator != NULL) {
                if (flags & 0x1000) {
                    if (animId < DAT_1011d6d0) animId = DAT_1011d6d0;
                    if (DAT_1011d6d4 < animId) animId = DAT_1011d6d4;
                }
                int ok = animator->vtable_method_0x44(animator, animId);
                if (ok != 0) {
                    result = 0;
                    DAT_101337d8 = 0xe; // estado global = 14
                }
            }
        }
    }

    Unlock(DAT_1015b1c0);
    return result;
}
```