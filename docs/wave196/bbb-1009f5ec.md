# Relatório de Análise: `FUN_1009f5ec`

## 1. Informações Gerais
*   **Endereço:** `0x1009F5EC`
*   **Assinatura:** `int * FUN_1009f5ec(int param_1, int *param_2)`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), argumentos em pilha/registradores (`param_1` = valor buscado, `param_2` = ponteiro para cabeça da lista).
*   **Nome Provável:** `List_FindById` / `Entity_FindByHandle` / `BB_FindNode` (inferência baseada no padrão de busca em lista ligada comparando o primeiro campo).

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo | Significado Provável |
| :--- | :--- | :--- | :--- |
| `param_1` | `search_value` | `int` | Valor alvo da busca (ex: Handle ID, Unique ID, Type ID). |
| `param_2` | `head_node` | `int *` | Ponteiro para o primeiro nó da lista ligada (cabeça). |

## 3. Estruturas e Offsets (Inferidos do Código)
O código trata `param_2` como um ponteiro para uma estrutura (`struct Node *`). Acesso a offsets específicos revela o layout:

| Offset (Hex) | Offset (Dec) | Uso no Código | Significado Provável |
| :--- | :--- | :--- | :--- |
| `+0x00` | `0` | `*param_2` (comparação com `param_1`) | **Campo Chave / ID / Handle** (Primeiro membro da struct). |
| `+0x298` | `664` | `param_2[0xA6]` (próximo nó) | **Ponteiro `next`** para o próximo elemento da lista. |

> **Nota sobre Layout (inferência):** O offset `0x298` (664 bytes) para o ponteiro `next` é extremamente grande para um nó de lista genérico. Isso sugere fortemente que a estrutura é um **Objeto de Entidade/Jogo Completo** (ex: `TEntity`, `TMesh`, `TBrush` no Blitz3D) onde o ponteiro `next` da lista global de entidades está localizado no final da estrutura, ou que se trata de uma lista intrusiva específica (`TListNode`) embarcada no final de um objeto grande.

**Definição da Estrutura Inferida:**
```c
struct GameEntity_or_Node { // Tamanho mínimo: 0x29C bytes (668 bytes)
    int     key_id;         // +0x000: Valor comparado (Handle/ID)
    char    padding[0x294]; // +0x004 a +0x297: Dados do objeto (matrizes, mesh, física, etc.)
    struct GameEntity_or_Node *next; // +0x298: Próximo na lista (offset 0xA6 * 4)
};
```

## 4. Passo a Passo (Lógica do Algoritmo)
1.  **Entrada:** Recebe `search_value` (int) e `current_node` (ponteiro para cabeça da lista).
2.  **Loop Infinito:** Inicia travessia (`while(true)`).
3.  **Verificação de Fim de Lista:** Se `current_node == NULL`, retorna `NULL` (não encontrado).
4.  **Comparação de Chave:** Dereferencia `current_node` (lê `current_node->key_id` no offset `+0x0`) e compara com `search_value`.
5.  **Sucesso:** Se iguais, **sai do loop** e retorna o ponteiro `current_node` (ponteiro para o objeto completo).
6.  **Avanço:** Se diferentes, carrega `current_node = current_node->next` (lê offset `+0x298` / índice `0xA6`).
7.  **Repete:** Volta ao passo 3.

## 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`)** observada no snippet.
*   Acesso direto à memória (loads/stores).
*   Dependência crítica: **Layout da estrutura do nó** (offset `0x298` para `next` deve ser válido).

## 6. Pseudocódigo Limpo (Estilo C)

```c
/**
 * Busca um nó em uma lista ligada intrusiva comparando o campo ID (offset 0x0).
 * A lista é terminada por NULL no ponteiro 'next' (offset 0x298).
 *
 * @param target_id   Valor inteiro a ser buscado (ex: Handle da entidade).
 * @param head        Ponteiro para o primeiro nó da lista (cabeça).
 * @return            Ponteiro para o nó encontrado (estrutura completa) ou NULL.
 */
GameEntity *List_FindNodeById(int target_id, GameEntity *head)
{
    GameEntity *current = head;

    // Percorre a lista até o fim (current == NULL)
    while (current != NULL)
    {
        // Offset +0x0: Campo 'key_id' ou 'handle'
        if (current->key_id == target_id)
        {
            return current; // Encontrado: retorna ponteiro para a struct inteira
        }

        // Offset +0x298 (índice 0xA6): Ponteiro 'next'
        current = current->next;
    }

    return NULL; // Não encontrado
}
```

## 7. Observações Finais & Contexto Blitz3D (Inferência)
*   **Padrão Blitz3D:** O motor Blitz3D gerencia entidades (meshes, pivôs, câmeras, luzes) em listas ligadas globais. Cada tipo de entidade tem uma lista (`meshes_list`, `entities_list`, etc.).
*   **Handle/ID:** No Blitz3D, `param_1` geralmente corresponde a um **Handle** (inteiro único atribuído na criação) ou **Type ID**. O primeiro `int` de qualquer objeto Blitz3D (`TObject`/`TEntity`) costuma ser seu identificador único ou ponteiro para vtable/typeinfo, mas a comparação direta com `param_1` (int) sugere um campo `int handle` ou `int id` no offset 0.
*   **Offset `0x298`:** Corresponde ao campo `succ` (sucessor) ou `next` na estrutura `TEntity` / `TMesh` do Blitz3D clássico (BBB3D), que são estruturas grandes (~600-700 bytes) contendo matrizes de transformação, bounding boxes, listas de filhos, etc., tendo o ponteiro da lista global no final.
*   **Uso Típico:** Função auxiliar interna usada por `GetEntity(handle)`, `FindMesh(id)`, ou rotinas de colisão/renderização que precisam resolver um handle para o ponteiro do objeto C++.