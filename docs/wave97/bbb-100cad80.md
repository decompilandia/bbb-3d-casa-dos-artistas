# Relatório de tradução — `_longjmp` (MSVC CRT)

## Nome provável
`_longjmp` — implementação da biblioteca C padrão (Visual Studio 1998/2003) do salto não-local. Restaura o contexto de execução previamente salvo por `_setjmp`/`setjmp`, desenrolando a pilha (SEH) conforme necessário.

## Parâmetros
- `_Buf` (`int *`): ponteiro para o buffer `jmp_buf` (contexto salvo por `setjmp`).
- `_Value` (`int`): valor de retorno a ser entregue ao `setjmp` de origem. **Observação:** não aparece explicitamente no decompilado (inferência: pode ser colocado em `EAX` em assembly não recuperado pelo Ghidra, ou tratado pelo código de retorno de `setjmp`).

## Passo a passo
1. Lê `pvVar1 = (void *)_Buf[6]` — o nó de registro SEH (`ExceptionList`) salvo no buffer.
2. Se `pvVar1 != ExceptionList` (global atual), chama `__global_unwind2(pvVar1)` para desenrolar a pilha globalmente (SEH).
3. Se `pvVar1 != NULL`:
   - Chama `FUN_100cb13a(_Buf + 8)` (inferência: validação de cookie/frame).
   - Se a validação falhar (`iVar2 == 0`) **ou** `_Buf[8] != 0x56433230` (magic "VC20"), chama `__local_unwind2(pvVar1, _Buf[7])` para desenrolar localmente.
   - Caso contrário, se `_Buf[9]` (handler de unwind) não for `NULL`, invoca `(*(code *)_Buf[9])(_Buf)`.
4. Chama `FUN_10076212(0)` (inferência: finalização de SEH / verificação de segurança).
5. Executa salto indireto `(*(code *)_Buf[5])()` — transfere controle para o ponto de retorno salvo (EIP), restaurando os registradores pelo código de `setjmp`.

## Globais / estruturas (offsets do `jmp_buf`)
Buffer tratado como array de `int`:

| Índice | Offset (bytes) | Conteúdo (inferência) |
|--------|----------------|-----------------------|
| `_Buf[0]` | 0 | EBP (frame pointer) |
| `_Buf[1]` | 4 | EBX |
| `_Buf[2]` | 8 | EDI |
| `_Buf[3]` | 12 | ESI |
| `_Buf[4]` | 16 | ESP (stack pointer) |
| `_Buf[5]` | 20 | EIP (ponto de retorno) — alvo do salto final |
| `_Buf[6]` | 24 | `ExceptionList` (nó SEH salvo) |
| `_Buf[7]` | 28 | trylevel (para `__local_unwind2`) |
| `_Buf[8]` | 32 | magic `0x56433230` ("VC20") |
| `_Buf[9]` | 36 | função de unwind/handler (opcional) |

Global:
- `ExceptionList`: cabeça da cadeia SEH atual (thread-local no CRT, tratada como global no decompilado).

## Chamadas importantes
- `__global_unwind2(pvVar1)` — desenrolamento global da pilha (SEH).
- `FUN_100cb13a(_Buf + 8)` — validação (inferência: cookie/segurança do frame).
- `__local_unwind2(pvVar1, _Buf[7])` — desenrolamento local.
- `(*(code *)_Buf[9])(_Buf)` — handler de unwind definido pelo frame (se presente).
- `FUN_10076212(0)` — finalização (inferência: `__security_check_cookie` / epílogo SEH).
- `(*(code *)_Buf[5])()` — salto para o ponto salvo.

## Pseudocódigo limpo
```c
void __cdecl _longjmp(int *_Buf, int _Value)
{
    void *savedExceptionList = (void *)_Buf[6];   // nó SEH salvo

    // desenrolamento global se a cadeia SEH mudou
    if (savedExceptionList != ExceptionList) {
        __global_unwind2(savedExceptionList);
    }

    if (savedExceptionList != NULL) {
        int valid = FUN_100cb13a(_Buf + 8);      // validação (inferência)
        if (valid == 0 || _Buf[8] != 0x56433230) { // magic "VC20"
            __local_unwind2(savedExceptionList, _Buf[7]);
        } else if ((code *)_Buf[9] != NULL) {
            ((void (*)(int *))_Buf[9])(_Buf);      // handler de unwind
        }
    }

    FUN_10076212(0);                              // finalização (inferência)

    // salto para o ponto de retorno salvo por setjmp
    // (_Value é entregue ao setjmp de origem, tipicamente via EAX — inferência)
    ((void (*)(void))_Buf[5])();
}
```