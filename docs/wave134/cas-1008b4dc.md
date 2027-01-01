## Relatório de Análise: `FUN_1008b4dc` (Construtor de Entidade/Objeto Blitz3D)

### 1. Nome Provável
**`Entity__Constructor`** ou **`TEntity__Create`** (inferência)
*   **Justificativa:** A função inicializa um `this` pointer (via `ECX`), configura a vtable (`PTR_FUN_10100cb8`), copia um byte de um parâmetro para `this + 0xC` (offset 3 * 4) e chama rotinas de inicialização de runtime (`FUN_10099a6c`, `FUN_1009b5b7`, `FUN_10001fd0`, `FUN_10001e54`). Padrão clássico de construtor C++ `thiscall` em Blitz3D.

---

### 2. Parâmetros (Convenção `thiscall` / `fastcall` inferida)
| Registrador/Stack | Tipo Provável | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `Entity *` / `void *` | `this` | Ponteiro para o objeto a ser inicializado (alocado pelo chamador). |
| `[EBP + 8]` | `undefined1 *` / `bool *` | `pFlagOrType` | Ponteiro para um byte de dado (flag, tipo ou ID) copiado para o offset `0xC` do objeto. |

> **Nota:** Ghidra mostra `unaff_EBP`, indicando que o prólogo padrão (`push ebp; mov ebp, esp`) foi omitido ou a função é "naked"/otimizada. O acesso a `[EBP+8]` confirma um parâmetro na stack.

---

### 3. Globais, Estruturas e Offsets Identificados

| Endereço / Símbolo | Tipo / Uso | Descrição |
| :--- | :--- | :--- |
| `PTR_FUN_10100cb8` | `void **` / `vtable *` | **Tabela de Funções Virtuais (vtable)** da classe. Aponta para `0x10100cb8`. |
| `DAT_1012aca8` | `undefined1 *` / `TypeInfo *` | Provavelmente **Runtime Type Information (RTTI)** ou descriptor de tipo para `FUN_1009b5b7`. |
| `DAT_10100440` | `int` / `Handle` / `Context` | Parâmetro passado para `FUN_10001e54` (possível *device context*, *render context* ou *object handle* global). |
| `ExceptionList` | `void **` | Ponteiro global da lista de exceções SEH (Structured Exception Handling) do MSVC. Restaurado no epílogo. |
| `this + 0x0` | `vtable *` | Offset 0: Ponteiro para vtable (`PTR_FUN_10100cb8`). |
| `this + 0xC` | `undefined1` / `char` / `bool` | Offset 12 (3 * 4): Armazena o byte apontado por `pFlagOrType` (`*(this+3) = *pFlagOrType`). |

---

### 4. Chamadas Importantes (Imported/Internal Functions)

| Endereço | Nome Sugerido (inferência) | Provável Finalidade |
| :--- | :--- | :--- |
| `FUN_10099a6c` | `Runtime_InitObject` / `BBObject__Ctor` | Inicialização base do objeto Blitz3D (contagem de refs, lista global, etc). |
| `FUN_1009b5b7` | `RTTI_RegisterObject` / `TypeInfo__AddRef` | Registra o objeto no sistema de tipos/RTTI usando `DAT_1012aca8`. |
| `FUN_10001fd0` | `Debug_Log` / `Mem_TrackAlloc` / `Subsystem_Init` | Recebe `0`. Possível inicialização de subsistema ou log de alocação. |
| `FUN_10001e54` | `Graphics_AddEntity` / `List_Append` / `Handle_Register` | Registra a entidade em uma lista/global manager. Args: `pFlagOrType`, `0`, `DAT_10100440`. |

---

### 5. Passo a Passo (Análise de Fluxo)

1.  **Préâmbulo / SEH Setup:** `FUN_10099a6c()` chamado (inferência: setup de frame SEH ou init base runtime).
2.  **Guarda `this`:** Salva `extraout_ECX` (valor de `ECX` na entrada) em `[EBP - 0x14]` (variável local `this`).
3.  **Prepara RTTI:** Carrega endereço de `DAT_1012aca8` em `[EBP - 0x10]` (variável local `pTypeInfo`).
4.  **Registro de Tipo:** Chama `FUN_1009b5b7(&pTypeInfo)` para associar info de tipo ao objeto.
5.  **Recupera Argumento:** Lê parâmetro da stack `[EBP + 8]` -> `puVar1` (`pFlagOrType`).
6.  **Flag SEH/State:** Zera `[EBP - 4]` (comum para estado de construtor em SEH `__ehstate__`).
7.  **Copia Dado Membro:** **`*(undefined1 *)(this + 0xC) = *pFlagOrType;`** Copia o primeiro byte do argumento para offset `0xC` do objeto.
8.  **Init Subsistema:** Chama `FUN_10001fd0(0)`.
9.  **Registro Global/Lista:** Chama `FUN_10001e54(pFlagOrType, 0, DAT_10100440)`.
10. **Restaura SEH:** Restaura `ExceptionList` do frame anterior (`[EBP - 0xC]`).
11. **Seta VTable:** **`*this = &PTR_FUN_10100cb8;`** Define a vtable (polimorfismo).
12. **Retorno:** Retorna `this` em `EAX` (`extraout_ECX`).

---

### 6. Pseudocódigo Limpo (Estilo C++)

```cpp
// Inferência: Construtor da classe base Entity (ou similar) do Blitz3D
// Convenção: thiscall (this em ECX), 1 argumento na stack.

// Globals (Endereços originais mantidos)
extern void *PTR_FUN_10100cb8;      // vtable da classe
extern void *DAT_1012aca8;          // TypeInfo / RTTI descriptor
extern int  DAT_10100440;           // Contexto global / Handle do device
extern void *ExceptionList;         // MSVC SEH Head

// Forward declarations das rotinas internas
void Runtime_BaseInit();                    // FUN_10099a6c
void RTTI_Register(void **ppTypeInfo);      // FUN_1009b5b7
void Subsys_InitOrLog(int flag);            // FUN_10001fd0
void Manager_RegisterEntity(void *pData, int zero, int context); // FUN_10001e54

// Estrutura inferida do objeto (parcial)
struct Entity {
    void **vptr;        // +0x00
    // ... campos desconhecidos +0x04 a +0x0B ...
    unsigned char flags_or_type; // +0x0C (offset 3 * 4)
    // ...
};

Entity *__thiscall Entity__Constructor(Entity *this, unsigned char *pFlagOrType)
{
    // 1. Init base runtime / SEH Frame
    Runtime_BaseInit(); // FUN_10099a6c

    // 2. Setup RTTI
    void *pTypeInfo = &DAT_1012aca8;
    RTTI_Register(&pTypeInfo); // FUN_1009b5b7

    // 3. Estado construtor (SEH unwind state)
    // __ehstate__ = 0; // [EBP-4] = 0

    // 4. Inicialização de membro específico
    // Copia byte do argumento para offset 0xC (this+3)
    this->flags_or_type = *pFlagOrType; 

    // 5. Chamadas de inicialização de subsistemas/registro
    Subsys_InitOrLog(0); // FUN_10001fd0(0)
    
    // Registra entidade no manager global (scene graph, lista de render, etc)
    // Args: ponteiro para o byte lido, 0, contexto global DAT_10100440
    Manager_RegisterEntity(pFlagOrType, 0, DAT_10100440); // FUN_10001e54

    // 6. Restaura SEH Exception List (epílogo manual)
    ExceptionList = *(void **)&__saved_exception_list; // [EBP-0xC]

    // 7. Define VTable (Polimorfismo)
    this->vptr = &PTR_FUN_10100cb8;

    return this;
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D:** A sequência `Runtime_Init -> RTTI_Register -> MemberInit -> SubsysCall -> ManagerRegister -> VTableSet` é extremamente característica dos construtores de `TEntity`, `TMesh`, `TPivot` ou `TBrush` no engine Blitz3D (BBB3D).
*   **Offset `0xC`:** Geralmente armazena `type_id`, `render_flags` ou `entity_state` inicial.
*   **`DAT_10100440`:** Frequentemente é o handle do dispositivo Direct3D (`IDirect3DDevice9*`) ou o ponteiro para o `TGraphics` context global.
*   **SEH Manual:** A manipulação direta de `ExceptionList` e `[EBP-4]`/`[EBP-0xC]` indica compilação com `/EHsc` (C++ Exceptions) otimizada ou naked function onde o compilador expõe o prolog/epilog SEH.