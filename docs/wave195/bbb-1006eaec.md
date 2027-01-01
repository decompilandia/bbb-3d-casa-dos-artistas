## Relatório de Análise: `FUN_1006eaec` (Possível `Entity_ReleaseReference` / `BBEntity_Release`)

### 1. Assinatura e Convenção de Chamada
*   **Endereço:** `0x1006EAEC`
*   **Convenção:** `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`)
*   **Protótipo Inferido:**
    ```cpp
    void __thiscall Entity_ReleaseReference(Entity* this, int* refHandlePtr); // (inferência)
    ```
*   **Parâmetros:**
    *   `param_1` (`this`): Ponteiro para a estrutura da entidade/objeto (`Entity*`).
    *   `param_2` (`refHandlePtr`): Ponteiro para um handle/inteiro que identifica a referência a ser liberada (`int*`).

---

### 2. Análise Passo a Passo

1.  **Resolução do Handle (`FUN_1006eb14`):**
    *   Chama `FUN_1006eb14(&param_2)`.
    *   A função auxiliar recebe o endereço do ponteiro do handle (`int**`).
    *   Retorna `puVar1` (`undefined4*`), que aponta para o **slot de armazenamento do handle** (provavelmente dentro de uma tabela global de handles ou array da entidade). (inferência)

2.  **Transferência de Propriedade / Limpeza do Slot:**
    *   `*(undefined4 *)(param_1 + 8) = *puVar1;`
    *   Copia o valor do handle resolvido (o ID do objeto referenciado) para o offset `+8` da estrutura `this`.
    *   `*puVar1 = 0;`
    *   Zera o slot original na tabela/array, invalidando o handle externo. Indica transferência de posse ("move semantics") ou simples invalidação. (inferência)

3.  **Liberação da Referência (`FUN_10079cd3`):**
    *   Chama `FUN_10079cd3(param_2)` passando o handle original (valor lido antes de zerar, ou o ponteiro `param_2` que pode ter sido atualizado pela função auxiliar).
    *   Provavelmente decrementa contador de referências (`RefCount--`) e destrói o objeto se chegar a zero. (inferência)

---

### 3. Globais, Estruturas e Offsets (Inferidos)

| Offset / Endereço | Nome Inferido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1 + 0x8` | `m_heldHandle` / `m_targetEntityID` | `uint32_t` | Armazena o ID/handle do objeto referenciado após a "transferência". |
| `FUN_1006eb14` | `HandleTable_LookupSlot` / `ResolveHandlePtr` | `uint32_t* __cdecl(uint32_t**)` | Resolve o ponteiro do handle para o endereço do slot na tabela global. |
| `FUN_10079cd3` | `Handle_Release` / `BBEntity_Release` | `void __cdecl(uint32_t)` | Libera a referência lógica (decrementa refcount, deleta se 0). |

**Estrutura `Entity` (Parcial):**
```c
struct Entity { // (inferência)
    // +0x00: vtable / flags / etc
    // +0x04: ...
    uint32_t m_heldHandle; // Offset +0x08: Handle "roubado" ou armazenado temporariamente
    // ...
};
```

---

### 4. Chamadas Importantes

1.  **`FUN_1006eb14(&param_2)`**: Crítica para encontrar onde o handle vive na memória global. Permite zerar a fonte.
2.  **`FUN_10079cd3(param_2)`**: O ponto real de liberação de recursos (contagem de referências).

---

### 5. Pseudocódigo Limpo (C++)

```cpp
// Inferência: Esta função parece implementar uma "transferência e liberação" (Take and Release).
// Pega o handle apontado por 'refHandlePtr', armazena na entidade (offset +8),
// zera a fonte original e solicita a liberação lógica do objeto referenciado.

void __thiscall Entity_TransferAndReleaseRef(Entity* this, uint32_t* refHandlePtr)
{
    // 1. Localiza o slot real do handle na tabela global/array
    //    FUN_1006eb14 recebe int** e retorna int* (endereço do slot)
    uint32_t* pHandleSlot = HandleTable_LookupSlot(&refHandlePtr); 

    // 2. "Rouba" o valor do handle para a entidade (offset +8)
    //    Isso sugere que a entidade vai segurar essa referência temporariamente
    //    ou está trocando de alvo.
    this->m_heldHandle = *pHandleSlot; 

    // 3. Invalida o handle original (fonte)
    *pHandleSlot = 0;

    // 4. Libera a referência lógica no sistema de handles/entidades
    //    Usa o valor original do handle (agora salvo em this->m_heldHandle)
    //    Nota: param_2 pode ter sido modificado por LookupSlot, mas geralmente 
    //    o handle value é passado por valor ou lido do slot antes de zerar.
    Handle_Release(this->m_heldHandle); // FUN_10079cd3
}
```

> **Nota sobre `FUN_10079cd3(param_2)`**: No assembly original, `param_2` é passado por valor (registrador/pilha). Como `FUN_1006eb14` recebe `&param_2`, ela pode modificar o valor de `param_2` (ex: resolver um índice para um ponteiro real). O pseudocódigo acima assume que o handle value válido para release é o que foi lido do slot (`*pHandleSlot`) antes de zerar. (inferência)