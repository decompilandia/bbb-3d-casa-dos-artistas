# Relatório de decompilação — `__setjmp3`

## Nome provável
`__setjmp3` — implementação interna do MSVC do mecanismo `setjmp`/`longjmp`, com suporte a SEH (Structured Exception Handling) e cópia de slots extras. (inferência: biblioteca Visual Studio, assinatura e magic `0x56433230` = "VC20")

## Parâmetros
- `param_1` (`undefined4 *`): ponteiro para o buffer `jmp_buf`/`_JUMP_BUFFER` de destino.
- `param_2` (`int`): modo/quantidade de slots extras a copiar (0, 1 ou ≥2). (inferência)
- `param_3` (`void *`): ponteiro para nó de registro de exceção (Exception Registration Record) usado quando `param_2 != 0`. (inferência)
- `param_4` (`undefined4`): valor de "try level"/cookie gravado em `param_1[7]` quando `param_2 >= 2`. (inferência)

## Passo a passo
1. Salva registradores não-voláteis no buffer: `EBP`, `EBX`, `EDI`, `ESI`.
2. Salva `ESP` (ponteiro de pilha) em `param_1[4]`.
3. Salva endereço de retorno em `param_1[5]`.
4. Grava magic `0x56433230` ("VC20") em `param_1[8]` e zera `param_1[9]`.
5. Lê `ExceptionList` (FS:[0]) e armazena em `param_1[6]`.
6. Define `param_1[7]` conforme o estado da lista de exceções e `param_2`:
   - Se `ExceptionList == -1`: `param_1[7] = -1`.
   - Se `param_2 == 0`: `param_1[7] = *(ExceptionList + 0xc)`.
   - Se `param_2 != 0`: armazena `param_3` em `param_1[9]`; se `param_2 == 1`, `param_1[7] = *(param_3 + 0xc)`; se `param_2 >= 2`, `param_1[7] = param_4` e copia até 6 words extras da pilha (`stack0x00000014`) para `param_1[10..]`.
7. Retorna 0.

## Globais / estruturas (offsets)
- `ExceptionList` (global/TEB, FS:[0]): lista encadeada de registros de exceção SEH.
- `param_1[0]` = EBP; `[1]` = EBX; `[2]` = EDI; `[3]` = ESI; `[4]` = ESP; `[5]` = EIP/retorno; `[6]` = ExceptionList; `[7]` = try level/id; `[8]` = magic `0x56433230`; `[9]` = ponteiro auxiliar (param_3); `[10..15]` = slots extras copiados da pilha.
- Offset `+0xc` dentro do nó de exceção: campo de nível/identificador (inferência).
- `stack0x00000014`: área de argumentos extras na pilha (inferência).

## Chamadas importantes
- Nenhuma chamada de função; acesso direto a `ExceptionList` e à pilha.

## Pseudocódigo limpo
```c
int __setjmp3(jmp_buf *buf, int mode, void *excNode, int tryLevel) {
    buf->ebp = EBP;
    buf->ebx = EBX;
    buf->edi = EDI;
    buf->esi = ESI;
    buf->esp = ESP;
    buf->eip = retaddr;
    buf->magic = 0x56433230;   // "VC20"
    buf->aux  = 0;
    buf->excList = ExceptionList;

    if (ExceptionList == (void*)-1) {
        buf->tryLevel = -1;
    } else if (mode == 0) {
        buf->tryLevel = *(int*)((char*)ExceptionList + 0xc);
    } else {
        buf->aux = excNode;
        if (mode == 1) {
            buf->tryLevel = *(int*)((char*)excNode + 0xc);
        } else {
            buf->tryLevel = tryLevel;
            unsigned n = mode - 2;
            if (n > 6) n = 6;
            unsigned *src = (unsigned*)&stack_args;
            unsigned *dst = &buf->extra[0];
            for (; n; n--, src++, dst++) *dst = *src;
        }
    }
    return 0;
}
```