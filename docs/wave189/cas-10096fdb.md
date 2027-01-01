# Relatório de Análise: `thunk_FUN_10096fe0`

## 1. Informações Gerais
*   **Endereço:** `0x10096FE0` (via thunk)
*   **Convenção de Chamada:** `__fastcall` (parâmetro `param_1` em `ECX`)
*   **Tipo Provável:** **Destrutor / Função de Limpeza de Objeto** (Inferência baseada no padrão de liberação de recursos e troca de vtable)
*   **Nome Sugerido:** `Object_Destructor_Cleanup` ou `TObject__Delete_Resources`

## 2. Parâmetros
| Registrador/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `undefined4 *` (provavelmente `TObject *` ou `struct ClassInstance *`) | Ponteiro `this` para a instância do objeto a ser destruído/limpo. |

## 3. Análise Passo a Passo
1.  **Troca de VTable (Inicial/Intermediária):**
    *   Escreve o endereço `0x101013C8` (`PTR_FUN_101013c8`) no primeiro DWORD do objeto (`param_1[0]`).
    *   *Inferência:* Isso sugere uma transição de estado do objeto (ex: entrando em fase de destruição, trocando polimorfismo para um destrutor base, ou corrigindo vtable antes de chamar liberações específicas).

2.  **Liberação de Recursos (Campos +0x8 a +0x18):**
    *   Chama `FUN_1008CC5C` para os ponteiros armazenados nos offsets `+0x8` (`param_1[2]`), `+0x10` (`param_1[4]`), `+0x14` (`param_1[5]`), `+0x18` (`param_1[6]`).
    *   *Inferência:* `FUN_1008CC5C` é uma rotina genérica de liberação (provavelmente `bbFree` ou `ReleaseResource`). O objeto gerencia **4 recursos/filhos** nesses offsets. O offset `+0x4` (`param_1[1]`) **não** é liberado aqui (pode ser string, contador de refs, ou ponteiro para pai/owner).

3.  **Troca de VTable (Final):**
    *   Escreve o endereço `0x10100EC4` (`LAB_10100ec4`) no primeiro DWORD do objeto (`param_1[0]`).
    *   *Inferência:* Define a vtable final para o estado "morto" ou "zumbi" (provavelmente uma vtable nula/abstrata que evita chamadas virtuais acidentais após a liberação), ou restaura a vtable da classe base após limpeza de derivados.

4.  **Retorno:** Função não retorna valor (`void`).

## 4. Globais, Estruturas e Offsets
### Estrutura do Objeto (Inferida: `TObject` / `ClassInstance`)
| Offset | Índice Array | Tamanho | Uso Observado | Hipótese |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | `[0]` | 4 bytes | VTable Pointer | Ponteiro para tabela de funções virtuais. |
| `+0x04` | `[1]` | 4 bytes | **Não acessado** | Desconhecido (RefCount? Nome? Pai?). |
| `+0x08` | `[2]` | 4 bytes | Passado para `FUN_1008CC5C` | **Recurso/Componente 1** (ex: Mesh, Texture, Child Entity). |
| `+0x0C` | `[3]` | 4 bytes | **Não acessado** | Desconhecido. |
| `+0x10` | `[4]` | 4 bytes | Passado para `FUN_1008CC5C` | **Recurso/Componente 2**. |
| `+0x14` | `[5]` | 4 bytes | Passado para `FUN_1008CC5C` | **Recurso/Componente 3**. |
| `+0x18` | `[6]` | 4 bytes | Passado para `FUN_1008CC5C` | **Recurso/Componente 4**. |

### Endereços Globais Referenciados
| Endereço | Rótulo Ghidra | Tipo Provável | Contexto |
| :--- | :--- | :--- | :--- |
| `0x101013C8` | `PTR_FUN_101013c8` | `void **` (VTable) | VTable temporária/de destruição. |
| `0x10100EC4` | `LAB_10100ec4` | `void **` (VTable) | VTable final (provavelmente classe base `TObject` ou nula). |
| `0x1008CC5C` | `FUN_1008CC5C` | `void __fastcall(void *)` | **Função de Liberação Genérica** (Libera memória/recurso Blitz3D). |

## 5. Chamadas Importantes
1.  **`FUN_1008CC5C(param_1[2])`**: Libera recurso no offset `+0x08`.
2.  **`FUN_1008CC5C(param_1[4])`**: Libera recurso no offset `+0x10`.
3.  **`FUN_1008CC5C(param_1[5])`**: Libera recurso no offset `+0x14`.
4.  **`FUN_1008CC5C(param_1[6])`**: Libera recurso no offset `+0x18`.
    *   *Nota:* Todas as 4 chamadas usam a mesma rotina, indicando tipagem homogênea dos recursos (ex: todos `TMesh`, `TTexture`, ou `TEntity` filhos).

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do objeto (Tamanho mínimo: 0x1C bytes)
typedef struct _GameObject {
    void**       vtable;      // +0x00
    void*        field_04;    // +0x04 (Não tocado)
    void*        resource_1;  // +0x08
    void*        field_0C;    // +0x0C (Não tocado)
    void*        resource_2;  // +0x10
    void*        resource_3;  // +0x14
    void*        resource_4;  // +0x18
} GameObject;

// Protótipo da função de liberação do motor (Blitz3D bbFree / Release)
void __fastcall Engine_FreeResource(void* resource);

// VTables globais (Endereços reais do binário)
extern void** VTABLE_DESTRUCTION_TEMP;  // 0x101013C8
extern void** VTABLE_BASE_FINAL;        // 0x10100EC4

// ---------------------------------------------------------
// Função: Object_Destructor_Cleanup
// Descrição: Libera 4 recursos anexados ao objeto e finaliza sua VTable.
// ---------------------------------------------------------
void __fastcall Object_Destructor_Cleanup(GameObject* this)
{
    // 1. Define VTable temporária (possivelmente para garantir chamadas virtuais corretas durante cleanup)
    this->vtable = VTABLE_DESTRUCTION_TEMP; 

    // 2. Libera os 4 recursos gerenciados (Offsets 0x08, 0x10, 0x14, 0x18)
    // Inferência: Ordem inversa de criação? Ou apenas ordem de declaração.
    if (this->resource_1) Engine_FreeResource(this->resource_1);
    if (this->resource_2) Engine_FreeResource(this->resource_2); // param_1[4]
    if (this->resource_3) Engine_FreeResource(this->resource_3); // param_1[5]
    if (this->resource_4) Engine_FreeResource(this->resource_4); // param_1[6]

    // 3. Define VTable final (Classe base / Estado "Morto")
    this->vtable = VTABLE_BASE_FINAL;
}
```

---
**Observações Finais:**
*   A função **não** libera a memória do próprio `this` (não há `free(this)`), confirmando ser um destrutor lógico (`Delete`/`FreeEntity` logic) chamado antes do `free` final pelo gerenciador de memória.
*   O campo `field_04` (`+0x04`) e `field_0C` (`+0x0C`) são preservados.
*   A dupla escrita na VTable (`0x101013C8` -> `0x10100EC4`) é padrão em C++ compilado com herança múltipla ou destrutores virtuais complexos (thunk de destrutor), mas aqui aparece manualmente inline.