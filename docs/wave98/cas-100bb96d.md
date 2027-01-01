# Relatório de tradução

## Nome provável
`alloc_small` — alocador de objetos pequenos do gerenciador de memória JPEG (libjpeg-like), provavelmente método `alloc_small` de `jpeg_memory_mgr`.

## Assinatura provável
```c
void *alloc_small(j_common_ptr cinfo, int pool_id, size_t sizeofobject);
```

## Parâmetros
- `param_1` / `cinfo`: ponteiro para estrutura comum JPEG (`j_common_ptr`).
- `param_2` / `pool_id`: identificador do pool de vida útil; aceita apenas `0` ou `1` (inferência: 0 = permanente, 1 = imagem).
- `param_3` / `sizeofobject`: tamanho solicitado em bytes.

## Retorno
- Ponteiro para a área de dados alocada (`puVar3 + 4`, ou seja, após cabeçalho de 16 bytes).
- Em caso de erro fatal, a função não retorna normalmente (chama `error_exit`).

## Passo a passo
1. Obtém o gerenciador de memória: `mem = cinfo->mem` (`iVar1 = param_1[1]`).
2. Se `param_3 > 0x3b9ac9f0`, chama `FUN_100bb950(cinfo, 3)` (erro fatal, código 3; inferência: requisição grande demais).
3. Alinha `param_3` para múltiplo de 8, se necessário.
4. Valida `pool_id`: se `< 0` ou `> 1`, define erro `0xe` (14), registra `param_2` como parâmetro da mensagem e chama `error_exit`.
5. Aloca bloco de `param_3 + 0x10` bytes via `FUN_100bdd60(cinfo, param_3 + 0x10)` (inferência: alocador de baixo nível, equivalente a `jpeg_get_small`).
6. Se a alocação falhar (`NULL`), chama `FUN_100bb950(cinfo, 4)` (erro fatal, código 4; inferência: sem memória).
7. Atualiza o total de espaço alocado: `mem[0x4c] += param_3 + 0x10`.
8. Lê a cabeça atual da lista do pool: `uVar2 = mem[0x3c + pool_id * 4]`.
9. Preenche o cabeçalho do bloco:
   - `puVar3[0] = uVar2` (próximo nó / lista encadeada);
   - `puVar3[1] = param_3` (tamanho alinhado);
   - `puVar3[2] = 0`.
10. Atualiza a cabeça da lista do pool: `mem[0x3c + pool_id * 4] = puVar3`.
11. Retorna `puVar3 + 4` (ponteiro de dados, após cabeçalho de 0x10 bytes).

## Globais / estruturas observadas
- `param_1[0]`: ponteiro para `jpeg_error_mgr` (usado em `*param_1`).
- `param_1[1]`: ponteiro para gerenciador de memória (`mem`).
- `mem + 0x3c`: início da lista encadeada de blocos pequenos por pool (`small_list[2]`, inferência), indexada por `pool_id * 4`.
- `mem + 0x4c`: contador total de espaço alocado (`total_space_allocated` ou campo equivalente, inferência).
- Cabeçalho de cada bloco: 3 palavras de 4 bytes:
  - offset `+0x00`: próximo bloco / lista encadeada;
  - offset `+0x04`: tamanho alinhado;
  - offset `+0x08`: campo zerado (inferência: reservado/bytes usados).
- Área de dados retornada começa em `+0x10`.

## Chamadas importantes
- `FUN_100bb950(param_1, 3)`: erro fatal com código 3.
- `FUN_100bb950(param_1, 4)`: erro fatal com código 4.
- `FUN_100bdd60(param_1, param_3 + 0x10)`: alocação de baixo nível do bloco (inferência: `jpeg_get_small` ou wrapper de `malloc`).
- `(**(code **)*param_1)(param_1)`: chamada de `error_exit` da estrutura de erro.

## Pseudocódigo limpo
```c
void *alloc_small(j_common_ptr cinfo, int pool_id, size_t size)
{
    my_mem_ptr mem = (my_mem_ptr)cinfo->mem;

    if (size > 0x3B9AC9F0) {
        fatal_error(cinfo, 3);
    }

    if (size & 7) {
        size += 8 - (size & 7);
    }

    if (pool_id < 0 || pool_id > 1) {
        cinfo->err->msg_code = 0x0E;
        cinfo->err->msg_parm.i[0] = pool_id;
        cinfo->err->error_exit(cinfo);
    }

    block_header_t *hdr = (block_header_t *)low_level_alloc(cinfo, size + 0x10);
    if (hdr == NULL) {
        fatal_error(cinfo, 4);
    }

    mem->total_space_allocated += size + 0x10;   /* observado em mem + 0x4c */

    hdr->next = mem->small_list[pool_id];        /* observado em mem + 0x3c */
    hdr->size = size;
    hdr->reserved = 0;

    mem->small_list[pool_id] = hdr;

    return (void *)(hdr + 1); /* +0x10 bytes */
}
```