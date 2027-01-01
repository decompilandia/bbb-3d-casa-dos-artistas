# Relatório de Análise: `FUN_100bc1cc`

## 1. Informações Gerais
*   **Endereço:** `0x100bc1cc`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe 1 argumento inteiro/ponteiro em `param_1` (registrador `ECX` ou pilha).
*   **Tipo de Retorno:** `void`

## 2. Nome Provável
*   **`Entity_CleanupAndFree`** ou **`Object_Destroy`** (inferência)
*   **Justificativa:** A função itera sobre um índice (1 e 0), chama uma rotina de limpeza (`FUN_100bc0e5`) para cada, libera um buffer/recurso apontado pelo offset `+4` com tamanho fixo `0x54` (84 bytes), zera o ponteiro e chama uma finalização global (`FUN_100cdaeb`). Padrão clássico de destrutor de entidade/objeto.

## 3. Parâmetros
| Nome (Original) | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `param_1` | `Entity*` / `Object*` / `void*` | Ponteiro para a estrutura do objeto/entidade a ser destruída (inferência). |

## 4. Análise Passo a Passo
1.  **Inicialização do Loop:** Define `iVar1 = 1`.
2.  **Loop de Limpeza (2 iterações):**
    *   Executa `FUN_100bc0e5(param_1, iVar1)` com `iVar1 = 1`.
    *   Decrementa `iVar1` para `0`.
    *   Executa `FUN_100bc0e5(param_1, iVar1)` com `iVar1 = 0`.
    *   Decrementa `iVar1` para `-1`. Condição `-1 < 0` falha. Loop termina.
    *   *Observação:* O loop roda exatamente para os índices **1 e 0** (ordem reversa).
3.  **Liberação de Memória Principal:**
    *   Chama `FUN_100bdd6b(param_1, *(uint32_t*)(param_1 + 4), 0x54)`.
    *   `FUN_100bdd6b` é provavelmente um `free`/`dealloc` customizado (inferência).
    *   Argumento 2: Ponteiro armazenado no **offset `+4`** da estrutura.
    *   Argumento 3: Tamanho **`0x54` (84 bytes)**.
4.  **Zerar Ponteiro:** Define `*(uint32_t*)(param_1 + 4) = 0` (previne double-free/dangling pointer).
5.  **Finalização Global/Contexto:** Chama `FUN_100cdaeb(param_1)`. Provavelmente remove a entidade de listas globais, grids espaciais ou gerenciadores de ID (inferência).
6.  **Retorno.**

## 5. Globais, Estruturas e Offsets
| Offset | Tamanho | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | 4 bytes | `void*` / `VTable*` | Ponteiro base da estrutura (passado para `FUN_100cdaeb`). |
| `+0x04` | 4 bytes | `SubResource*` / `Buffer*` | **Ponteiro para bloco de 84 bytes (`0x54`)** alocado dinamicamente. Liberado e zerado aqui. |
| `+0x08` ... | ... | ... | Demais campos da estrutura não acessados diretamente nesta função. |

**Estrutura Inferida (Parcial):**
```c
struct Entity { // Tamanho mínimo conhecido: 8 bytes
    void*           pVTableOrSelf;   // +0x00
    void*           pSubResource;    // +0x04 (Tamanho fixo 0x54 bytes)
    // ... outros campos
};
```

## 6. Chamadas Importantes (Callees)
| Endereço | Nome Proposto | Assinatura Inferida | Função Provável |
| :--- | :--- | :--- | :--- |
| `0x100bc0e5` | `SubResource_Cleanup` | `void (Entity* this, int index)` | Libera/Reseta sub-recurso específico (índice 1 e 0). Ex: Mesh, Texture, Collision, Anim. |
| `0x100bdd6b` | `Mem_FreeEx` / `BBFree` | `void (void* context, void* ptr, int size)` | Desalocador de memória customizado do engine (recebe tamanho para verificação/pool). |
| `0x100cdaeb` | `EntityManager_Unregister` / `World_RemoveEntity` | `void (Entity* this)` | Remove a entidade do gerenciador global/mundo/física. |

## 7. Pseudocódigo Limpo (C Style)

```c
// Inferência: Destrutor de Entidade/Objeto do Engine BBB3D
void Entity_Destroy(Entity* pEntity)
{
    // 1. Limpa sub-recursos indexados (ex: 2 slots: Mesh/Colisão, ou LODs, etc.)
    // Ordem reversa: 1, depois 0
    for (int i = 1; i >= 0; i--) {
        SubResource_Cleanup(pEntity, i); // FUN_100bc0e5
    }

    // 2. Libera buffer principal anexado no offset +4 (Tamanho fixo: 0x54 bytes)
    void* pSubBuffer = pEntity->pSubResource; // *(void**)(pEntity + 4)
    if (pSubBuffer != NULL) {
        Mem_FreeEx(pEntity, pSubBuffer, 0x54); // FUN_100bdd6b
        pEntity->pSubResource = NULL;          // Zerar ponteiro (offset +4)
    }

    // 3. Desregistra entidade do sistema global (World/Manager/Lista)
    EntityManager_Unregister(pEntity); // FUN_100cdaeb
}
```

## 8. Observações Finais
*   O loop `do-while` com decremento (`i--`) partindo de 1 garante execução para índices **1 e 0**. Comum para limpar arrays fixos de tamanho 2 (ex: `Mesh[2]`, `Texture[2]`, `State[2]`).
*   O tamanho `0x54` (84 bytes) no `Mem_FreeEx` sugere uma estrutura de dados fixa conhecida pelo alocador (provavelmente `struct MeshData` ou `struct PhysicsState`).
*   `FUN_100cdaeb` recebe `param_1` (o `this` da entidade), confirmando que a entidade se auto-remove do gerenciador ao ser destruída.