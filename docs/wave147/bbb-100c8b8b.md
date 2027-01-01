# Relatório de Análise: `FUN_100c8b8b`

## 1. Nome Provável
`CreateEntityNode` ou `AllocEntityWrapper` (inferência)  
*Função fábrica que aloca e inicializa uma estrutura de 28 bytes (0x1C), associando-a a um objeto gerenciado (provavelmente uma entidade/objeto de jogo) via tabela de funções virtuais.*

---

## 2. Parâmetros
| Reg/Stack | Tipo Original | Nome Sugerido | Significado (inferência) |
|-----------|---------------|---------------|--------------------------|
| `param_1` | `undefined1` (char/byte) | `typeFlags` / `entityType` | Byte de tipo ou flags da entidade (offset +0x10). |
| `param_2` | `undefined1` (char/byte) | `subType` / `state` | Byte de subtipo/estado inicial (offset +0x11). |
| `param_3` | `undefined4` (int/ptr) | `userData1` / `ptrA` | Ponteiro ou inteiro genérico (offset +0x14). |
| `param_4` | `undefined4` (int/ptr) | `userData2` / `ptrB` | Ponteiro ou inteiro genérico (offset +0x18). |
| `param_5` | `int` (ptr) | `pManager` / `pContext` | Ponteiro para estrutura gerenciadora que contém alocador e userdata. |

---

## 3. Passo a Passo
1. **Obtém alocador**  
   Lê `param_5 + 0x20` → ponteiro para função de alocação (`allocFunc`).
2. **Obtém userdata do gerenciador**  
   Lê `param_5 + 0x28` → `allocUserData` passado como primeiro argumento ao alocador.
3. **Chama alocador**  
   `allocFunc(allocUserData, 1, 0x1C)` → aloca **1 bloco de 28 bytes**.  
   Retorna ponteiro `puVar1` (ou `NULL` se falhar).
4. **Inicializa estrutura (se alocação ok)**  
   - `offset 0x00` (`puVar1[0]`) = 0 (ponteiro/handle nulo).  
   - `offset 0x10` (`puVar1+4` byte) = `param_1`.  
   - `offset 0x11` (`puVar1+4` +1 byte) = `param_2`.  
   - `offset 0x14` (`puVar1[5]`) = `param_3`.  
   - `offset 0x18` (`puVar1[6]`) = `param_4`.  
   - *Demais bytes (0x04–0x0F, 0x12–0x13) ficam com lixo/zero do alocador.*
5. **Retorna** (implícito: ponteiro em `EAX`/`puVar1` ou `NULL`).

---

## 4. Globais / Estruturas (Offsets)
> Offsets extraídos **exclusivamente** do código mostrado.

### Estrutura do Gerenciador (`param_5` → `Manager*`)
| Offset | Tamanho | Descrição |
|--------|---------|-----------|
| `+0x20` | 4 bytes | Ponteiro para função alocadora: `void* (*alloc)(void* userData, int count, int size)` |
| `+0x28` | 4 bytes | `void* allocUserData` — contexto passado ao alocador |

### Estrutura Alocada (retorno, 28 bytes = 0x1C)
| Offset | Tamanho | Campo (inferência) | Origem |
|--------|---------|---------------------|--------|
| `0x00` | 4 bytes | `pNext` / `handle` / `vptr` (zerado) | `*puVar1 = 0` |
| `0x04` | 12 bytes | *(não inicializado)* | — |
| `0x10` | 1 byte  | `type` / `flags` | `param_1` |
| `0x11` | 1 byte  | `subType` / `state` | `param_2` |
| `0x12` | 2 bytes | *(padding / não inicializado)* | — |
| `0x14` | 4 bytes | `dataPtr1` / `userData1` | `param_3` |
| `0x18` | 4 bytes | `dataPtr2` / `userData2` | `param_4` |
| **Total** | **28 (0x1C)** | | |

---

## 5. Chamadas Importantes
| Endereço / Expressão | Convenção | Descrição |
|----------------------|-----------|-----------|
| `(**(code **)(param_5 + 0x20))(...)` | `cdecl` (inferência) | Alocador dinâmico do motor (Blitz3D costuma usar `BBAlloc`/`malloc` wrapper). Recebe `(userData, 1, 0x1C)`. |

---

## 6. Pseudocódigo Limpo (C99)

```c
/* Estrutura opaca do gerenciador (inferência) */
typedef struct Manager Manager;

/* Estrutura do nó/entidade alocada (28 bytes) */
typedef struct EntityNode {
    void*       pNextOrHandle;   /* +0x00 - zerado na criação */
    char        _pad_04[12];     /* +0x04 - não inicializado */
    uint8_t     type;            /* +0x10 - param_1 */
    uint8_t     subType;         /* +0x11 - param_2 */
    uint16_t    _pad_12;         /* +0x12 - padding */
    void*       userData1;       /* +0x14 - param_3 */
    void*       userData2;       /* +0x18 - param_4 */
} EntityNode;                    /* sizeof = 0x1C */

/* Protótipo do alocador do gerenciador */
typedef void* (*AllocFunc)(void* userData, int count, int size);

/* Função original: FUN_100c8b8b */
EntityNode* CreateEntityNode(Manager* mgr,
                             uint8_t type,        /* param_1 */
                             uint8_t subType,     /* param_2 */
                             void*   userData1,   /* param_3 */
                             void*   userData2)   /* param_4 */
{
    /* Obtém função de alocação e seu userdata a partir do gerenciador */
    AllocFunc allocFunc = *(AllocFunc*)((char*)mgr + 0x20);
    void*     allocUD   = *(void**)((char*)mgr + 0x28);

    /* Aloca 1 bloco de 0x1C bytes */
    EntityNode* node = (EntityNode*)allocFunc(allocUD, 1, 0x1C);
    if (!node) return NULL;

    /* Inicialização mínima */
    node->pNextOrHandle = NULL;
    node->type          = type;
    node->subType       = subType;
    node->userData1     = userData1;
    node->userData2     = userData2;

    return node;
}
```

---

## 7. Observações Finais
- A função **não zera** a estrutura inteira — apenas o primeiro DWORD e os campos explícitos.  
- O alocador é **indireto** (tabela de funções no gerenciador), típico de *Blitz3D* para permitir *custom memory managers*.  
- Tamanho fixo **28 bytes** sugere nó de lista ligada ou wrapper leve de entidade.  
- Convenção de chamada: **`cdecl`** (limpeza de stack pelo chamador), compatível com BB3D.