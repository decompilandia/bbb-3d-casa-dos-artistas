# Relatório de função (inferência)

## Nome provável
`AppendVertices` / `AdicionarVértices` (inferência): expande o array de vértices de uma estrutura associada a `param_2`, copiando os vértices antigos e inicializando os novos a partir de `param_3`.

## Assinatura provável
```c
void AppendVertices(void *ctx, SurfaceLike *surf, VertexSource *src, int count);
```
- `param_1`: contexto/alocador (inferência), usado em `FUN_100b1aa8`, `FUN_100b1ade` e lido em `param_1 + 0x68`.
- `param_2`: estrutura de superfície/array de vértices (inferência).
- `param_3`: array de fontes de vértices (inferência).
- `param_4`: quantidade de vértices a adicionar.

## Comportamento passo a passo
1. Valida `param_1`, `param_2` e `param_4`; se algum for zero, retorna.
2. Calcula o novo tamanho do array: `(* (int*)(param_2 + 0xc0) + param_4) * 0x14`.
3. Aloca novo array em `iVar3` via `FUN_100b1aa8(param_1, tamanho)`.
4. Copia o array antigo para o novo via `FUN_10099c40(iVar3, *(param_2 + 0xbc), count_antigo * 0x14)`.
5. Libera o array antigo via `FUN_100b1ade(param_1, *(param_2 + 0xbc))`.
6. Zera `param_2 + 0xbc` temporariamente.
7. Se `param_4 > 0`, percorre as fontes:
   - Calcula o destino `iVar1 = iVar3 + (count_antigo + i) * 0x14`.
   - Chama `FUN_100a41f0(iVar1, fonte + 0)` para inicializar parte do vértice.
   - Aloca buffer de tamanho `fonte[3]` (offset `+0x0c` da fonte) via `FUN_100b1aa8`.
   - Copia dados de `fonte[2]` (offset `+0x08`) para o buffer alocado.
   - Armazena ponteiro em `destino + 0x08` e tamanho em `destino + 0x0c`.
   - Incrementa contador.
   - Copia byte `param_1 + 0x68` para `destino + 0x10`.
   - Avança para a próxima fonte por `5 ints` (20 bytes).
8. Atualiza `param_2 + 0xbc` para o novo array.
9. Atualiza `param_2 + 0xc0` somando `param_4`.
10. Marca bit 2 em `param_2 + 0xb9`.

## Estruturas / offsets observados
### Estrutura de `param_2` (inferência)
- `+0xb9`: byte de flags; recebe `|= 2`.
- `+0xbc`: ponteiro para array de vértices.
- `+0xc0`: quantidade de vértices.

### Elemento do array de vértices, tamanho `0x14` (20 bytes) (inferência)
- `+0x00`: inicializado por `FUN_100a41f0`.
- `+0x08`: ponteiro para buffer de dados alocado.
- `+0x0c`: tamanho do buffer de dados.
- `+0x10`: byte copiado de `param_1 + 0x68`.

### Elemento de fonte em `param_3`, tamanho aparente `0x14` (20 bytes) (inferência)
- `+0x00`: passado como origem para `FUN_100a41f0`.
- `+0x08`: ponteiro para dados de origem.
- `+0x0c`: tamanho em bytes dos dados a copiar.

### Campo em `param_1`
- `+0x68`: byte copiado para cada novo vértice em `destino + 0x10`.

## Chamadas importantes
- `FUN_100b1aa8(param_1, size)`: alocação de memória (inferência).
- `FUN_10099c40(dest, src, size)`: cópia de memória (inferência).
- `FUN_100b1ade(param_1, ptr)`: liberação de memória (inferência).
- `FUN_100a41f0(dest, src)`: inicialização/cópia parcial do vértice (inferência).

## Pseudocódigo limpo
```c
void AppendVertices(void *ctx, SurfaceLike *surf, VertexSource *src, int count)
{
    if (!ctx || !surf || !count)
        return;

    int oldCount = surf->vertexCount; // +0xc0

    Vertex *newArray = Alloc(ctx, (oldCount + count) * sizeof(Vertex)); // 0x14
    Memcpy(newArray, surf->vertices, oldCount * sizeof(Vertex));
    Free(ctx, surf->vertices);
    surf->vertices = NULL;

    int i = 0;
    VertexSource *p = src;

    while (i < count) {
        Vertex *v = &newArray[oldCount + i];

        InitVertexPart(v, p);                 // FUN_100a41f0
        v->data = Alloc(ctx, p->size);        // p->size em +0x0c
        Memcpy(v->data, p->srcData, p->size); // p->srcData em +0x08
        v->size = p->size;                    // +0x0c
        i++;
        v->flag = ctx->field_0x68;            // +0x10 <- ctx +0x68
        p = (VertexSource *)((char *)p + 20); // próximo elemento
    }

    surf->vertices = newArray;                // +0xbc
    surf->vertexCount += count;               // +0xc0
    surf->flags |= 2;                         // +0xb9
}
```