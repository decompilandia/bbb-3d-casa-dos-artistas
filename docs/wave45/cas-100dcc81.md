# FUN_100dcc81 — provável rotina de apresentação/flip com callback de desenho (inferência)

## Assinatura provável

```c
int FUN_100dcc81(void *obj, undefined4 param_2, undefined4 param_3, int (*callback)(void*, undefined4, undefined4));
```

- `obj` (`param_1`): objeto principal, provavelmente canvas/superfície/buffer gráfico (inferência).
- `param_2`, `param_3`: argumentos repassados ao callback; semântica não determinável pelo trecho.
- `param_4`: ponteiro de função/callback chamado após preparação do buffer.

## Campos/offsets observados

| Offset / variável | Uso observado | Interpretação provável |
|---|---|---|
| `obj + 0x58` | comparado com `2`; se `< 2`, retorna `-0x83` | contador/dimensão/profundidade mínima; erro `-131` |
| `obj + 0x1d8` | usado como `local_8`; passado a `FUN_100f164f`, `FUN_100f1497` | subobjeto/superfície de destino (inferência) |
| `local_14 + 4` | lido em `iVar1` | quantidade de linhas/altura/largura do buffer obtido (inferência) |
| `stack0xffffffd8` / `local_10` | array de ponteiros para buffers de linha na pilha | área temporária alocada dinamicamente na pilha (inferência de VLA/alloca) |

## Fluxo passo a passo

1. Converte `param_1` para `iVar6 = (int)param_1`.
2. Se `*(int*)(obj + 0x58) < 2`, retorna `-0x83` (`-131`).
3. Chama `FUN_100dcb0d(obj)`; se diferente de `0`, retorna esse erro.
4. Obtém um buffer/frame com `local_14 = FUN_100dc6a2(obj, -1)`.
5. Lê `iVar1 = *(int*)(local_14 + 4)`.
6. Obtém `iVar5 = FUN_100f00a3(local_14, 0)`, provavelmente pitch/tamanho do buffer.
7. Define `local_8 = obj + 0x1d8`.
8. Obtém `local_18 = FUN_100f164f(local_8, 0)`.
9. Prepara `iVar1 + 1` áreas/buffers na pilha via `FUN_100a7530()` e monta `local_10` como array de ponteiros para essas áreas.
10. Chama `FUN_100dcb75(iVar6, local_14, local_8, local_10, iVar5 / 2)`, provavelmente preparação/cópia inicial das linhas.
11. Executa o callback: `iVar4 = callback(obj, param_2, param_3)`.
12. Se o callback retornar `0` e `FUN_100dcb36(obj)` retornar `0`:
    - Obtém novamente um buffer com `iVar6 = FUN_100dc6a2(obj, -1)`.
    - Lê `uVar2 = *(int*)(iVar6 + 4)`.
    - Obtém `iVar6 = FUN_100f00a3(iVar6, 0)`.
    - Obtém `uVar7 = FUN_100f164f(local_8, 0)`.
    - Trava/obtém ponteiro de destino com `FUN_100f1497(local_8, &local_1c)`.
    - Chama `FUN_100dca4a(local_1c, local_10, iVar5 / 2, iVar6 / 2, iVar1, uVar2, local_18, uVar7)`, provável blit/cópia final.
    - Define retorno `iVar4 = 0`.
13. Retorna `iVar4`.

## Chamadas importantes

- `FUN_100dcb0d`: provável início/bloqueio da operação; sucesso quando retorna `0`.
- `FUN_100dc6a2(obj, -1)`: obtém buffer/frame associado ao objeto.
- `FUN_100f00a3(buf, 0)`: consulta/bloqueia buffer; valor usado como pitch/tamanho.
- `FUN_100f164f(ptr, 0)`: obtém handle/identificador/DC da superfície de destino.
- `FUN_100a7530()`: auxiliar de alocação/preparação na pilha; semântica exata não determinável.
- `FUN_100dcb75(...)`: preparação/cópia inicial usando buffers de linha.
- `param_4` (callback): desenho do usuário/aplicação.
- `FUN_100dcb36(obj)`: finalização/desbloqueio; sucesso quando retorna `0`.
- `FUN_100f1497(ptr, &local_1c)`: obtém ponteiro de destino em `local_1c`.
- `FUN_100dca4a(...)`: cópia/blit final entre buffers.

## Pseudocódigo limpo

```c
int FUN_100dcc81(void *obj, undefined4 arg2, undefined4 arg3, int (*draw)(void*, undefined4, undefined4))
{
    int status;
    void *buffer;
    int count;          // iVar1 = *(buffer + 4)
    int pitchOrSize;    // iVar5
    void *dstSurface;   // local_8 = obj + 0x1d8
    void *dstHandle;    // local_18
    void **rowBuffers;  // local_10
    void *dstPtr;       // local_1c
    int secondPitch;    // iVar6 reutilizado
    undefined4 secondCount; // uVar2
    undefined4 secondHandle; // uVar7

    if (*(int *)((char *)obj + 0x58) < 2)
        return -0x83; // -131

    status = FUN_100dcb0d(obj);
    if (status != 0)
        return status;

    buffer = FUN_100dc6a2(obj, -1);
    count = *(int *)((char *)buffer + 4);
    pitchOrSize = FUN_100f00a3(buffer, 0);

    dstSurface = (char *)obj + 0x1d8;
    dstHandle = FUN_100f164f(dstSurface, 0);

    /* Prepara count+1 buffers/linhas na pilha (inferência). */
    rowBuffers = prepare_stack_buffers(count);

    FUN_100dcb75((int)obj, buffer, dstSurface, rowBuffers, pitchOrSize / 2);

    status = draw(obj, arg2, arg3);

    if (status == 0 && (status = FUN_100dcb36((int)obj)) == 0) {
        buffer = FUN_100dc6a2((int)obj, -1);
        secondCount = *(undefined4 *)((char *)buffer + 4);
        secondPitch = FUN_100f00a3(buffer, 0);
        secondHandle = FUN_100f164f(dstSurface, 0);

        FUN_100f1497(dstSurface, &dstPtr);

        FUN_100dca4a(dstPtr, rowBuffers,
                     pitchOrSize / 2, secondPitch / 2,
                     count, secondCount,
                     dstHandle, secondHandle);

        status = 0;
    }

    return status;
}
```