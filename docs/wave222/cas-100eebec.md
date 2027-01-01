## Relatório de Análise: `FUN_100eebec`

### 1. Nome Provável
**`Entity_ReleaseRef`** ou **`Object_DecRefCount`** (inferência)
*   **Justificativa:** O padrão de passar o objeto e o endereço do ponteiro do objeto (`&param_1`) para uma função auxiliar (`FUN_100eeb51`) é característico de uma rotina de **liberação de referência (Release/Decrement Reference Count)** que zera o ponteiro original após decrementar a contagem (comum em engines com gerenciamento de memória manual ou contagem de referências como Blitz3D).

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `void*` (Entity/Object Handle) | Ponteiro para a entidade/objeto a ser liberado. Passado por valor, mas seu endereço é repassado para permitir nulificação. |

### 3. Passo a Passo
1.  **Chama rotina interna de liberação:** Invoca `FUN_100eeb51` passando o handle da entidade (`param_1`) e o endereço da variável local/parâmetro que armazena esse handle (`&param_1`).
2.  **Retorno:** Retorna ao chamador. A nulificação do ponteiro original (se ocorrer) é feita dentro de `FUN_100eeb51` via ponteiro.

### 4. Globais / Estruturas (Offsets)
*   **Nenhum acesso direto a globais ou offsets de estrutura identificado nesta função.**
*   A lógica de acesso à estrutura (contador de referências, vtable, etc.) está encapsulada em `FUN_100eeb51`.

### 5. Chamadas Importantes
| Endereço | Nome (Atual) | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100eeb51` | `FUN_100eeb51` | `Entity_InternalRelease` / `RefCount_DecAndNull` | Função core que decrementa o refcount e, se zero, destrói o objeto e zera o ponteiro passado por referência. |

### 6. Pseudocódigo Limpo

```c
// Inferência: Wrapper para liberação segura de referência (zera o ponteiro do chamador)
void Entity_ReleaseRef(Entity* entity)
{
    // Chama a implementação interna passando o endereço do ponteiro
    // para permitir que a função zere a variável original (ex: *entity = NULL)
    Entity_InternalRelease(entity, &entity);
    
    return;
}

// Assinatura inferida da função chamada:
/*
void Entity_InternalRelease(Entity* entity, Entity** ppEntityOut)
{
    if (entity == NULL) return;

    // Decrementa contador de referências (offset 0x0 ou 0x4 típico em BB3D)
    entity->refCount--;

    if (entity->refCount == 0)
    {
        Entity_Destroy(entity); // Libera recursos, remove do mundo, etc.
        *ppEntityOut = NULL;    // Zera o ponteiro do chamador (evita use-after-free)
    }
}
*/
```

---
**Observações Finais:**
*   Esta função é um **wrapper de conveniência/segurança**. Em C padrão, passar `&param_1` (endereço do parâmetro *by-value*) só zera a cópia local. Para funcionar como pretendido (zerar a variável do chamador), a função **deve ser chamada passando o endereço da variável real** (ex: `FUN_100eebec(&minhaEntidade);`), o que implica que a assinatura real esperada pelo engine é `void FUN_100eebec(Entity** ppEntity)`, mas o decompilador interpretou como `void FUN_100eebec(Entity* param_1)` devido à chamada interna `&param_1`. (inferência forte sobre convenção de chamada).