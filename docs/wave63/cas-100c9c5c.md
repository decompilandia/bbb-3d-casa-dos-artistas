# Relatório de `FUN_100c9c5c`

## Nome provável
`SetAnimFrame` / `DefinirFrameDeAnimacao` (inferência): define o frame de animação de um objeto/entidade.

## Assinatura inferida
```c
int FUN_100c9c5c(void *obj, unsigned int frame, char force, char direct);
```

## Parâmetros
- `param_1` (`obj`): ponteiro para objeto/entidade (inferência).
- `param_2` (`frame`): índice de frame solicitado.
- `param_3` (`force`): flag de forçar operação mesmo se o objeto não estiver marcado como animado (inferência).
- `param_4` (`direct`): flag de caminho direto; quando `0`, ativa bloqueio, espera e restauração de estado (inferência).

## Passo a passo
1. Inicializa `savedState = 0`.
2. Obtém `currentId = FUN_100ce919()`.
3. Se `*(int *)(PTR_DAT_1011b8c4 + 0x1c) == currentId`, zera `DAT_101337d8`.
4. Valida a chamada:
   - `obj != NULL`;
   - se `*(char *)(obj + 0x4d2) == 0`, então exige `force != 0`;
   - exige `frame < *(unsigned int *)(obj + 0x4c4)`.
5. Se inválido, define `DAT_101337d8 = 0x0e` e retorna `0`.
6. Se `direct == 0`:
   - salva estado de `*(void **)(obj + 0x2f0)` em `savedState`;
   - define esse estado para `1`;
   - marca `*(char *)(obj + 0x4d3) = 1`;
   - se `force != 0`, aguarda `DAT_10137b24 == 0`, chamando `FUN_100d6c26(1)` enquanto ocupado.
7. Chama `FUN_100c7906(obj, 0, frame, direct == 0)` para aplicar o frame.
8. Se `direct == 0`:
   - chama `FUN_100c776d(obj)`;
   - limpa `*(char *)(obj + 0x4d3) = 0`;
   - restaura estado de `*(void **)(obj + 0x2f0)` para `savedState`;
   - limpa `*(char *)(obj + 0x4d4) = 0`.
9. Retorna `1`.

## Globais e estruturas
- `PTR_DAT_1011b8c4`: ponteiro para estrutura/contexto global; offset `+0x1c` comparado com retorno de `FUN_100ce919()` (inferência: identificador de contexto/thread/módulo).
- `DAT_101337d8`: código global de estado/erro; `0` em caso de contexto correspondente, `0x0e` em falha de validação.
- `DAT_10137b24`: flag global de ocupado/pendência usada no loop de espera.
- `obj + 0x2f0`: ponteiro para estado/objeto de animação associado (inferência).
- `obj + 0x4c4`: quantidade total de frames/limite superior do frame (inferência).
- `obj + 0x4d2`: flag de animação disponível/ativa (inferência).
- `obj + 0x4d3`: flag de operação em andamento (inferência).
- `obj + 0x4d4`: flag auxiliar limpo ao final da operação (inferência).

## Chamadas importantes
- `FUN_100ce919()`: obtém identificador atual (inferência).
- `FUN_100c5544(...)`: lê estado associado a `obj + 0x2f0`.
- `FUN_100c54a6(...)`: escreve estado associado a `obj + 0x2f0`.
- `FUN_100d6c26(1)`: processa/avança pendências enquanto `DAT_10137b24 != 0` (inferência).
- `FUN_100c7906(...)`: aplica o frame solicitado ao objeto (inferência).
- `FUN_100c776d(...)`: pós-processamento do objeto após aplicação do frame (inferência).

## Pseudocódigo limpo
```c
int SetAnimFrame(void *obj, unsigned int frame, char force, char direct)
{
    unsigned char savedState = 0;
    int currentId = FUN_100ce919();

    if (*(int *)(PTR_DAT_1011b8c4 + 0x1c) == currentId) {
        DAT_101337d8 = 0;
    }

    if (obj == NULL ||
        ((*(char *)(obj + 0x4d2) == 0 && force == 0) ||
         *(unsigned int *)(obj + 0x4c4) <= frame)) {
        DAT_101337d8 = 0x0e;
        return 0;
    }

    if (direct == 0) {
        savedState = FUN_100c5544(*(void **)(obj + 0x2f0));
        FUN_100c54a6(*(void **)(obj + 0x2f0), 1);
        *(unsigned char *)(obj + 0x4d3) = 1;

        if (force != 0) {
            while (DAT_10137b24 != 0) {
                FUN_100d6c26(1);
            }
        }
    }

    FUN_100c7906(obj, 0, frame, direct == 0);

    if (direct == 0) {
        FUN_100c776d(obj);
        *(unsigned char *)(obj + 0x4d3) = 0;
        FUN_100c54a6(*(void **)(obj + 0x2f0), savedState);
        *(unsigned char *)(obj + 0x4d4) = 0;
    }

    return 1;
}
```