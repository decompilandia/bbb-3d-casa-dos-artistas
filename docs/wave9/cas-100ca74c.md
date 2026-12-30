# Relatório de tradução – `FUN_100ca74c`

## Nome provável
**Criação de objeto visual/entidade** — provavelmente equivalente interno a algo como `CreateSprite`/`CreateEntity` (inferência). A função aloca um objeto do pool `DAT_1015b740`, associa uma entidade do pool `PTR_DAT_1011b8c4 + 0xaa8`, insere nas listas de `param_1` e `param_2`, inicializa campos e retorna o novo objeto.

## Assinatura inferida
```c
Objeto* CriarObjetoVisual(ContainerPai* param_1, DonoLista* param_2);
```
Retorno: ponteiro para o objeto criado, ou `NULL` se a alocação falhar.

## Parâmetros
- **`param_1`**: container/pai que possui uma lista de filhos com sentinelas nos offsets `+0x20` e `+0x24` (inferência).
- **`param_2`**: dono de uma lista circular com sentinela em `+0x10` (inferência).

## Passo a passo
1. Chama `FUN_100c4716(...)` para obter um handle de alocação.
2. Se o handle for válido, extrai o índice em `handle + 0x10`.
3. Rejeita índices negativos.
4. Calcula:
   - `objeto = DAT_1015b740 + índice * 0x9c`
   - `entidade = (PTR_DAT_1011b8c4 + 0xaa8) + índice * 0x1dc`
5. Insere `objeto` na lista circular de `param_2`, cuja sentinela está em `param_2 + 0x10`.
6. Insere `entidade` na lista de filhos de `param_1`, usando as sentinelas em `param_1 + 0x20` e `param_1 + 0x24`.
7. Chama `FUN_100c558b(entidade + 0x10, 1)` para inicializar/configurar a entidade.
8. Ajusta ponteiros internos da entidade, incluindo flags em `entidade + 0x3c |= 0x20`.
9. Preenche os campos do objeto com valores padrão.
10. Armazena o índice em `objeto + 0x18`.
11. Retorna `objeto`.

## Globais e estruturas

### Globais
- `PTR_DAT_1011b8c4`: ponteiro base global.
  - `+0xaa8`: vetor de entidades, stride `0x1dc`.
  - `+0xac8`: argumento usado pelo alocador.
- `DAT_1015b740`: vetor de objetos, stride `0x9c`.

### Estrutura do objeto (`DAT_1015b740`, stride `0x9c`)
| Offset | Tipo/Valor inicial | Observação |
|---|---:|---|
| `+0x00` | ponteiro | próximo elemento na lista de `param_2` (inferência) |
| `+0x04` | ponteiro | endereço da sentinela/lista de `param_2` (inferência) |
| `+0x10` | ponteiro | entidade associada |
| `+0x18` | `int` | índice alocado |
| `+0x1f` | `byte` | `0` |
| `+0x40` | `int` | `0` |
| `+0x44` | `int` | `0` |
| `+0x48` | `int` | `0x400000` |
| `+0x4c` | `int` | `0x40` |
| `+0x50` | `int` | `0` |
| `+0x54` | `byte` | `0` |
| `+0x58` | `int` | `0` |
| `+0x5c` | `int` | `0` |
| `+0x60` | `int` | `0x800000` |
| `+0x64` | `int` | `0x80` |
| `+0x68` | `int` | `0` |
| `+0x6c` | `byte` | `0` |
| `+0x70` | `int` | `0` |
| `+0x74` | `int` | `0` |
| `+0x78` | `int` | `0` |
| `+0x7c` | `int` | `0` |
| `+0x80` | `int` | `0` |
| `+0x84` | `byte` | `0` |
| `+0x88` | `int` | `0x400` |

### Estrutura da entidade (`PTR_DAT_1011b8c4 + 0xaa8`, stride `0x1dc`)
- `+0x10`: usado como argumento para `FUN_100c558b(..., 1)`.
- `+0x3c`: flags; recebe `|= 0x20`.

### Container pai (`param_1`)
- `+0x20`: sentinela/início da lista de filhos (inferência).
- `+0x24`: sentinela/fim da lista de filhos (inferência).

## Chamadas importantes
- `FUN_100c4716(0xffffffff, PTR_DAT_1011b8c4 + 0xac8, 0, 0xff, 0xffffffff, 1)`: alocador de índice/slot.
- `FUN_100c558b(*(entidade + 0x10), 1)`: inicializa ou ativa a entidade associada.

## Pseudocódigo limpo
```c
Objeto* CriarObjetoVisual(ContainerPai* pai, DonoLista* donoLista)
{
    Handle* h = FUN_100c4716(-1, PTR_DAT_1011b8c4 + 0xac8, 0, 0xff, -1, 1);
    if (!h)
        return NULL;

    int indice = h->campo_0x10;
    if (indice < 0)
        return NULL;

    Objeto* obj = (Objeto*)(DAT_1015b740 + indice * 0x9c);
    Entidade* ent = (Entidade*)((PTR_DAT_1011b8c4 + 0xaa8) + indice * 0x1dc);

    // Inserção na lista circular de donoLista (sentinela em donoLista + 0x10)
    int* cabeca = (int*)(donoLista + 0x10);
    int antigoPrimeiro = *cabeca;
    obj->lista_next = antigoPrimeiro;
    obj->lista_owner = cabeca;          // endereço da sentinela/lista
    if (antigoPrimeiro)
        antigoPrimeiro->lista_prev = obj;
    *cabeca = (int)obj;

    // Inserção na lista de filhos de pai (sentinelas em pai + 0x20 / + 0x24)
    // Operações equivalentes à manipulação de lista encadeada do decompilado.
    ent->campo_0x00 = pai + 0x20;
    (pai + 0x20)->campo_0x04 = ent;
    ent->campo_0x04 = pai + 0x24;
    (pai + 0x24)->campo_0x00 = ent;

    // Inicialização da entidade
    FUN_100c558b(ent->campo_0x10, 1);

    // Ajustes internos de ponteiros da entidade (preservados do decompilado)
    ent->campo_0x00_interno = ent->campo_0x04_interno;
    ent->campo_0x04_interno = ent->campo_0x00_interno;
    ent->campo_0x00_interno = ent->campo_0x04_interno;
    ent->campo_0x04 = pai + 0x24;
    ent->campo_0x00 = pai + 0x20;
    (pai + 0x20)->campo_0x04 = ent;
    (pai + 0x24)->campo_0x00 = ent;
    ent->flags |= 0x20;

    // Inicialização do objeto
    obj->entidade = ent;
    obj->indice = indice;
    obj->byte_0x1f = 0;
    obj->campo_0x40 = 0;
    obj->campo_0x44 = 0;
    obj->campo_0x48 = 0x400000;
    obj->campo_0x4c = 0x40;
    obj->campo_0x50 = 0;
    obj->byte_0x54 = 0;
    obj->campo_0x58 = 0;
    obj->campo_0x5c = 0;
    obj->campo_0x60 = 0x800000;
    obj->campo_0x64 = 0x80;
    obj->campo_0x68 = 0;
    obj->byte_0x6c = 0;
    obj->campo_0x70 = 0;
    obj->campo_0x74 = 0;
    obj->campo_0x78 = 0;
    obj->campo_0x7c = 0;
    obj->campo_0x80 = 0;
    obj->byte_0x84 = 0;
    obj->campo_0x88 = 0x400;

    return obj;
}
```

> Observação: os nomes de campos, listas e papéis exatos de `param_1`/`param_2` são inferências, pois o decompilado não fornece símbolos/nomes originais. As operações de ponteiros foram preservadas o máximo possível.