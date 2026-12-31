# Relatório de função decompilada

## Nome provável
`Anexar/atualizar superfícies de malha a uma entidade/container` (inferência).  
A função percorre uma lista encadeada de superfícies (`param_2`), inicializa campos de cada superfície, calcula bases de vértices a partir de `param_3` e, quando necessário, insere a superfície na lista interna de `param_1`.

## Assinatura observada
```c
undefined4 FUN_100cfefb(int param_1, int *param_2, int param_3)
```

## Parâmetros
- `param_1`: ponteiro para entidade/container/objeto proprietário (inferência). Possui lista encadeada em `+0x20`/`+0x24`.
- `param_2`: ponteiro para o primeiro nó de uma lista encadeada de superfícies (inferência). O encadeamento usa `param_2[0x19]` como próximo nó.
- `param_3`: ponteiro para descritor de malha/buffer (inferência). Fornece stride, base de vértices e valores de limite.

## Passo a passo
1. Chama `FUN_100cea24` sobre objeto global obtido por `PTR_DAT_1011b8c4 + 0x30`, depois `+0x30`; provável lock/begin de contexto gráfico (inferência).
2. Lê `iVar2 = *(int *)(param_3 + 0x10c)`.
3. Se o byte em `param_3 + 0x124` tiver bit `0x10`, dobra `iVar2`.
4. Lê `iVar3 = *(int *)(param_3 + 0x104)`.
5. Entra em loop sobre a lista começando em `param_2`, enquanto `param_2 != NULL`.
6. Para cada superfície:
   - Define `param_2[0x26] = iVar3` (base de vértices, inferência).
   - Obtém ponteiro `puVar1 = &param_2[0xd]`.
   - Se `(param_3[0x110] + param_3[0x114]) <= *puVar1`, zera `*puVar1`.
   - Define `param_2[0x20] = *puVar1`.
   - Zera `param_2[0x21]`.
   - Define `param_2[0x24] = 1`.
   - Zera `*puVar1`.
   - Zera `param_2[0x29]`, `param_2[0x2a]` e `param_2[0x2d]`.
   - Se o byte em `param_2 + 0xf` não tiver bit `0x20`:
     - Remove o nó da lista atual usando campos `[0]` e `[1]`.
     - Isola o nó em auto-referência temporária.
     - Insere o nó na lista de `param_1`, usando `param_1 + 0x20` e `param_1 + 0x24`.
   - Incrementa `iVar3 += iVar2 + 8`.
   - Define `param_2[0x18] = param_1` (proprietário, inferência).
   - Avança `param_2 = param_2[0x19]`.
7. Chama `FUN_100cea36` sobre o mesmo objeto global; provável unlock/end (inferência).
8. Retorna `1`.

## Globais e estruturas (offsets)

### Global
- `PTR_DAT_1011b8c4`: ponteiro global para estrutura de contexto.
  - `+0x30`: ponteiro para subestrutura.
    - `+0x30`: objeto passado para `FUN_100cea24` e `FUN_100cea36` (provável dispositivo/contexto gráfico; inferência).

### `param_1` (container/entidade, inferência)
- `+0x20` (`param_1 + 0x20`): endereço usado como nó sentinela/cabeça da lista (inferência).
- `+0x24` (`param_1 + 0x24`): ponteiro atualizado para o nó inserido; usado como elo anterior na inserção (inferência).

### `param_2` (nó/superfície, inferência)
Campos em unidades de `int` (offset em bytes = índice × 4):
- `[0]` / `0x00`: ponteiro anterior (`prev`).
- `[1]` / `0x04`: ponteiro próximo (`next`).
- `[0xd]` / `0x34`: contador/índice `uint` usado para comparação e reset.
- `[0xf]` / `0x3c`: flags; bit `0x20` controla se a inserção na lista de `param_1` é feita.
- `[0x18]` / `0x60`: proprietário (`param_1`).
- `[0x19]` / `0x64`: próximo nó da lista de superfícies.
- `[0x20]` / `0x80`: valor copiado de `param_2[0xd]` antes do reset.
- `[0x21]` / `0x84`: zerado.
- `[0x24]` / `0x90`: definido como `1`.
- `[0x26]` / `0x98`: base de vértices (`iVar3`).
- `[0x29]` / `0xa4`: zerado.
- `[0x2a]` / `0xa8`: zerado.
- `[0x2d]` / `0xb4`: zerado.

### `param_3` (descritor de malha/buffer, inferência)
- `+0x104` / `260`: base inicial de vértices (`iVar3`).
- `+0x10c` / `268`: stride (`iVar2`).
- `+0x110` / `272`: valor A usado no limite.
- `+0x114` / `276`: valor B usado no limite.
- `+0x124` / `292`: flags; bit `0x10` dobra o stride.

## Chamadas importantes
- `FUN_100cea24(...)`: provável lock/início de seção crítica ou begin de renderização (inferência).
- `FUN_100cea36(...)`: provável unlock/fim da seção correspondente (inferência).

## Pseudocódigo limpo
```c
int FUN_100cfefb(Container *ent, Surface *surf, MeshDesc *mesh)
{
    Lock(gfxContext);

    int stride = mesh->stride_10c;
    if (mesh->flags_124 & 0x10) {
        stride <<= 1;
    }

    int vertexBase = mesh->base_104;

    while (surf != NULL) {
        surf->vertexBase_98 = vertexBase;

        uint *counter = &surf->counter_34;
        if ((uint)(mesh->valueA_110 + mesh->valueB_114) <= *counter) {
            *counter = 0;
        }

        surf->field_80 = *counter;
        surf->field_84 = 0;
        surf->field_90 = 1;
        *counter = 0;

        surf->field_a4 = 0;
        surf->field_a8 = 0;
        surf->field_b4 = 0;

        if (!(surf->flags_3c & 0x20)) {
            // remove da lista atual
            surf->next->prev = surf->prev;
            surf->prev->next = surf->next;

            // isola temporariamente
            surf->prev = surf;
            surf->next = surf;

            // insere na lista de ent
            surf->next = ent->tailOrNext_24;
            surf->prev = (Surface *)(ent + 0x20);
            ent->tailOrNext_24 = surf;
            surf->next->prev = surf;
        }

        vertexBase += stride + 8;
        surf->owner_60 = ent;
        surf = surf->nextSurface_64;
    }

    Unlock(gfxContext);
    return 1;
}
```