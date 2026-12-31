# Relatório de tradução — `FUN_100bdb85`

## Nome provável (inferência)
`AddAnimSeqs` / adicionar sequências de animação a uma entidade/objeto.  
A função realoca o array de sequências do objeto, copia as antigas, acrescenta `param_4` novas sequências vindas de `param_3`, duplicando strings e blocos de dados, e marca flags de alteração.

## Parâmetros
- `param_1`: contexto/alocador de memória (inferência), usado por `FUN_100b1aa8` e `FUN_100b1ade`.
- `param_2`: ponteiro para o objeto/entidade que possui o array de sequências.
- `param_3`: ponteiro para array de origem com registros de 16 bytes (4 `int`s) por sequência.
- `param_4`: quantidade de sequências a acrescentar.

## Passo a passo
1. Salva `param_2` em `iVar1`, pois `param_2` será reutilizado como contador.
2. Aloca novo array com `(param_4 + objeto->count) * 16` bytes.
3. Copia o array antigo para o início do novo array.
4. Libera o array antigo e zera o ponteiro antigo.
5. Para cada sequência de origem:
   - calcula o destino no novo array em `old_count + i`;
   - aloca `strlen(nome_origem) + 1` bytes e copia o nome;
   - aloca `origem.frame_count * 16` bytes e copia o bloco de dados;
   - copia `frame_count`;
   - copia o byte de tipo/flags;
6. Marca bit `0x20` em `objeto + 0x09`.
7. Atualiza `objeto->seqs = novo_array`.
8. Atualiza `objeto->count += param_4`.
9. Marca bit `0x20` em `objeto + 0xb8`.

## Globais/estruturas (offsets)
Objeto em `param_2` / `iVar1`:
- `+0x09`: byte de flags; recebe `|= 0x20`.
- `+0xb8`: `uint` de flags; recebe `|= 0x20`.
- `+0xd4`: ponteiro para array de sequências.
- `+0xd8`: quantidade de sequências.

Registro de sequência, 16 bytes, em `param_3`:
- `+0x00`: `char*` nome.
- `+0x04`: byte de tipo/flags (lido como `int`, armazenado como `char`).
- `+0x08`: ponteiro para bloco de dados.
- `+0x0c`: `int` quantidade de frames/entradas do bloco.

Chamadas importantes:
- `FUN_100b1aa8(param_1, tamanho)`: alocação (inferência).
- `FUN_10099c40(destino, origem, tamanho)`: cópia de memória, tipo `memcpy` (inferência).
- `FUN_100b1ade(param_1, ponteiro)`: liberação (inferência).
- `_strlen`: tamanho da string.
- `FUN_100a41f0(destino, origem)`: cópia de string, tipo `strcpy` (inferência).

## Pseudocódigo limpo
```c
typedef struct AnimSeq {          // inferência
    char* name;                  // +0x00
    unsigned char type_or_flags;  // +0x04
    void* frames;                // +0x08
    int frame_count;             // +0x0c
} AnimSeq;

typedef struct Object {          // inferência
    unsigned char flags_09;      // +0x09
    /* ... */
    unsigned int flags_b8;       // +0xb8
    AnimSeq* seqs;               // +0xd4
    int seq_count;               // +0xd8
} Object;

void AddAnimSeqs(AllocContext* ctx, Object* obj, AnimSeq* src, int count)
{
    Object* e = obj;
    int old_count = e->seq_count;

    AnimSeq* new_seqs = alloc(ctx, (old_count + count) * sizeof(AnimSeq));
    memcpy(new_seqs, e->seqs, old_count * sizeof(AnimSeq));
    free(ctx, e->seqs);
    e->seqs = NULL;

    for (int i = 0; i < count; i++) {
        AnimSeq* dst = &new_seqs[old_count + i];

        size_t len = strlen(src[i].name);
        dst->name = alloc(ctx, len + 1);
        strcpy(dst->name, src[i].name);

        dst->frames = alloc(ctx, src[i].frame_count * 16);
        memcpy(dst->frames, src[i].frames, src[i].frame_count * 16);

        dst->frame_count = src[i].frame_count;
        dst->type_or_flags = src[i].type_or_flags;
    }

    e->flags_09 |= 0x20;
    e->seqs = new_seqs;
    e->seq_count = old_count + count;
    e->flags_b8 |= 0x20;
}
```