## Relatório de Análise: `FUN_100b2ecc`

### 1. Nome Provável
**`GetObjectField_0x114`** ou **`Entity_GetSpecificOffset`** (inferência)
*   Função acessora (getter) que lê um campo no offset `0x114` de uma estrutura de objeto/entidade.

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para a estrutura base do objeto (ex: `TEntity *`, `TMesh *`, ou struct customizada). Pode ser nulo. |

### 3. Retorno
| Tipo | Descrição |
| :--- | :--- |
| `int` | Valor do campo em `offset 0x114` se `param_1` for válido; **0** se `param_1` for nulo. |

### 4. Passo a Passo
1.  **Verificação de Nulo**: Testa se `param_1` é diferente de `NULL` (`0x0`).
2.  **Acesso ao Campo (Sucesso)**: Se válido, desreferencia `param_1` (lê o ponteiro base), soma o offset `0x114` (276 decimal) e retorna o valor inteiro armazenado nesse endereço.
3.  **Retorno Padrão (Falha)**: Se nulo, retorna `0` imediatamente.

### 5. Globais / Estruturas (Offsets)
| Offset | Tamanho (inf.) | Contexto / Uso |
| :--- | :--- | :--- |
| **`0x114`** | `int` (4 bytes) | Campo alvo da leitura. Offset alto sugere estrutura grande (ex: `TEntity` estendido, `TBrush`, ou struct de lógica de jogo específica). |

> **Nota (inferência):** Em engines Blitz3D (BBB3D), objetos principais (`TEntity`, `TMesh`) costumam ter tamanhos base menores que `0x114`. Este offset provavelmente pertence a uma **estrutura derivada/customizada** (ex: `TGameEntity`, `TActor`, `TLevelObject`) ou a um bloco de dados anexado ao final do objeto padrão.

### 6. Chamadas Importantes
*   **Nenhuma.** Função *leaf* (folha) — apenas aritmética de ponteiro e carga de memória.

### 7. Pseudocódigo Limpo
```c
// Retorna o valor do campo no offset 0x114 da estrutura do objeto.
// Retorna 0 se o ponteiro do objeto for nulo.
int GetField_0x114(void *pObject)
{
    if (pObject != NULL) {
        // Assume que pObject aponta para uma struct onde o campo desejado
        // está em *pObject + 0x114 (offset relativo ao ponteiro base).
        // Em C padrão: return *(int*)((char*)pObject + 0x114);
        // Ghidra mostra: *param_1 + 0x114 -> lê o inteiro no endereço (valor_do_ponteiro + 0x114).
        return *(int*)((uintptr_t)pObject + 0x114);
    }
    return 0;
}
```

---

### Observações Finais (Inferências)
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86), registrador `EAX` para retorno, `ECX`/`EDX` ou pilha para `param_1`.
*   **Segurança:** A função **não valida** se `pObject` aponta para memória válida/mapeada, apenas checa nulo. Acesso inválido causará *Access Violation*.
*   **Estrutura Candidata (inferência):** Dado o nome do projeto ("Casa dos Artistas"), `0x114` pode corresponder a campos como `health`, `state`, `script_ptr`, ou ponteiro para dados de *animation/IA* em uma struct `TActor`/`TCharacter`.