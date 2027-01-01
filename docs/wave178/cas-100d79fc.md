# Relatório de Análise: `FUN_100d79fc`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100d79fc`
*   **Nome Provável:** `Entity_Release` ou `Object_Destroy` (inferência)
*   **Assinatura:** `int __cdecl FUN_100d79fc(int pEntity)`
*   **Retorno:** `int` (Código de status: `0` = Sucesso, `0xBAD` = Erro/Falha na pré-condição)

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntity` | `int` (ptr) | Ponteiro para a estrutura da entidade/objeto a ser liberada. Offset `+8` é acessado. |

## 3. Globais e Estruturas (Offsets)
| Endereço / Offset | Nome / Tipo | Descrição |
| :--- | :--- | :--- |
| `DAT_10100138` | `g_pfnRefCount_Dec` / `Entity_ReleaseRef` | **Ponteiro de Função Global** (provavelmente tabela de vtable ou exportação de engine). Chamado com `pEntity + 8`. Espera-se que retorne `int` (novo refcount ou bool). |
| `+0x8` | `refCountPtr` / `pRefCounter` | **Offset da Estrutura da Entidade**. Aponta para um contador de referências ou estrutura de gerenciamento de memória. |
| `FUN_100d789d` | `Entity_CleanupInternal` / `OnPreDestroy` | Função local chamada antes da destruição final (limpeza de recursos específicos). |
| `FUN_1008cc5c` | `Mem_Free` / `Entity_FreeMemory` | Função de liberação de memória final (provavelmente `free` wrapper ou pool allocator). |

## 4. Chamadas Importantes
1.  **`(*DAT_10100138)(pEntity + 8)`**: Decrementa/Verifica contador de referências no offset `+8`. Se retorna `0`, a destruição prossegue.
2.  **`FUN_100d789d()`**: Rotina de limpeza interna (sem argumentos visíveis, pode usar estado global ou `param_1` via registrador não preservado - *inferência: provavelmente limpa componentes anexados à entidade*).
3.  **`FUN_1008cc5c(pEntity)`**: Libera o bloco de memória base da entidade (`param_1`).

## 5. Passo a Passo (Lógica Reconstruída)
1.  **Verificação de Referência:** Chama a função global `DAT_10100138` passando o ponteiro no offset `+8` da entidade (`pEntity + 8`).
    *   Isso sugere um padrão **Reference Counting** (Contagem de Referências).
    *   Se o retorno **não for zero** (ainda há referências), a função aborta retornando erro `0xBAD`.
2.  **Validação de Ponteiro:** Verifica se `pEntity` não é `NULL` (embora a chamada anterior com `+8` já teria crashado se fosse NULL, esta checagem protege as chamadas seguintes).
3.  **Limpeza Interna:** Chama `FUN_100d789d` para liberar recursos específicos (texturas, buffers, filhos, etc. - *inferência*).
4.  **Liberação de Memória:** Chama `FUN_1008cc5c(pEntity)` para desalocar a estrutura principal.
5.  **Retorno:** Retorna `0` (Sucesso).

## 6. Pseudocódigo Limpo

```c
// Códigos de retorno
#define STATUS_OK       0
#define STATUS_ERR_BUSY 0xBAD  // Entidade ainda referenciada (inferência)

// Ponteiro global para função de gerenciamento de refcount (offset 0x10100138)
typedef int (__cdecl *RefCountFunc_t)(void* pRefCounter);
extern RefCountFunc_t g_pfnRefCount_Dec; // DAT_10100138

// Protótipos das funções auxiliares
void Entity_CleanupInternal(void);          // FUN_100d789d
void Mem_FreeEntity(void* pEntity);         // FUN_1008cc5c

int __cdecl Entity_Release(void* pEntity)
{
    // 1. Tenta decrementar/verificar refcount no offset +8
    // A função global retorna 0 se a contagem chegou a zero (pode ser destruída)
    if (g_pfnRefCount_Dec((char*)pEntity + 0x8) != 0)
    {
        // Ainda existem referências externas: não destruir
        return STATUS_ERR_BUSY; // 0xBAD
    }

    // 2. Refcount zerado: prosseguir com destruição
    if (pEntity != NULL)
    {
        // 3. Limpeza de recursos anexos (texturas, sons, filhos, etc.)
        Entity_CleanupInternal(); 

        // 4. Libera memória da estrutura base
        Mem_FreeEntity(pEntity);
    }

    return STATUS_OK; // 0
}
```

## 7. Observações Finais
*   **Padrão COM/RefCount:** A lógica `if (DecRef() == 0) Destroy()` é clássica de engines C++ (Blitz3D internamente usa C++ com contagem de referências).
*   **`FUN_100d789d` sem argumentos:** No x86 `__cdecl`, `param_1` (`ECX`/`EAX`/`stack`) pode não ser preservado pela chamada anterior. É **provável (inferência forte)** que `FUN_100d789d` acesse `pEntity` via registrador global (`ESI`/`EDI`/`EBX` salvos no prólogo da função pai) ou estado global da engine, pois não recebe `param_1` explicitamente no `call`.
*   **`0xBAD`:** Constante de debug comum (`BAD FOOD`, `DEAD BEEF` variants) indicando "Operação inválida / Estado inconsistente".