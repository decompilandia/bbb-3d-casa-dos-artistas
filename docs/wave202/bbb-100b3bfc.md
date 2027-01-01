## Relatório de Análise: `FUN_100b3bfc`

### 1. Assinatura e Nome Provável
*   **Endereço:** `0x100b3bfc`
*   **Nome Provável:** `GetObjectFirstChildPtr` / `GetEntityChildHead` (inferência)
*   **Assinatura:** `int __cdecl FUN_100b3bfc(void *param_1)`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, argumentos na pilha, `eax` retorno).

### 2. Parâmetros
| Reg/Pilha | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `param_1` | `void *` / `Entity *` | Ponteiro para uma estrutura de entidade/objeto (provavelmente `BBEntity` ou similar). O código lida com o primeiro DWORD (`*param_1`). |

### 3. Variáveis Locais e Pilha
| Offset (EBP) | Nome (Ghidra) | Tamanho | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x14` | `local_14` | 8 bytes | `int[2]` / `struct ListNode *` | Buffer de saída para `FUN_100b3c95`. `local_14[0]` recebe o ponteiro do nó/filho. |
| `-0xc` | `local_c` | 4 bytes | `void *` / `DWORD` | Cópia do primeiro campo de `param_1` (provavelmente ponteiro para lista de filhos ou cabeça da lista). |
| `-0x8` | `local_8` | 4 bytes | `int` / `DWORD` | Inicializado com 0; passado como segundo argumento para `FUN_100b3c95` (provavelmente flag/índice ou ponteiro de saída secundário). |

### 4. Passo a Passo (Lógica da Função)
1.  **Inicialização:** Zera `local_8`.
2.  **Extração de Campo:** Lê o primeiro DWORD (offset `0x0`) do objeto passado em `param_1` e armazena em `local_c`.
    *   *Inferência:* Em estruturas típicas de engine Blitz3D (`BBEntity`), o offset `0x0` costuma ser o ponteiro para a **cabeça da lista de filhos** (`firstChild` ou `childListHead`) ou o próprio nó da entidade na lista do pai.
3.  **Chamada Interna:** Chama `FUN_100b3c95(&local_14, &local_c)`.
    *   Passa o endereço do buffer local (`local_14`) e o endereço do campo extraído (`local_c`).
    *   `local_8` (zerado) provavelmente é passado implicitamente via registrador ou pilha como terceiro argumento (convenção `fastcall`/`thiscall` provável para `FUN_100b3c95` dado o uso de `ecx`/`edx` não visível aqui, mas a assinatura Ghidra mostra 2 args). *Correção:* A assinatura Ghidra mostra `FUN_100b3c95(local_14, &local_c)`. `local_8` não é passado explicitamente nos args visíveis, mas existe na pilha.
4.  **Cálculo de Retorno:** Retorna `local_14[0] + 0x10`.
    *   *Inferência:* `local_14[0]` contém um ponteiro base (provavelmente para um nó de lista `ListNode` ou estrutura `BBEntity`). O offset `+0x10` sugere ajuste para pular o cabeçalho do nó da lista ligada (prev/next pointers = 8 bytes + possíveis flags/refs = 8 bytes) e acessar o **ponteiro para a Entidade Filha (`BBEntity *`)** ou o início dos dados da entidade.

### 5. Globais, Estruturas e Offsets (Inferidos do Contexto Blitz3D)
| Estrutura | Offset | Campo Provável | Notas |
| :--- | :--- | :--- | :--- |
| `Entity` / `BBEntity` (param_1) | `+0x0` | `firstChild` / `childListHead` | Ponteiro lido para `local_c`. |
| `ListNode` / `TListNode` (retorno `local_14[0]`) | `+0x0` | `next` | Ponteiro para próximo nó. |
| | `+0x4` | `prev` | Ponteiro para nó anterior. |
| | `+0x8` | `data` / `entityPtr` | **Alvo do retorno (`+0x10` implica header de 16 bytes).** |
| | `+0xC` | `flags` / `refCount` | Comum em listas duplamente ligadas gerenciadas. |
| **Ajuste Final** | `+0x10` | **Início do Objeto Filho** | O retorno aponta para a estrutura da entidade filha, não para o nó da lista. |

### 6. Chamadas Importantes
| Endereço | Função | Convenção Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100b3c95` | `FUN_100b3c95` | `__cdecl` / `__fastcall` | **Função de acesso à lista.** Provavelmente `List_GetHead` ou `List_FindFirst`. Recebe buffer de saída e ponteiro para cabeça da lista. Retorna o primeiro nó válido em `local_14[0]`. |

### 7. Pseudocódigo Limpo (Estilo C)

```c
// Inferência: Estrutura típica de nó de lista duplamente ligada Blitz3D (16 bytes header)
typedef struct ListNode {
    struct ListNode *next;   // +0x0
    struct ListNode *prev;   // +0x4
    void *data;              // +0x8 (Ponteiro para BBEntity)
    int flags;               // +0xC
    // Dados da entidade começam em +0x10 se 'data' for inline, 
    // mas aqui o retorno é node + 0x10, sugerindo que o nó EMBUTA a entidade 
    // ou que 'data' está em +0x10.
} ListNode;

// Inferência: Estrutura da Entidade (BBEntity)
typedef struct Entity {
    ListNode *childListHead; // +0x0 (Campo lido em param_1)
    // ... outros campos (pai, mesh, pos, etc)
} Entity;

/**
 * Obtém o ponteiro para o primeiro filho de uma entidade.
 * 
 * @param entity Ponteiro para a estrutura da entidade pai.
 * @return Ponteiro para a estrutura do primeiro filho (Entity*) ou NULL/offset se lista vazia.
 */
Entity* GetFirstChild(Entity *entity)
{
    ListNode *listHead = entity->childListHead; // Offset 0x0
    ListNode *foundNode = NULL;
    int unusedFlag = 0; // local_8

    // Chama rotina interna de lista para pegar o primeiro nó válido
    // Assinatura real pode ser: List_GetFirst(ListNode **outNode, ListNode **headPtr, int flags)
    FUN_100b3c95(&foundNode, &listHead /*, unusedFlag */);

    if (foundNode == NULL) {
        return NULL; // Ou retorna 0x10 se a função não checa nulo (perigoso)
    }

    // Ajuste de ponteiro: Pula header do nó da lista (16 bytes) para chegar na Entity embutida
    // Comum em Blitz3D: O nó da lista É a entidade (herança via composição no início da struct).
    return (Entity*)((char*)foundNode + 0x10);
}
```

### 8. Observações Finais
*   A função é um **wrapper** simples para acesso ao primeiro filho na hierarquia de cena.
*   O offset `+0x10` no retorno é a "assinatura" da engine Blitz3D: as entidades são alocadas com um cabeçalho de nó de lista (`TListNode` = 16 bytes) precedendo os dados da `TEntity`.
*   `FUN_100b3c95` encapsula a lógica de travamento/verificação de lista vazia/iteração.
*   **Risco:** Se `FUN_100b3c95` retornar `NULL` (lista vazia), a função retorna `0x10` (ponteiro inválido). O chamador deve verificar se `entity->childListHead` é válido antes de chamar, ou a engine garante que nunca é chamado em lista vazia.