## Relatório de Análise: `FUN_100ab92b`

### 1. Nome Provável
*   **`GetObjectType`** ou **`GetEntityClassID`** (inferência)
*   **Rationale:** A função acessa o offset `+4` do ponteiro apontado pelo primeiro campo do objeto (`*param_1 + 4`). Em engines baseadas em Blitz3D (BBB3D), a estrutura base de uma entidade (`TEntity` ou similar) geralmente possui um ponteiro para uma vtable ou descritor de tipo no offset 0, e o ID do tipo/classe (ex: `ENTITY_MESH`, `ENTITY_PIVOT`, `ENTITY_CAMERA`) no offset 4 da vtable/descritor.

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para a estrutura base da entidade/objeto (`TEntity *` ou `void *`). Pode ser nulo. |

### 3. Retorno
| Tipo | Descrição |
| :--- | :--- |
| `undefined4` (`int`/`uint`) | Valor inteiro lido do offset `+4` da vtable/descritor. Retorna `0` se `param_1` for nulo. Provavelmente um **Type ID** ou **Class ID** (inferência). |

### 4. Passo a Passo
1.  **Verificação de Nulo:** Verifica se `param_1` é diferente de `NULL` (0x0).
2.  **Desreferenciação Primária:** Se válido, lê o valor no endereço apontado por `param_1` (offset `+0` da estrutura da entidade). Este valor é um ponteiro para uma **VTable** ou **Type Descriptor** (inferência).
3.  **Acesso ao Offset +4:** Soma 4 bytes ao endereço da VTable/Descriptor (`*param_1 + 4`).
4.  **Leitura do Valor:** Lê o `DWORD` (4 bytes) nesse endereço calculado.
5.  **Retorno:** Retorna o valor lido.
6.  **Caminho Nulo:** Se `param_1` for `NULL`, retorna `0` imediatamente.

### 5. Globais / Estruturas (Offsets)
Nenhuma variável global acessada diretamente.
**Estrutura Inferida (`TEntity` / Base Object):**
```c
struct TEntity {        // Tamanho mínimo: 4 bytes
    void *pTypeInfo;    // Offset 0x0: Ponteiro para TypeInfo / VTable
    // ... outros campos ...
};

struct TypeInfo {       // Estrutura apontada por pTypeInfo
    void *pVTableOrParent; // Offset 0x0: Ponteiro para vtable funções ou pai
    int    nTypeID;        // Offset 0x4: ID do Tipo (Lido por esta função)
    // ... outros metadados ...
};
```
*   **Offset `0x0` (em `param_1`):** Ponteiro para metadados de tipo (VTable/TypeInfo).
*   **Offset `0x4` (em `*param_1`):** Inteiro representando o ID do tipo da entidade.

### 6. Chamadas Importantes
*   **Nenhuma.** Função *leaf* (não chama outras funções), apenas acessos de memória diretos.

### 7. Pseudocódigo Limpo

```c
/**
 * Retorna o ID do tipo (Class ID) de uma entidade Blitz3D.
 * 
 * @param pEntity Ponteiro para a estrutura base da entidade (TEntity*).
 * @return int Type ID (ex: 1=Mesh, 2=Pivot, 3=Camera, etc.), ou 0 se nulo.
 */
int GetEntityTypeID(TEntity *pEntity)
{
    if (pEntity == NULL) {
        return 0;
    }

    // pEntity->pTypeInfo aponta para a estrutura de metadados do tipo (VTable/TypeInfo)
    // O Type ID reside no offset +4 dessa estrutura de metadados.
    TypeInfo *pTypeInfo = pEntity->pTypeInfo; // Offset 0x0
    
    if (pTypeInfo == NULL) { // Segurança extra (inferência, não no asm original)
        return 0;
    }

    return pTypeInfo->nTypeID; // Offset 0x4
}
```