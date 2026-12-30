# Relatório de tradução – `FUN_1008cfcd`

## Nome provável
**`CreateSurface`** (criação de superfície), provavelmente correspondente a uma rotina interna do motor 3D (Blitz3D/BBB3D).  
**Inferência:** a função aloca uma superfície, liga-a à lista de superfícies de uma malha (`param_1`) e registra-a na lista de superfícies associadas a um pincel (`param_2`).

---

## Assinatura inferida

```c
SurfaceHandle *CreateSurface(Mesh *mesh, Brush *brush);
```

- **`mesh` (`param_1`)**: objeto que contém uma lista circular de superfícies.  
- **`brush` (`param_2`)**: pincel/brush associado; contém uma lista de superfícies que o usam.  
- **Retorno**: ponteiro para `SurfaceHandle` recém-criado, ou `NULL` em caso de falha.

---

## Visão geral do fluxo

1. Tenta alocar um slot de handle chamando `FUN_100898a6`.
2. Se a alocação falhar, retorna `NULL`.
3. Calcula o endereço do handle no array global de handles.
4. Liga o handle à lista de superfícies do brush (`param_2`) usando encadeamento com ponteiro para o campo anterior (`pprev`).
5. Obtém o bloco de dados da superfície a partir do array global de dados.
6. Inicializa uma estrutura auxiliar do bloco de dados.
7. Remove o bloco de dados de uma lista anterior, se já estivesse encadeado.
8. Insere o bloco de dados na lista circular de superfícies da malha (`param_1`).
9. Inicializa campos do handle com valores padrão.
10. Retorna o handle.

---

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_100898a6(0xffffffff, PTR_DAT_100e885c + 0xab4, 0, 0xff, 0xffffffff, 0)` | Aloca/obtém um slot de handle no pool global. Retorna um objeto cujo campo `+8` contém o índice alocado. |
| `FUN_1008a3fe(*(data + 8), 1)` | Inicializa/limpa a estrutura auxiliar apontada por `SurfaceData.aux`. |

---

## Globais e estruturas inferidas

### Global de engine

```c
g_engine = PTR_DAT_100e885c;
```

Campos relevantes:

| Offset | Nome inferido | Uso |
|---:|---|---|
| `+0x0A9C` | `surfaceDataArray` | Base do array de blocos de dados de superfície, stride `0x1A0`. |
| `+0x0AB4` | `handlePool` | Pool usado por `FUN_100898a6`. |

### Array global de handles

```c
g_surfaceHandles = &DAT_101216c0; // stride 0x94
```

### `SurfaceHandle` (tamanho `0x94`)

| Offset | Campo inferido | Observação |
|---:|---|---|
| `+0x00` | `next` | Próximo handle na lista do brush. |
| `+0x04` | `pprev` | Ponteiro para o campo que aponta para este handle (estilo `pprev`). |
| `+0x08` | `data` | Ponteiro para `SurfaceData`. |
| `+0x10` | `poolIndex` | Índice retornado pelo alocador. |
| `+0x17` | `flag` | Inicializado com `0`. |
| `+0x38` | `field_38` | Inicializado com `0`. |
| `+0x3C` | `field_3C` | Inicializado com `0`. |
| `+0x40` | `field_40` | Inicializado com `0x00400000`. |
| `+0x44` | `field_44` | Inicializado com `0x40`. |
| `+0x48` | `field_48` | Inicializado com `0`. |
| `+0x4C` | `field_4C` | Byte, inicializado com `0`. |
| `+0x50` | `field_50` | Inicializado com `0`. |
| `+0x54` | `field_54` | Inicializado com `0`. |
| `+0x58` | `field_58` | Inicializado com `0x00800000`. |
| `+0x5C` | `field_5C` | Inicializado com `0x80`. |
| `+0x60` | `field_60` | Inicializado com `0`. |
| `+0x64` | `field_64` | Byte, inicializado com `0`. |
| `+0x68` | `field_68` | Inicializado com `0`. |
| `+0x6C` | `field_6C` | Inicializado com `0`. |
| `+0x70` | `field_70` | Inicializado com `0`. |
| `+0x74` | `field_74` | Inicializado com `0`. |
| `+0x78` | `field_78` | Inicializado com `0`. |
| `+0