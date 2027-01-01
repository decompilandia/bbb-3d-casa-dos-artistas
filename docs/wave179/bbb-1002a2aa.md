# Relatório de Análise: `FUN_1002a2aa`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1002A2AA` |
| **Nome Provável** | `List_DeleteAllNodes` / `LinkedList_ClearAndFree` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D) |
| **Tipo de Retorno** | `void` |

---

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pNode` / `pHead` | `int *` | Ponteiro para o nó inicial (ou cabeça da lista) a ser processado. |

---

## 3. Globais e Estruturas (Offsets)

### Global
| Endereço | Nome Original | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `0x100FAF24` | `DAT_100faf24` | `g_ListSentinel` / `g_ListHead` | `int *` | **Sentinela / Cabeça da Lista Global**. Marca o fim da travessia (lista circular ou terminada em sentinela). |

### Estrutura do Nó (Inferida via offsets de acesso)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `int *` | `pNext` | Ponteiro para o próximo nó (`*param_1`). |
| `+0x08` | `int *` | `pChild` / `pSubList` | Ponteiro para estrutura filha/sub-lista (`param_1[2]`). Processado recursivamente antes do nó atual. |
| *Outros* | *Desconhecido* | *Provavelmente dados do objeto/entidade* | O bloco de memória é passado para `FUN_10069565` para liberação/limpeza específica. |

> **Nota:** `param_1[2]` equivale a `*(param_1 + 2)` -> Offset `0x08` (arquitetura 32-bit).

---

## 4. Chamadas Importantes

| Endereço | Nome Original | Nome Sugerido | Assinatura Provável | Função |
| :--- | :--- | :--- | :--- | :--- |
| `0x1002A2AA` | `FUN_1002a2aa` | `List_DeleteAllNodes` | `void (Node *pNode)` | **Recursiva**. Processa sub-lista (`pChild`), avança para próximo (`pNext`), limpa e libera nó atual. |
| `0x10001FD7` | `FUN_10001fd7` | `Mem_Free` / `BBFree` | `void (int size_or_flag)` | Libera memória. Argumento `1` sugere: **liberar o bloco do nó atual** (tamanho fixo conhecido ou flag de pool), ou decrementar contagem de referências. (inferência) |
| `0x10069565` | `FUN_10069565` | `Node_Destructor` / `Entity_Cleanup` | `void (Node *pNode)` | Limpeza específica do objeto (destruir recursos gráficos, física, scripts) **antes** de liberar a memória do nó. |

---

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Término (Guarda de Entrada):**
    *   Se `param_1` (nó atual) for igual à sentinela global `DAT_100faf24`, a função retorna imediatamente. Isso trata lista vazia ou fim da travessia.

2.  **Loop `do-while` (Travessia da Lista Principal):**
    *   Executa o corpo **pelo menos uma vez** para o nó inicial (se não for sentinela).
    *   **Passo 2.1 - Recursão em Sub-estrutura (`param_1[2]`):**
        *   Chama `FUN_1002a2aa(param_1[2])`.
        *   Processa recursivamente uma lista filha/árvore anexada ao nó atual (offset `+0x08`).
    *   **Passo 2.2 - Salvamento do Próximo Nó:**
        *   `piVar1 = *param_1` (lê offset `+0x00`, `pNext`).
        *   Feito **antes** da destruição, pois `param_1` será invalidado.
    *   **Passo 2.3 - Limpeza Específica do Nó:**
        *   Chama `FUN_10069565(param_1)`.
        *   Destrói recursos internos do objeto (texturas, buffers, handles).
    *   **Passo 2.4 - Liberação de Memória do Nó:**
        *   Chama `FUN_10001fd7(1)`.
        *   Libera o bloco de memória da estrutura do nó (`param_1`).
    *   **Passo 2.5 - Avanço:**
        *   `param_1 = piVar1` (move para o próximo nó salvo).
    *   **Condição de Saída:** Repete enquanto `param_1 != DAT_100faf24`.

3.  **Retorno:** Fim da função.

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do nó da lista (32-bit)
typedef struct ListNode {
    struct ListNode *pNext;      // Offset 0x00
    void *pUnknown_04;           // Offset 0x04 (não acessado diretamente aqui)
    struct ListNode *pChildList; // Offset 0x08 (param_1[2])
    // ... dados específicos da entidade/objeto ...
} ListNode;

// Sentinela global que marca o fim da lista (circular ou terminada em sentinela)
extern ListNode *g_ListSentinel; // 0x100FAF24

// Protótipos das chamadas internas
void Node_Destructor(ListNode *pNode);      // FUN_10069565
void Mem_FreeNode(int flag_or_size);        // FUN_10001fd7 (arg 1 inferido como tamanho/flag do nó)

/**
 * @brief Percorre uma lista encadeada (e sub-listas recursivas), destrói os objetos
 *        e libera a memória de cada nó.
 * 
 * @param pHead Ponteiro para o primeiro nó da lista (ou sub-lista).
 *              Se for igual a g_ListSentinel, não faz nada.
 */
void List_DeleteAllNodes(ListNode *pHead)
{
    // Guarda: lista vazia ou fim da travessia
    if (pHead == g_ListSentinel) {
        return;
    }

    ListNode *pCurrent = pHead;
    ListNode *pNext = NULL;

    // Loop do-while: processa o nó atual e avança para pNext
    do {
        // 1. Processa sub-lista/filhos recursivamente (Offset +0x08)
        if (pCurrent->pChildList != NULL) { // Inferência: checagem de nulidade implícita na chamada
             List_DeleteAllNodes(pCurrent->pChildList);
        }

        // 2. Salva próximo nó ANTES de destruir o atual (Offset +0x00)
        pNext = pCurrent->pNext;

        // 3. Destrutor lógico do objeto (recursos, handles, etc.)
        Node_Destructor(pCurrent);

        // 4. Libera memória do próprio nó (estrutura ListNode)
        // Argumento '1' sugere tamanho fixo ou pool específico para nós.
        Mem_FreeNode(1); 

        // 5. Avança
        pCurrent = pNext;

    } while (pCurrent != g_ListSentinel);
}
```

---

## 7. Observações Finais e Inferências

1.  **Padrão de Lista com Sentinela:** O uso de `DAT_100faf24` como comparador de fim de loop indica uma **lista circular com nó cabeça (sentinela)** ou uma lista terminada em sentinela global. Não é uma lista terminada em `NULL`.
2.  **Ordem de Destruição (Pós-Ordem em Árvore/Lista):**
    *   Filhos (`pChildList`) -> Recursão completa.
    *   Recursos do Nó Atual (`Node_Destructor`).
    *   Memória do Nó Atual (`Mem_FreeNode`).
    *   Próximo Irmão (`pNext`).
3.  **`FUN_10001fd7(1)`**: O argumento constante `1` é forte indicativo de que os nós têm **tamanho fixo** (ex: `sizeof(ListNode) == 0x10` ou similar) e o alocador usa *pools* ou *size classes* onde `1` indexa o pool de nós. Alternativamente, pode ser um contador de referências global, mas `Mem_Free` é mais provável.
4.  **Segurança:** Não há verificação de `pCurrent == NULL` dentro do loop, apenas comparação com a sentinela. Assume-se que a estrutura da lista é íntegra (todos os `pNext` eventualmente levam à sentinela).
5.  **Blitz3D/BBB3D:** Este padrão é típico de gerenciamento de cenas/entidades (`TEntity`, `TMesh`, `TPivot`) onde a hierarquia (pai/filho) é representada por `pChildList` e a lista de irmãos por `pNext`.