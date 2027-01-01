# Relatório: FUN_10077bfa

## Nome provável
`ProcessEntities` / `UpdateEntityList` (inferência) — itera a lista global de entidades e processa as que possuem flags ativas, com comportamento dependente do modo passado.

## Parâmetros
- `param_1` (int): modo de operação.
  - `1`: conta entidades processadas com sucesso.
  - `0`: processa apenas entidades com bit 1 (0x02) setado e sinaliza falha se alguma retornar -1.

## Passo a passo
1. Inicializa contadores `iVar2 = 0` (sucessos) e `iVar4 = 0` (status de falha).
2. Chama `FUN_1007ac83(2)` — provável lock/início de seção crítica do subsistema 2 (inferência).
3. Itera `iVar3` de `0` até `DAT_10130940` (número de slots/entidades).
4. Para cada slot, obtém ponteiro `iVar1 = g_EntityList[iVar3]`.
5. Se o ponteiro for não-nulo e `(flags & 0x83) != 0` (bits 0, 1 e 7), processa:
   - Chama `FUN_10079910(iVar3, iVar1)` — provável notificação de início de processamento do item (inferência).
   - Re-lê o ponteiro e revalida `(flags & 0x83)`.
   - Se `param_1 == 1`: chama `FUN_10077b67(iVar1)`; se retorno != -1, incrementa `iVar2`.
   - Se `param_1 == 0` e `(flags & 2) != 0`: chama `FUN_10077b67(iVar1)`; se retorno == -1, seta `iVar4 = -1`.
   - Chama `FUN_10079962(iVar3, g_EntityList[iVar3])` — provável notificação de fim de processamento do item (inferência).
6. Chama `FUN_1007ace4(2)` — provável unlock/fim de seção crítica (inferência).
7. Se `param_1 != 1`, retorna `iVar4` (0 ou -1); caso contrário retorna `iVar2` (contagem de sucessos).

## Globais e estruturas
- `DAT_10130940`: quantidade de slots/entidades na lista (inferência: contador global).
- `DAT_1012f93c`: array de ponteiros para entidades, indexado por `iVar3 * 4` (inferência: `g_EntityList`).
- Estrutura de entidade: offset `+0x0c` contém flags (uint/byte). Máscara `0x83` = bits 0, 1 e 7; bit `0x02` indica elegibilidade no modo 0 (inferência).

## Chamadas importantes
- `FUN_1007ac83(2)` / `FUN_1007ace4(2)`: lock/unlock de seção crítica do subsistema 2 (inferência).
- `FUN_10079910(idx, ptr)` / `FUN_10079962(idx, ptr)`: begin/end de processamento por item (inferência).
- `FUN_10077b67(ptr)`: processa/atualiza a entidade; retorna -1 em falha (inferência).

## Pseudocódigo limpo

```c
int ProcessEntities(int mode)
{
    int successCount = 0;
    int failStatus   = 0;

    LockSubsystem(2); // inferência

    for (int i = 0; i < g_EntityCount; i++) {
        Entity *e = g_EntityList[i];
        if (e != NULL && (e->flags & 0x83) != 0) {
            BeginItemProcess(i, e); // inferência

            e = g_EntityList[i];
            if ((e->flags & 0x83) != 0) {
                if (mode == 1) {
                    if (ProcessEntity(e) != -1) // FUN_10077b67
                        successCount++;
                } else if (mode == 0 && (e->flags & 0x02) != 0) {
                    if (ProcessEntity(e) == -1) // FUN_10077b67
                        failStatus = -1;
                }
            }

            EndItemProcess(i, g_EntityList[i]); // inferência
        }
    }

    UnlockSubsystem(2); // inferência

    if (mode != 1)
        return failStatus;
    return successCount;
}
```