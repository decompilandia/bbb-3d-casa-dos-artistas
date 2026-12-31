# Relatório de tradução — `FUN_1006feb0`

## Nome provável
Construtor de cópia de uma estrutura/objeto contendo um vetor de elementos de 4 bytes e campos escalares subsequentes (inferência). O nome original não é recuperável do decompilado.

## Assinatura observada
```c
void FUN_1006feb0(undefined1 *param_1, undefined1 *param_2)
```

Parâmetros:
- `param_1`: ponteiro de destino, provável `this`/objeto a ser inicializado (inferência).
- `param_2`: ponteiro de origem, objeto a ser copiado (inferência).

## Visão geral
A função copia um objeto de origem para um objeto de destino. Primeiro copia um byte inicial, depois clona um vetor dinâmico de elementos de 4 bytes, atualizando ponteiros de início/fim/capacidade. Em seguida copia três bytes de flags e uma sequência de campos escalares de 4 bytes do offset `0x14` até `0x60`. Há configuração de tratamento de exceções (SEH) e marcação de estado durante a construção dos elementos do vetor.

## Passo a passo
1. Configura um frame de exceção (`ExceptionList`, `puStack_8`, `local_4`).
2. Se `param_1 == NULL`, não faz nada além de restaurar `ExceptionList`.
3. Copia o byte do offset `0`: `*param_1 = *param_2`.
4. Calcula a quantidade de elementos do vetor da origem:
   - se `*(param_2 + 4) == 0`, quantidade = `0`;
   - senão, quantidade = `(*(param_2 + 8) - *(param_2 + 4)) >> 2`.
   - se o resultado for negativo, ajusta para `0`.
5. Aloca `quantidade * 4` bytes com `operator_new`.
6. Armazena o ponteiro alocado em `param_1 + 4` (início do vetor de destino).
7. Percorre os elementos da origem de `*(param_2 + 4)` até `*(param_2 + 8)`:
   - marca `local_4 = 1`;
   - se o ponteiro de destino atual não for nulo, chama `FUN_10077c30(elemento_origem)`, provavelmente construtor de cópia do elemento com `this` implícito no ponteiro de destino (inferência);
   - avança o ponteiro de destino em 4 bytes.
8. Define `param_1 + 8` e `param_1 + 0xc` para o fim do vetor copiado (fim/capacidade, inferência).
9. Copia três bytes de flags:
   - offsets `0x10`, `0x11`, `0x12`.
10. Copia campos escalares de 4 bytes dos offsets `0x14` até `0x60`, inclusive, da origem para o destino.
11. Restaura `ExceptionList` e retorna.

## Estrutura inferida (offsets)
Base: ponteiro para objeto de tamanho mínimo `0x64` bytes (inferência).

| Offset | Tamanho | Conteúdo inferido |
|---:|---:|---|
| `0x00` | 1 byte | byte inicial/flag copiado diretamente |
| `0x04` | 4 bytes | ponteiro de início do vetor (`_Myfirst`/begin, inferência) |
| `0x08` | 4 bytes | ponteiro de fim do vetor (`_Mylast`/end, inferência) |
| `0x0C` | 4 bytes | ponteiro de capacidade do vetor (`_Myend`/capacity, inferência) |
| `0x10` | 1 byte | flag/byte copiado diretamente |
| `0x11` | 1 byte | flag/byte copiado diretamente |
| `0x12` | 1 byte | flag/byte copiado diretamente |
| `0x14` a `0x60` | 4 bytes cada | campos escalares copiados diretamente (int/float/ponteiro/identificador; semântica não determinável) |

Observação: os campos de `0x14` a `0x60` são 20 campos de 4 bytes (inferência).

## Chamadas importantes
- `operator_new`: aloca memória para o vetor copiado.
- `FUN_10077c30`: provável construtor de cópia de elemento do vetor; chamada com convenção `thiscall`, onde o destino implícito é o ponteiro atual do vetor de destino e o argumento é o elemento de origem (inferência).
- Manipulação de `ExceptionList`: configuração/restauração de frame SEH; `local_4` alterna estado durante construção dos elementos.

## Pseudocódigo limpo
```c
void copiar_objeto(Objeto *dst, const Objeto *src)
{
    if (dst == NULL) {
        return;
    }

    dst->byte0 = src->byte0;

    int count = 0;
    if (src->vec_begin != NULL) {
        count = (src->vec_end - src->vec_begin) >> 2;
    }
    if (count < 0) {
        count = 0;
    }

    void *new_begin = operator_new(count * sizeof(int_or_4bytes));
    dst->vec_begin = new_begin;

    void *src_it = src->vec_begin;
    void *dst_it = new_begin;
    while (src_it != src->vec_end) {
        // estado de construção ativo
        if (dst_it != NULL) {
            construir_copia_elemento(dst_it, src_it); // FUN_10077c30, thiscall inferido
        }
        src_it = (void *)((char *)src_it + 4);
        dst_it = (void *)((char *)dst_it + 4);
    }

    dst->vec_end = dst_it;
    dst->vec_capacity = dst_it;

    dst->flag_10 = src->flag_10;
    dst->flag_11 = src->flag_11;
    dst->flag_12 = src->flag_12;

    // campos escalares de 0x14 até 0x60
    dst->field_14 = src->field_14;
    dst->field_18 = src->field_18;
    // ...
    dst->field_60 = src->field_60;
}
```