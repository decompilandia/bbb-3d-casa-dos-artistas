# Relatório de decompilação — `FUN_1008fea9`

## Nome provável (inferência)
Rotina de **travamento/obtenção de região de um buffer de pixels/superfície**, retornando ponteiro para a região solicitada e informações de transbordo (`wrap`).

## Assinatura observada
```c
undefined4 FUN_1008fea9(
    int param_1,        // objeto/superfície (inferência)
    int param_2,        // offset inicial (inferência)
    int param_3,        // quantidade/tamanho solicitado (inferência)
    int *param_4,       // saída: ponteiro para início da região
    undefined4 *param_5,// saída: ponteiro base do buffer
    int *param_6,       // saída: tamanho disponível até o fim
    int *param_7        // saída: tamanho de transbordo/wrap
);
```

Retorno: `1` em sucesso, `0` em falha/parâmetros inválidos.

## Passo a passo
1. Guarda o objeto original em `iVar5` e o offset original em `iVar6`.
2. Lê flags de formato/estado em `obj + 0x13c`.
3. Lê o tamanho base em `obj + 0x10c`.
4. Se a flag `0x40` estiver ativa, dobra o tamanho.
5. Se a flag `0x10` estiver ativa, dobra novamente o tamanho.
6. Limita `param_3` ao tamanho calculado.
7. Valida:
   - `param_2 < tamanho`
   - `param_2 >= 0`
   - `param_3 >= 0`
8. Se válido, processa até duas escritas pendentes armazenadas no objeto:
   - índices em `obj + 0x120` e `obj + 0x124`;
   - valores em `obj + 0x118` e `obj + 0x11c`;
   - conforme combinações de flags, escreve 1, 2 ou 4 bytes no buffer `obj + 0x104`;
   - marca cada índice pendente como `-1`.
9. Calcula a região de saída:
   - Se `offset + quantidade > tamanho`: retorna ponteiro para `buffer + offset`, tamanho até o fim, ponteiro base do buffer e quantidade de transbordo.
   - Caso contrário: retorna ponteiro para `buffer + offset`, quantidade solicitada, base `0` e transbordo `0`.
10. Se inválido, zera todas as saídas e retorna `0`.

## Globais/estruturas (offsets observados)
- `obj + 0x104`: ponteiro para o buffer de dados (inferência).
- `obj + 0x10c`: tamanho base do buffer (inferência).
- `obj + 0x118`: valor pendente 0 (inferência).
- `obj + 0x11c`: valor pendente 1 (inferência).
- `obj + 0x120`: índice pendente 0 (inferência).
- `obj + 0x124`: índice pendente 1 (inferência).
- `obj + 0x13c`: flags de formato/estado (inferência).

## Chamadas importantes
Nenhuma chamada externa observada; a rotina opera apenas por leitura/escrita de memória.

## Pseudocódigo limpo
```c
int LockBufferRegion(void *obj, int offset, int count,
                     void **out_ptr, void **out_base,
                     int *out_available, int *out_wrap)
{
    uint flags = obj->flags;          // obj + 0x13c
    int size = obj->base_size;        // obj + 0x10c

    if (flags & 0x40) size <<= 1;
    if (flags & 0x10) size <<= 1;

    if (count > size) count = size;

    if (offset < size && offset >= 0 && count >= 0) {
        // Flush de até duas escritas pendentes
        int *pending_values = (int *)((char *)obj + 0x118);
        int *pending_indices = (int *)((char *)obj + 0x120);

        for (int i = 0; i < 2; i++) {
            int idx = pending_indices[i];
            if (idx >= 0) {
                int value = pending_values[i];

                int cond_2bytes = ((flags & 0x10) && (flags & 0x20)) ||
                                  ((flags & 0x08) && (flags & 0x40));
                int cond_4bytes = (flags & 0x10) && (flags & 0x40);
                int cond_1byte  = (flags & 0x08) && (flags & 0x20);

                if (cond_2bytes)
                    *(unsigned short *)((char *)obj->buffer + idx * 2) = (unsigned short)value;
                if (cond_4bytes)
                    *(unsigned int *)((char *)obj->buffer + idx * 4) = value;
                if (cond_1byte)
                    *(unsigned char *)((char *)obj->buffer + idx) = (unsigned char)value;
            }
            pending_indices[i] = -1;
        }

        if (size < offset + count) {
            *out_ptr = (char *)obj->buffer + offset;
            *out_available = size - offset;
            *out_base = obj->buffer;
            *out_wrap = offset + count - size;
        } else {
            *out_ptr = (char *)obj->buffer + offset;
            *out_available = count;
            *out_base = NULL;
            *out_wrap = 0;
        }
        return 1;
    }

    *out_ptr = NULL;
    *out_base = NULL;
    *out_available = 0;
    *out_wrap = 0;
    return 0;
}
```