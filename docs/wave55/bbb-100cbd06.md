# Relatório de tradução — `FUN_100cbd06`

## Nome provável (inferência)
`bbRead` / leitura de bytes de arquivo: lê `param_3` bytes de `param_1` para o buffer `param_2`, retornando a quantidade efetivamente lida.

## Assinatura inferida
```c
int FUN_100cbd06(void *arquivo, void *buffer, int quantidade);
```

## Parâmetros
- `param_1`: handle/objeto de arquivo de origem (inferência).
- `param_2`: buffer de destino.
- `param_3`: quantidade de bytes a ler.

## Retorno
- `0` se `param_3 == 0`.
- `iVar2 - 2` quando a leitura pelo subsistema ativo tem sucesso.
- `0x7fffffff` em caso de falha, com erro global ajustado para `0x16` (inferência: `EINVAL`).

## Passo a passo
1. Se `param_3 == 0`, retorna `0`.
2. Se `DAT_100fe7e4 != 0`, há um subsistema ativo (inferência: sistema de arquivos virtual/pacote/dispositivo).
3. Adquire o lock associado a `DAT_1012f938` via `DAT_100d113c`.
4. Verifica `DAT_1012f934`:
   - Se for diferente de `0`, libera o lock via `DAT_100d1138` e chama `FUN_1007ac83(0x13)`.
   - Caso contrário, mantém o lock adquirido.
5. Revalida `DAT_100fe7e4`:
   - Se ainda ativo, chama `FUN_100cbe15(DAT_100fe7e4, 0x1001, param_1, param_3, param_2, param_3, DAT_100fe7fc)`.
   - Se o resultado for `0`, considera falha:
     - libera o lock/estado conforme o caso;
     - obtém ponteiro de erro via `FUN_1007ab41`;
     - grava `0x16` nesse ponteiro;
     - retorna `0x7fffffff`.
   - Se o resultado for diferente de `0`, libera o lock/estado conforme o caso e retorna `resultado - 2`.
6. Se o subsistema não estiver ativo após a revalidação, libera o lock/estado conforme o caso.
7. Se não houver subsistema ativo, usa o caminho padrão: `FUN_100cc030(param_1, param_2, param_3)`.

## Globais / estruturas (offsets)
- `DAT_100fe7e4`: ponteiro/objeto do subsistema ativo (inferência).
- `DAT_100fe7fc`: parâmetro auxiliar/contexto passado ao subsistema (inferência).
- `DAT_1012f938`: objeto de sincronização (inferência: seção crítica/mutex).
- `DAT_1012f934`: flag de estado/reentrância associado ao lock.
- `DAT_100d113c`: ponteiro de função para adquirir lock.
- `DAT_100d1138`: ponteiro de função para liberar lock.
- `FUN_1007ab41()`: retorna ponteiro para área de erro/errno global.

## Chamadas importantes
- `FUN_100cbe15`: operação de leitura no subsistema ativo (inferência).
- `FUN_100cc030`: leitura fallback no sistema de arquivos padrão.
- `FUN_1007ac83(0x13)` / `FUN_1007ace4(0x13)`: ajuste de estado/lock aninhado (inferência).
- `FUN_1007ab41`: acesso ao erro global.

## Pseudocódigo limpo
```c
int FUN_100cbd06(void *arquivo, void *buffer, int quantidade)
{
    if (quantidade == 0) {
        return 0;
    }

    if (DAT_100fe7e4 != 0) {
        ((void (*)(void *))DAT_100d113c)(&DAT_1012f938);

        int jaBloqueado = (DAT_1012f934 != 0);

        if (jaBloqueado) {
            ((void (*)(void *))DAT_100d1138)(&DAT_1012f938);
            FUN_1007ac83(0x13);
        }

        if (DAT_100fe7e4 != 0) {
            int resultado = FUN_100cbe15(
                DAT_100fe7e4,
                0x1001,
                arquivo,
                quantidade,
                buffer,
                quantidade,
                DAT_100fe7fc
            );

            if (resultado == 0) {
                if (!jaBloqueado) {
                    ((void (*)(void *))DAT_100d1138)(&DAT_1012f938);
                } else {
                    FUN_1007ace4(0x13);
                }

                undefined4 *erro = (undefined4 *)FUN_1007ab41();
                *erro = 0x16;
                return 0x7fffffff;
            }

            if (!jaBloqueado) {
                ((void (*)(void *))DAT_100d1138)(&DAT_1012f938);
            } else {
                FUN_1007ace4(0x13);
            }

            return resultado - 2;
        }

        if (!jaBloqueado) {
            ((void (*)(void *))DAT_100d1138)(&DAT_1012f938);
        } else {
            FUN_1007ace4(0x13);
        }
    }

    return FUN_100cc030(arquivo, buffer, quantidade);
}
```