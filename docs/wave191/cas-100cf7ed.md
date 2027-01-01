# Relatório de Análise: `FUN_100cf7ed`

## 1. Informações Gerais
*   **Endereço:** `0x100cf7ed`
*   **Nome Provável:** `Entity_InitVTable_CustomType` (inferência) / `SetupEntityCallbacks`
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (típico Blitz3D BBObject)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `BBObject *` / `struct Entity *` | Ponteiro para a instância do objeto/entidade a ser inicializada (provavelmente `this`). |

## 3. Análise Passo a Passo
A função popula uma **tabela de funções virtuais (vtable)** ou bloco de callbacks localizado em offsets fixos a partir do ponteiro base do objeto (`param_1`). Isso é característico do sistema de polimorfismo do Blitz3D (BBObject), onde cada tipo de entidade define seus manipuladores para operações específicas.

1.  **Offset `+0x184` (388):** Atribui o ponteiro para `FUN_100cf8d0`.
    *   *Hipótese:* Manipulador de **Update/Logic** ou **Render** principal.
2.  **Offset `+0x188` (392):** Atribui o ponteiro para `LAB_100cf9c3` (label de código/assembly).
    *   *Hipótese:* Manipulador de **Colisão** ou **Evento Específico** (frequentemente labels `LAB` indicam thunks de assembly ou stubs).
3.  **Offset `+0x190` (400):** Atribui o ponteiro para `FUN_100cfa1d`.
    *   *Hipótese:* Manipulador de **Destruição/Cleanup** ou **Serialização**.
4.  **Offset `+0x194` (404):** Atribui o ponteiro para `FUN_100cfc50`.
    *   *Hipótese:* Manipulador de **Inicialização Extra** ou **Tipo Específico**.

## 4. Globais, Estruturas e Offsets (inferência de Layout)
Com base nos offsets utilizados, infere-se a estrutura parcial do objeto (provavelmente derivado de `BBObject`):

```c
struct Entity_CustomType { // Tamanho mínimo: 0x198 bytes (408)
    // ... campos base do BBObject (refcount, type_info, etc.) ...
    // ... campos específicos da entidade (posição, vida, etc.) ...
    
    // Início da VTable/Callback Block (inferência: começa em 0x184)
    void (*callback_0x184)(Entity_CustomType *); // 0x184 -> FUN_100cf8d0
    void (*callback_0x188)(Entity_CustomType *); // 0x188 -> LAB_100cf9c3
    void (*callback_0x190)(Entity_CustomType *); // 0x190 -> FUN_100cfa1d
    void (*callback_0x194)(Entity_CustomType *); // 0x194 -> FUN_100cfc50
    // ...
};
```

**Offsets Conhecidos:**
*   `0x184` (388): Slot de callback 0.
*   `0x188` (392): Slot de callback 1.
*   `0x190` (400): Slot de callback 2.
*   `0x194` (404): Slot de callback 3.

## 5. Chamadas Importantes (Funções Atribuídas)
| Endereço | Nome Atribuído | Provável Função (inferência) |
| :--- | :--- | :--- |
| `0x100cf8d0` | `FUN_100cf8d0` | **Callback Principal** (Update/Think/Render) |
| `0x100cf9c3` | `LAB_100cf9c3` | **Callback de Colisão/Evento** (Entry point assembly) |
| `0x100cfa1d` | `FUN_100cfa1d` | **Callback de Cleanup/Destroy** |
| `0x100cfc50` | `FUN_100cfc50` | **Callback Auxiliar** (Init/Config/TypeAction) |

> **Nota:** Como a função apenas *atribui* os ponteiros, ela **não chama** essas funções internamente. O motor do jogo (Blitz3D) as invocará posteriormente via ponteiro.

## 6. Pseudocódigo Limpo

```c
// Definição inferida da estrutura de callbacks/vtable no objeto
typedef struct {
    // ... outros membros ...
    void (*vfunc_0x184)(void *this_ptr); // Offset 388
    void (*vfunc_0x188)(void *this_ptr); // Offset 392
    void (*vfunc_0x190)(void *this_ptr); // Offset 400
    void (*vfunc_0x194)(void *this_ptr); // Offset 404
} EntityVTablePart;

// Protótipos das funções de callback (assinaturas inferidas como void(Entity*))
void Callback_MainLogic(void *entity);        // 0x100cf8d0
void Callback_CollisionOrEvent(void *entity); // 0x100cf9c3 (Label)
void Callback_Cleanup(void *entity);          // 0x100cfa1d
void Callback_AuxAction(void *entity);        // 0x100cfc50

void Entity_InitVTable_CustomType(EntityVTablePart *entity)
{
    // Popula a tabela de funções virtuais / callbacks para este tipo de entidade
    entity->vfunc_0x184 = Callback_MainLogic;
    entity->vfunc_0x188 = Callback_CollisionOrEvent;
    entity->vfunc_0x190 = Callback_Cleanup;
    entity->vfunc_0x194 = Callback_AuxAction;
    
    // Retorno implícito (void)
}
```