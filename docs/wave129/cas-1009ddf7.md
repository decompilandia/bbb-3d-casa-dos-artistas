## Relatório de Análise: `FUN_1009ddf7`

### 1. Nome Provável
**`Cleanup_EntityList_And_CoreObjects`** (inferência)  
*Função responsável por iterar sobre uma lista global de entidades/objetos, liberando os genéricos via callback e destruindo explicitamente 4 objetos "core" reservados no final da lista.*

---

### 2. Parâmetros
**Nenhum** (`void`).  
Opera exclusivamente sobre estado global.

---

### 3. Passo a Passo
1.  **Carrega Ponteiros Globais**: Obtém o ponteiro para a função de liberação genérica (`DAT_10100130`) e o endereço base da tabela de ponteiros de entidades (`DAT_101145a0`).
2.  **Itera Tabela Principal (`0x101145A0` a `0x1011465F`)**:
    *   Percorre a array de ponteiros (`ppuVar2++`).
    *   **Filtros de Exclusão**: Pula entradas nulas (`*ppuVar2 == 0`) e **4 slots específicos reservados** (endereços `0x101145E4`, `0x101145D4`, `0x101145C4`, `0x101145A4`).
    *   **Ação por Entrada Válida**:
        1.  Chama a função de liberação genérica (`DAT_10100130`) passando o ponteiro do objeto (`*ppuVar2`).
        2.  Chama `FUN_1009a7ab` (destruidor específico/liberação de memória) passando o mesmo ponteiro.
3.  **Limpeza Explícita dos Objetos "Core"**: Após o loop, chama a função de liberação genérica (`DAT_10100130`) **apenas** para os 4 ponteiros reservados pulados no loop (ordem: `0x101145C4`, `0x101145D4`, `0x101145E4`, `0x101145A4`). *Nota: `FUN_1009a7ab` **não** é chamada para estes.*

---

### 4. Globais e Estruturas (Offsets)

| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| **`0x10100130`** | `DAT_10100130` | `void (*)(void*)` | **Callback Global de Liberação/Shutdown** (ex: `Entity_Free` ou `Object_Delete`). Aponta para código em `0x1009ddf7` (inferência: rotina de cleanup de entidade Blitz3D). |
| **`0x101145A0`** | `DAT_101145a0` | `void* [N]` | **Array Global de Ponteiros de Entidades/Objetos** (Tabela Principal). Base da iteração. |
| **`0x101145A4`** | `PTR_DAT_101145a4` | `void*` | **Slot Reservado #1** (Provavelmente: Câmera Principal, Player Root, ou Sistema de Partículas). |
| **`0x101145C4`** | `PTR_DAT_101145c4` | `void*` | **Slot Reservado #2** (Provavelmente: Cena/World Root, ou Gerenciador de Colisão). |
| **`0x101145D4`** | `PTR_DAT_101145d4` | `void*` | **Slot Reservado #3** (Provavelmente: Interface/HUD Root, ou Gerenciador de Áudio). |
| **`0x101145E4`** | `PTR_DAT_101145e4` | `void*` | **Slot Reservado #4** (Provavelmente: Light Root, ou Sistema de IA). |
| **`0x10114660`** | *(Limite do Loop)* | `void**` | **Fim da Tabela** (`0x101145A0 + 0xC0` = 192 bytes = **48 slots** de 4 bytes). |

**Estrutura da Tabela (inferência):**
```c
// Tamanho total: 0xC0 bytes (192 bytes) -> 48 entradas
struct GlobalEntityTable {
    void* pReserved_Slot1;        // 0x101145A4 (Índice 1)
    void* pGenericEntities[46];   // 0x101145A8 .. 0x101145FC (Índices 2..47)
    void* pReserved_Slot2;        // 0x101145C4 (Índice 9)  -- Nota: Offsets não lineares no código original sugerem índices fixos específicos
    void* pReserved_Slot3;        // 0x101145D4 (Índice 13)
    void* pReserved_Slot4;        // 0x101145E4 (Índice 17)
    // ... preenchimento até 0x10114660
};
*Observação: Os offsets dos reservados (A4, C4, D4, E4) não são contíguos no início, indicando índices fixos hardcoded (1, 9, 13, 17 aprox) dentro dos 48 slots.*
```

---

### 5. Chamadas Importantes

| Endereço | Nome | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| **`DAT_10100130`** | `Entity_Free_Callback` (inferência) | `cdecl` | **Desinicializa/Desanexa** a entidade do motor (remove da cena, listas de render, física). Chamada para **TODOS** objetos (genéricos + reservados). |
| **`FUN_1009a7ab`** | `Entity_Destroy_Memory` (inferência) | `cdecl` | **Libera memória** da estrutura da entidade (`free`/`bbMemFree`). Chamada **APENAS** para objetos genéricos (não reservados). |

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Renomeados para clareza)
typedef void (*EntityFreeFunc_t)(void* entityPtr);
typedef void (*EntityDestroyFunc_t)(void* entityPtr);

EntityFreeFunc_t  g_pEntityFreeCallback  = (EntityFreeFunc_t)0x10100130; // DAT_10100130
EntityDestroyFunc_t g_pEntityDestroyFunc = (EntityDestroyFunc_t)FUN_1009a7ab;

// Tabela Global de Entidades (48 slots = 0xC0 bytes)
#define ENTITY_TABLE_BASE   ((void**)0x101145A0)
#define ENTITY_TABLE_END    ((void**)0x10114660)

// Slots Reservados (Hardcoded addresses)
void* g_pReserved_Core_1 = (void*)0x101145A4; // PTR_DAT_101145a4
void* g_pReserved_Core_2 = (void*)0x101145C4; // PTR_DAT_101145c4
void* g_pReserved_Core_3 = (void*)0x101145D4; // PTR_DAT_101145d4
void* g_pReserved_Core_4 = (void*)0x101145E4; // PTR_DAT_101145e4

// Array de exclusão para busca rápida (otimização de legibilidade)
void* g_reservedSlots[4] = {
    g_pReserved_Core_1,
    g_pReserved_Core_2,
    g_pReserved_Core_3,
    g_pReserved_Core_4
};

bool IsReservedSlot(void** slotPtr) {
    // Verifica se o ENDEREÇO DO PONTEIRO (slotPtr) corresponde a um slot reservado
    for (int i = 0; i < 4; i++) {
        if (slotPtr == (void**)g_reservedSlots[i]) return true;
    }
    return false;
}

void Cleanup_EntityList_And_CoreObjects(void)
{
    void** ppCurrentSlot = ENTITY_TABLE_BASE;

    // 1. Loop Principal: Limpa entidades genéricas (não reservadas e não nulas)
    while (ppCurrentSlot < ENTITY_TABLE_END)
    {
        void* pEntity = *ppCurrentSlot;

        // Condição: Existe entidade? E o slot NÃO é um dos 4 reservados?
        if (pEntity != NULL && !IsReservedSlot(ppCurrentSlot))
        {
            // Passo A: Notifica motor (Remove da cena, listas, etc)
            g_pEntityFreeCallback(pEntity);

            // Passo B: Libera memória da struct da entidade
            g_pEntityDestroyFunc(pEntity);
            
            // Nota: O ponteiro na tabela NÃO é zerado aqui (dangling pointer na tabela global).
        }

        ppCurrentSlot++;
    }

    // 2. Limpeza Explícita dos Objetos "Core" (Ordem Específica: 2, 3, 4, 1)
    // Apenas o callback de engine é chamado. Memória NÃO é liberada via FUN_1009a7ab.
    // Inferência: São objetos singleton gerenciados estaticamente ou pelo motor.
    
    g_pEntityFreeCallback(g_pReserved_Core_2); // 0x101145C4
    g_pEntityFreeCallback(g_pReserved_Core_3); // 0x101145D4
    g_pEntityFreeCallback(g_pReserved_Core_4); // 0x101145E4
    g_pEntityFreeCallback(g_pReserved_Core_1); // 0x101145A4
}
```

---

### 7. Observações Finais (Inferências)
1.  **Dupla Fase de Liberação**: O padrão `Callback + Destroy` é típico de **Blitz3D**: `FreeEntity` (remove do mundo) seguido de `Delete`/`Free` (libera RAM). Aqui, objetos "Core" recebem apenas `FreeEntity`.
2.  **Slots Fixos**: A exclusão de endereços específicos da tabela (`0x101145A4`, `0x101145C4`, etc.) indica **índices fixos** para sistemas globais (Câmera, Mundo, UI, Luzes), não alocados dinamicamente no pool genérico.
3.  **Ordem Final Invertida**: A limpeza final chama os reservados na ordem `C4, D4, E4, A4` (índices ~9, 13, 17, 1), diferente da ordem de memória. Sugere dependências de shutdown (ex: Mundo deve morrer antes da Câmera).
4.  **Tabela Suja**: A função **não zera** `*ppCurrentSlot` após `FUN_1009a7ab`. Se esta rotina for chamada duas vezes, haverá *double-free* nos objetos genéricos. Provavelmente chamada apenas uma vez no `Game_Shutdown`.