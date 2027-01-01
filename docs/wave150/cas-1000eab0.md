## Relatório de Análise: `FUN_1000eab0`

### 1. Nome Provável
`EntityList_Add` ou `List_InsertItem` (inferência)
*Contexto: Insere um registro de 3 DWORDs (provavelmente coordenadas X, Y, Z ou ponteiros) em um array indexado dentro de uma estrutura gerenciadora (lista/pool de entidades), atualizando o índice mínimo (`minIndex`) e um contador de tamanho (`count`).*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `pManager` | Ponteiro para a estrutura gerenciadora da lista (offset base). |
| `param_2` | `int` | `index` | Índice (slot) onde o item será escrito. |
| `param_3` | `undefined4` | `val0` | Valor 1 do registro (ex: coordenada X ou ponteiro). |
| `param_4` | `undefined4` | `val1` | Valor 2 do registro (ex: coordenada Y ou ponteiro). |
| `param_5` | `undefined4` | `val2` | Valor 3 do registro (ex: coordenada Z ou ponteiro). |

*Convenção de chamada: `__cdecl` / `__stdcall` (5 args via stack/registers típicos x86).*

---

### 3. Passo a Passo (Lógica de Alto Nível)
1.  **Calcula endereço do slot:** `slotAddr = pManager->arrayBase + (index * 0x40)`.
    *   Tamanho do stride = **0x40 bytes (64 bytes)** por elemento.
    *   Escreve apenas os **primeiros 12 bytes (3 DWORDs)** do slot.
2.  **Escreve dados:** Armazena `val0`, `val1`, `val2` nos offsets `+0`, `+4`, `+8` do slot.
3.  **Atualiza índice mínimo (`minIndex`):** Se `index < pManager->minIndex`, atualiza `minIndex = index`.
    *   Usado para otimizar varreduras (iterar apenas slots válidos).
4.  **Incrementa contador (`count`):** Incrementa o inteiro localizado em `pManager->countPtr + 4`.
    *   Ponteiro para contador armazenado em `pManager + 0x48`.

---

### 4. Globais / Estruturas (Offsets Relativos a `param_1`)

| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x1C` | `int *` | `arrayBase` | Base do array de slots (cada slot = 0x40 bytes). |
| `+0x40` | `int` | `minIndex` | Menor índice ocupado atualmente (inicializado com valor alto). |
| `+0x48` | `int *` | `pCounterStruct` | Ponteiro para estrutura externa contendo o contador. |
| `+0x04` (via `pCounterStruct`) | `int` | `count` | Contador total de itens na lista (incrementado a cada inserção). |

**Estrutura Inferida do Gerenciador (`Manager`):**
```c
struct Manager {        // Tamanho mínimo: 0x4C bytes
    // ... outros campos (0x00 - 0x1B) ...
    void*   arrayBase;  // +0x1C
    int     minIndex;   // +0x40
    int*    pCounterStruct; // +0x48 -> aponta para struct { ...; int count; } (count em +4)
};
```

**Estrutura do Slot (Elemento do Array):**
```c
struct Slot {           // Tamanho: 0x40 bytes (64 bytes)
    DWORD   data[3];    // +0x00: val0, val1, val2 (escritos por esta função)
    BYTE    pad[0x34];  // +0x0C - 0x3F: Não tocados (provavelmente estado, flags, next/prev, etc.)
};
```

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo da função.*
*   Operações puramente aritméticas e de memória (escrita em array, atualização de variáveis de controle).

---

### 6. Pseudocódigo Limpo (C)

```c
// Inferência: Estrutura do contador apontada por Manager+0x48
typedef struct {
    int unknown_0;      // +0x00
    int count;          // +0x04  <-- Incrementado aqui
} CounterStruct;

// Inferência: Estrutura principal do Gerenciador (param_1)
typedef struct {
    char        padding_0[0x1C]; // 0x00
    Slot*       arrayBase;       // 0x1C
    char        padding_1[0x20]; // 0x20 - 0x3F
    int         minIndex;        // 0x40
    CounterStruct* pCounter;     // 0x48
} Manager;

// Inferência: Slot do array (Stride 0x40)
typedef struct {
    DWORD values[3];    // 0x00 - 0x0B (Escritos: param_3, 4, 5)
    char  reserved[0x34]; // 0x0C - 0x3F
} Slot;

/**
 * Insere um item (3 DWORDs) em um índice específico da lista gerenciada.
 * Atualiza o índice mínimo válido e o contador global de itens.
 *
 * @param pMgr     Ponteiro para o gerenciador (Manager*)
 * @param index    Índice do slot alvo
 * @param val0     DWORD 1 (ex: X / Ptr)
 * @param val1     DWORD 2 (ex: Y / Ptr)
 * @param val2     DWORD 3 (ex: Z / Ptr)
 */
void EntityList_Add(Manager* pMgr, int index, DWORD val0, DWORD val1, DWORD val2)
{
    // 1. Calcula ponteiro para o slot (stride 0x40)
    Slot* pSlot = &pMgr->arrayBase[index];

    // 2. Escreve os 3 valores (primeiros 12 bytes do slot)
    pSlot->values[0] = val0;
    pSlot->values[1] = val1;
    pSlot->values[2] = val2;

    // 3. Atualiza minIndex (otimização para iteração)
    if (index < pMgr->minIndex) {
        pMgr->minIndex = index;
    }

    // 4. Incrementa contador global (via ponteiro indireto +0x48 -> +0x04)
    // *(int*)(*(int*)(pMgr + 0x48) + 4) += 1;
    pMgr->pCounter->count++;
}
```