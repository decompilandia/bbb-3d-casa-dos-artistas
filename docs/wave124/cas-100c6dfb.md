# Relatório de tradução: `FUN_100c6dfb`

## Nome provável
`SetAnimRange` (inferência): define o intervalo de frames de animação de um objeto/entidade.

## Assinatura provável
```c
int SetAnimRange(void *obj, int firstFrame, int lastFrame);
```

## Parâmetros
- `param_1` (`obj`): ponteiro para estrutura de objeto/entidade (inferência).
- `param_2` (`firstFrame`): frame inicial do intervalo.
- `param_3` (`lastFrame`): frame final do intervalo.

## Passo a passo
1. Chama `FUN_100ce919()` e armazena o resultado em `iVar1` (inferência: obtém contexto/estado atual).
2. Se o campo em `PTR_DAT_1011b8c4 + 0x1c` for igual a `iVar1`, zera `DAT_101337d8` (inferência: limpa código de erro/status).
3. Valida os parâmetros:
   - `param_1` não pode ser nulo;
   - `param_2` e `param_3` não podem ser negativos;
   - `param_2` deve ser menor que a quantidade total de frames (`*(param_1 + 0x10c)`);
   - `param_3` deve ser maior que `param_2`.
4. Se alguma validação falhar, define `DAT_101337d8 = 0x0e` e retorna `0`.
5. Se `param_3` for maior ou igual à quantidade total de frames, ajusta `param_3` para `quantidade - 1`.
6. Armazena `param_2` em `param_1 + 0x110`.
7. Armazena `(param_3 - param_2) + 1` em `param_1 + 0x114`.
8. Chama `FUN_100c6e6a(param_1)` (inferência: atualiza o objeto após alterar o intervalo).
9. Retorna `1` em caso de sucesso.

## Globais e estruturas (offsets)
- `PTR_DAT_1011b8c4`: ponteiro para estrutura global/contexto (inferência); campo em offset `+0x1c` é comparado com o retorno de `FUN_100ce919()`.
- `DAT_101337d8`: código de erro/status global.
- `param_1 + 0x10c`: quantidade total de frames do objeto (inferência).
- `param_1 + 0x110`: frame inicial do intervalo de animação.
- `param_1 + 0x114`: quantidade de frames do intervalo de animação.

## Chamadas importantes
- `FUN_100ce919()`: obtém valor/contexto atual (inferência).
- `FUN_100c6e6a(param_1)`: atualiza o objeto após definir o intervalo (inferência).

## Pseudocódigo limpo
```c
int SetAnimRange(void *obj, int firstFrame, int lastFrame)
{
    int current = FUN_100ce919();

    if (*(int *)(g_context_ptr + 0x1c) == current) {
        g_error_code = 0;
    }

    int frameCount = *(int *)(obj + 0x10c);

    if (obj == NULL ||
        firstFrame < 0 ||
        lastFrame < 0 ||
        frameCount <= firstFrame ||
        lastFrame <= firstFrame) {
        g_error_code = 0x0e;
        return 0;
    }

    if (frameCount <= lastFrame) {
        lastFrame = frameCount - 1;
    }

    *(int *)(obj + 0x110) = firstFrame;
    *(int *)(obj + 0x114) = (lastFrame - firstFrame) + 1;

    FUN_100c6e6a(obj);

    return 1;
}
```