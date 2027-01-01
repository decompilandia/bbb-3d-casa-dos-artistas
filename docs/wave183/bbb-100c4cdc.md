## Relatório de Análise: `FUN_100c4cdc`

### 1. Nome Provável
**`Entity_AddChildOrLink`** / **`AttachEntityToParent`** (inferência)
*Baseado na verificação de flags (`0x200`), escrita de offset `0x3C` (comum para ponteiro de pai/filho em engines Blitz3D) e chamada de rotina de manipulação de lista/vetor.*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `parentEntity` | Ponteiro para a entidade **pai** (deve ser válida e não ter flag `0x200` setada). |
| `param_2` | `int` (ptr) | `childEntity` | Ponteiro para a entidade **filha** a ser anexada. |
| `param_3` | `undefined4` | `arg3` | Valor passado para `FUN_10076400` (provavelmente índice, flag de transformação ou ponteiro auxiliar). |

---

### 3. Passo a Passo
1.  **Validação de Entrada**: Verifica se `parentEntity` e `childEntity` não são nulos.
2.  **Verificação de Flag Pai**: Checa se o bit `0x200` **não** está setado em `parentEntity + 0x68`.
    *   *Interpretação*: O pai só aceita anexar filhos se *ele próprio* não estiver em um estado específico (ex: já anexado a outro, marcado para deleção, ou flag "isChild").
3.  **Operação de Anexo (Chamada Interna)**: Chama `FUN_10076400(childEntity + 0x3C, arg3, 8)`.
    *   Escrita no offset `0x3C` da entidade filha (provavelmente ponteiro para `parent` ou entrada na lista de filhos do pai).
    *   O valor `8` sugere tamanho de estrutura (2 ponteiros) ou contagem de elementos.
4.  **Marcação de Estado Filho**: Seta o bit `0x200` em `childEntity + 0x8` (campo de flags da entidade filha).
    *   Indica que a entidade filha agora possui um pai / está anexada.
5.  **Retorno**: `void`.

---

### 4. Globais / Estruturas (Offsets Inferidos)

#### Estrutura `Entity` (Base: `param_1` ou `param_2`)
| Offset | Tamanho | Tipo Provável | Descrição | Contexto |
| :--- | :--- | :--- | :--- | :--- |
| `+0x08` | 4 bytes | `uint32_t` | **`flags`** | Bit `0x200` = "HasParent" / "IsAttached". Seteado no filho. |
| `+0x3C` | 4 bytes | `void*` / `int` | **`parentLink`** / `parentPtr` | Alvo da escrita via `FUN_10076400`. Provavelmente ponteiro para o pai ou nó de lista. |
| `+0x68` | 4 bytes | `uint32_t` | **`flags2`** / `stateFlags` | Bit `0x200` verificado no pai. Impede anexar se setado. |

#### Constantes
| Valor | Significado Provável |
| :--- | :--- |
| `0x200` | Flag **`ENTITY_HAS_PARENT`** ou **`ENTITY_ATTACHED`** (Bit 9). |
| `8` | Tamanho de bloco copiado/escrito por `FUN_10076400` (ex: 2x `uint32_t` ou `Vec2`/`Vec3` parcial). |

---

### 5. Chamadas Importantes
| Endereço | Nome Provisório | Assinatura Inferida | Função Provável |
| :--- | :--- | :--- | :--- |
| `FUN_10076400` | `List_AddNode` / `Mem_Copy` / `Transform_UpdateLink` | `void (void* dst, void* src, int size)` | **Manipulação de lista encadeada** (adiciona filho à lista do pai) **OU** **Cópia de memória** (atualiza ponteiro pai + matriz relativa). O 3º arg `8` sugere `memcpy` de 8 bytes (2 ponteiros ou 1 ponteiro + 1 int). |

---

### 6. Pseudocódigo Limpo

```c
// Definições de Flags (inferência)
#define ENTITY_FLAG_HAS_PARENT  0x200  // Bit 9

// Estrutura simplificada da Entidade (inferência)
typedef struct Entity {
    // ... campos 0x00 - 0x07
    uint32_t flags;           // +0x08
    // ... campos 0x0C - 0x3B
    void*    parentLink;      // +0x3C (Ponteiro para pai ou nó da lista de filhos)
    // ... campos 0x40 - 0x67
    uint32_t stateFlags;      // +0x68
    // ...
} Entity;

/**
 * Anexa 'child' a 'parent' se 'parent' não estiver já anexado a outro (flag 0x200 em +0x68).
 * Atualiza link do filho (+0x3C) e seta flag 'HasParent' no filho (+0x08).
 *
 * @param parent   Entidade pai (não pode ter flag 0x200 em +0x68).
 * @param child    Entidade filha a ser anexada.
 * @param linkData Dado auxiliar (índice, matriz relativa ou ponteiro) passado para rotina de link.
 */
void Entity_AttachChild(Entity* parent, Entity* child, void* linkData)
{
    // 1. Validação básica de ponteiros
    if (parent == NULL || child == NULL) {
        return;
    }

    // 2. Regra de negócio: Pai não pode ter flag 0x200 setada em +0x68
    //    (ex: Pai não pode ser filho de outro ao mesmo tempo, ou está marcado para remoção)
    if ((parent->stateFlags & ENTITY_FLAG_HAS_PARENT) != 0) {
        return;
    }

    // 3. Estabelece o link interno na estrutura do filho (offset +0x3C)
    //    FUN_10076400(dst: &child->parentLink, src: linkData, size: 8)
    //    Provavelmente copia 8 bytes (ex: ponteiro pai + índice, ou matriz 2x4 bytes).
    LinkInternal_Update(&child->parentLink, linkData, 8);

    // 4. Marca filho como "anexado/possui pai"
    child->flags |= ENTITY_FLAG_HAS_PARENT;
}
```

---

### 7. Observações Finais
*   **Lógica de Hierarquia**: A função implementa uma verificação "top-down": só anexa se o pai for "raiz" (não tem pai próprio, flag `0x200` limpa em `+0x68`).
*   **Assimetria de Flags**: O pai é verificado em `+0x68`, o filho é marcado em `+0x08`. São campos de flags distintos.
*   **`FUN_10076400`**: Crítica para entender o que é escrito em `+0x3C`. Se for `memcpy`, `param_3` aponta para uma struct de 8 bytes (ex: `ParentLinkInfo { Entity* parent; int index; }`). Se for lista, insere nó.