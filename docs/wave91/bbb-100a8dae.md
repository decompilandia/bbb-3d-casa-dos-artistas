# Relatório de Análise — `FUN_100a8dae`

## Nome provável (inferência)
`OggVorbis_FreePageBuffers` / limpeza de buffers de páginas Ogg Vorbis (FMOD 3.60, Xbox 360). A função percorre uma lista ligada de nós, libera o buffer apontado por cada nó e o próprio nó, depois "apara" (realloc) o buffer principal ao tamanho efetivamente usado e zera os campos de controle.

## Parâmetros
- `param_1` (int/ponteiro): ponteiro para a estrutura de contexto do decodificador Ogg Vorbis (inferência). Contém campos de buffer e uma lista ligada de páginas.

## Passo a passo
1. Lê a cabeça da lista ligada em `param_1 + 0x54` para `_Dst`.
2. Enquanto `_Dst != NULL`:
   a. Salva o próximo nó (`_Dst[1]`).
   b. Chama `FUN_10091bd9` (provável `FMOD_Memory_Free`) passando `*_Dst` (ponteiro ao buffer/página armazenado no nó), com rastreio de arquivo/linha (`...vor...`, 0x84).
   c. Zera 8 bytes do nó (`_memset(_Dst, 0, 8)`).
   d. Chama `FUN_10091bd9` novamente passando `_Dst` (libera o próprio nó), linha 0x86.
   e. Avança para o próximo nó salvo.
3. Se `param_1 + 0x50 != 0` (há bytes pendentes/extras):
   a. Chama `FUN_10091c7c` (provável `FMOD_Memory_Realloc`) com o buffer atual (`param_1 + 0x44`), novo tamanho = `0x4c + 0x50`, rastreio linha 0x8b.
   b. Atualiza o ponteiro do buffer (`param_1 + 0x44`).
   c. Atualiza o tamanho usado (`param_1 + 0x4c += param_1 + 0x50`).
   d. Zera `param_1 + 0x50`.
4. Zera `param_1 + 0x48` (inferência: posição de leitura/escrita ou tamanho alocado).
5. Zera a cabeça da lista (`param_1 + 0x54 = 0`).

## Globais / Estruturas (offsets)
Estrutura apontada por `param_1` (inferência — nomes hipotéticos):
- `+0x44`: ponteiro para buffer principal de dados (`data`/`buffer`).
- `+0x48`: campo de controle (inferência: posição de leitura ou tamanho alocado); zerado ao final.
- `+0x4c`: tamanho usado do buffer (`used_size`).
- `+0x50`: bytes pendentes/extras a incorporar (`pending`/`extra`); zerado após realloc.
- `+0x54`: cabeça da lista ligada de nós de página (`page_list_head`).

Nó da lista ligada (8 bytes):
- `+0x00`: ponteiro para buffer/página a liberar (`page_data`).
- `+0x04`: próximo nó (`next`).

Globais/strings:
- `s_C__dev_fmod360src_ogg_vorbis_vor_100ef49c`: caminho de origem para rastreio de memória (debug) do FMOD.

Chamadas importantes:
- `FUN_10091bd9` (inferência: `FMOD_Memory_Free` / deallocator com rastreio de arquivo/linha).
- `FUN_10091c7c` (inferência: `FMOD_Memory_Realloc`).
- `_memset`.

## Pseudocódigo limpo

```c
void OggVorbis_FreePageBuffers(void *ctx)  // inferência de nome
{
    Node *node = ctx->page_list_head;       // +0x54
    while (node != NULL) {
        Node *next = node->next;            // +0x04
        FMOD_Memory_Free(0, node->page_data, SRC_PATH, 0x84);  // +0x00
        memset(node, 0, 8);
        FMOD_Memory_Free(0, node, SRC_PATH, 0x86);
        node = next;
    }

    if (ctx->pending != 0) {                // +0x50
        ctx->buffer = FMOD_Memory_Realloc(  // +0x44
            0, ctx->buffer,
            ctx->used_size + ctx->pending,  // +0x4c + +0x50
            SRC_PATH, 0x8b);
        ctx->used_size += ctx->pending;     // +0x4c
        ctx->pending = 0;                   // +0x50
    }

    ctx->field_48 = 0;                      // +0x48
    ctx->page_list_head = 0;                // +0x54
}
```