## Relatório de Análise: `FUN_100ab95e`

### 1. Nome Provável
**`GetObjectField_Offset17`** ou **`GetEntityPlus17`**  
*(inferência: Função acessadora padrão para ler o inteiro no offset `0x11` (17 decimal) de uma estrutura de objeto/entidade, com verificação de nulo)*

---

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para a base de uma estrutura de objeto/entidade (provavelmente `TEntity` ou similar do Blitz3D). |

---

### 3. Passo a Passo
1.  **Verificação de Ponteiro Nulo**: Testa se `param_1` é diferente de `NULL` (`0x0`).
2.  **Caminho Válido (Não Nulo)**:
    *   Dereferencia o ponteiro (`*param_1`) para obter o valor inteiro armazenado no **offset 0x0** da estrutura.
    *   Adiciona a constante `0x11` (17 decimal) a esse valor.
    *   Retorna o resultado da soma.
3.  **Caminho Nulo**: Se o ponteiro for `NULL`, retorna `0` imediatamente.

---

### 4. Globais / Estruturas (Offsets)
| Offset | Tamanho | Uso Contexto | Observação |
| :--- | :--- | :--- | :--- |
| **`+0x0`** | 4 bytes (int) | Campo base da estrutura apontada por `param_1`. | O código lê `*param_1`, que é o primeiro membro (offset 0). |
| **`+0x11`** | Constante | Valor somado ao campo lido no offset 0. | **Não é um offset de memória aqui**, é uma constante aritmética somada ao *valor* do campo. |

> **Nota:** Não há acessos a variáveis globais estáticas (`DAT_...`) nem a outros offsets de `param_1` além do `0x0`.

---

### 5. Chamadas Importantes
**Nenhuma.** A função é *leaf* (folha), contendo apenas lógica aritmética e de fluxo de controle simples.

---

### 6. Pseudocódigo Limpo

```c
// Retorna o valor do primeiro campo da estrutura (offset 0) somado a 17 (0x11).
// Retorna 0 se o ponteiro for nulo.
int GetObjectField_Offset17(int *pObject)
{
    if (pObject != NULL) {
        // Lê o inteiro no offset 0x0 da estrutura e soma 0x11
        return *pObject + 0x11; 
    }
    return 0;
}
```

---

### 7. Comentários Adicionais / Inferências
*   **Padrão Blitz3D:** Funções pequenas como esta são típicas de *getters* inline ou helpers de script para acessar campos específicos de `TEntity`/`TMesh`/`TBrush`.
*   **Semântica do `+ 0x11`:** Como a operação é `*ptr + const`, isso sugere que o campo no offset 0 armazena um **valor base** (ex: ID base, índice de array, handle, ou ponteiro numérico) e a função calcula um **valor derivado** (ex: ID final, offset de vtable, índice de sub-objeto).
*   **Segurança:** A verificação `if (param_1 != 0)` evita *Access Violation* ao dereferenciar ponteiro nulo, prática comum no runtime do Blitz3D para funções expostas ao script.