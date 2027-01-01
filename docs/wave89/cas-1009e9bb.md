# Relatório de tradução — `FUN_1009e9bb`

## Nome provável
`FreeSurface` / liberação de superfície gráfica atual ou informada *(inferência)*.

## Parâmetros
- `param_1` (`int`): ponteiro/handle da estrutura a liberar. Se for `0`, a função obtém o objeto atual a partir do contexto global.

## Comportamento passo a passo
1. Verifica se o contexto global `DAT_10114878` está inicializado (`!= -1`). Se não estiver, retorna.
2. Resolve o alvo:
   - se `param_1 != 0`, usa `param_1`;
   - caso contrário, chama `(*DAT_101001a0)(DAT_10114878)` para obter o objeto atual;
   - se o resultado for `0`, retorna.
3. Libera, se não nulos, os subobjetos/buffers nos offsets:
   - `+0x24`
   - `+0x28`
   - `+0x30`
   - `+0x38`
   - `+0x40`
   - `+0x44`
4. Libera o campo `+0x50`, exceto quando ele aponta para o buffer padrão/compartilhado `DAT_101174e8`.
5. Libera a própria estrutura alvo com `FUN_1009a7ab`.
6. Chama `(*DAT_10100190)(DAT_10114878, 0)` para limpar/redefinir o objeto atual do contexto global.
7. Retorna.

## Globais e estruturas relevantes
- `DAT_10114878`: contexto global de gráficos/dispositivo; sentinela `-1` indica não inicializado *(inferência)*.
- `DAT_101001a0`: ponteiro de função usado como getter do objeto atual a partir do contexto global *(inferência)*.
- `DAT_10100190`: ponteiro de função usado como setter do objeto atual do contexto global, chamado com valor `0` *(inferência)*.
- `DAT_101174e8`: buffer padrão/compartilhado que não deve ser liberado *(inferência)*.
- `FUN_1009a7ab`: rotina de liberação/destruição de memória/objeto *(inferência)*.
- Estrutura alvo possui campos ponteiro nos offsets `0x24`, `0x28`, `0x30`, `0x38`, `0x40`, `0x44` e `0x50`.

## Chamadas importantes
- `FUN_1009a7ab`: liberação dos subcampos e da estrutura principal.
- `(*DAT_101001a0)(DAT_10114878)`: obtenção do objeto atual quando `param_1 == 0`.
- `(*DAT_10100190)(DAT_10114878, 0)`: limpeza do objeto atual após a liberação.

## Pseudocódigo limpo

```c
void FreeSurfaceOrCurrent(int target)
{
    if (DAT_10114878 == -1) {
        return;
    }

    if (target == 0) {
        target = GetCurrentObject(DAT_10114878);
        if (target == 0) {
            return;
        }
    }

    if (*(void **)(target + 0x24) != NULL) FreeObject(*(void **)(target + 0x24));
    if (*(void **)(target + 0x28) != NULL) FreeObject(*(void **)(target + 0x28));
    if (*(void **)(target + 0x30) != NULL) FreeObject(*(void **)(target + 0x30));
    if (*(void **)(target + 0x38) != NULL) FreeObject(*(void **)(target + 0x38));
    if (*(void **)(target + 0x40) != NULL) FreeObject(*(void **)(target + 0x40));
    if (*(void **)(target + 0x44) != NULL) FreeObject(*(void **)(target + 0x44));

    if (*(void **)(target + 0x50) != &DAT_101174e8) {
        FreeObject(*(void **)(target + 0x50));
    }

    FreeObject(target);

    SetCurrentObject(DAT_10114878, 0);
}
```