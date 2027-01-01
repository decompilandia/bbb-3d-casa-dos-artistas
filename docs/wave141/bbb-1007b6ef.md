## Relatório de Análise: `FUN_1007b6ef`

### 1. Informações Gerais
*   **Endereço:** `0x1007B6EF`
*   **Nome Provável:** `CreateEntity` / `Entity_Create` / `InitEntityFromTemplate` (inferência)
*   **Convenção de Chamada:** `__cdecl` (sem parâmetros visíveis, retorna `int`/`bool`)
*   **Retorno:** `1` (Sucesso) / `0` (Falha)

---

### 2. Parâmetros
*   **Nenhum parâmetro explícito** detectado na assinatura.
*   **Dependências Implícitas (Globais):**
    *   `DAT_100d1194`: Função fábrica/alocador de ID/Handle base.
    *   `DAT_100d1190`: Função de inicialização específica do tipo de entidade.
    *   `DAT_100d118c`: Função geradora de ID único / Contador global.
    *   `DAT_100e56a8`: Variável global para armazenar handle/ID temporário.
    *   `DAT_10080cfc`: Alocador de memória (provavelmente `malloc` wrapper).
    *   `FUN_1007abee`: Rotina de preparação/limpeza de estado pré-criação.
    *   `FUN_1007b761`: Rotina de pós-inicialização / vinculação à cena/mundo.

---

### 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- |
| `DAT_100e56a8` | `int` (Global) | Armazena o **Handle/ID Base** retornado pela fábrica (`DAT_100d1194`). Valor `-1` indica falha. |
| `DAT_100d1194` | `int (*)(void)` (Function Ptr) | **Factory Base**: Cria o recurso base (ex: mesh, pivot, buffer) e retorna handle. |
| `DAT_100d1190` | `int (*)(int, void*)` (Function Ptr) | **Inicializador Específico**: Recebe o handle base e o ponteiro da struct alocada. Retorna `!= 0` em sucesso. |
| `DAT_100d118c` | `int (*)(void)` (Function Ptr) | **Gerador de ID Único**: Retorna ID sequencial/único para a nova entidade. |
| `DAT_10080cfc` | `void* (*)(int, size_t)` (Function Ptr) | **Alocador**: `FUN_10080cfc(1, 0x74)` aloca **116 bytes (0x74)**. Flag `1` sugere pool específico ou flags de debug/zero-fill. |
| `FUN_1007abee` | `void (*)(void)` | **Pré-Processamento**: Preparação de estado global antes da criação. |
| `FUN_1007b761` | `void (*)(void*)` | **Pós-Processamento**: Registra a entidade no grafo de cena, lista de atualização, etc. |

**Estrutura da Entidade Alocada (Tamanho: 0x74 bytes / 116 bytes):**
*Offsets baseados em escrita direta via `puVar1` (inferência de layout):*

| Offset | Tamanho | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | 4 bytes | `int` / `EntityID` | **Unique ID** (Escrito por `DAT_100d118c`). |
| `+0x04` | 4 bytes | `int` / `Handle` | **Base Handle** (Escrito com `0xFFFFFFFF` / `-1`). Provavelmente handle interno ou índice de pool, invalidado inicialmente ou marcando "não gerenciado pelo sistema base". |
| `+0x08` ... `+0x73` | 104 bytes | `unknown` | Demais campos da entidade (Transform, MeshPtr, Flags, Scripts, etc.) - *Não inicializados explicitamente nesta função*. |

---

### 4. Passo a Passo (Lógica da Função)

1.  **Pré-Condição:** Chama `FUN_1007abee()` para preparar ambiente/estado global.
2.  **Criação Base:** Invoca fábrica global `DAT_100d1194()` para obter um **Handle Base** (`DAT_100e56a8`).
3.  **Validação Handle:** Se handle for `-1` (erro), aborta retornando `0`.
4.  **Alocação Memória:** Aloca **116 bytes (0x74)** via `DAT_10080cfc(1, 0x74)`.
5.  **Validação Alocação:** Se ponteiro nulo, aborta (vaza o handle base? *inferência: provável leak se não houver cleanup automático*).
6.  **Inicialização Específica:** Chama `DAT_100d1190(HandleBase, PtrEntidade)`.
    *   Esta rotina popula a struct (Mesh, Física, Scripts, etc.) usando o handle base.
    *   Se falhar (`ret == 0`), aborta (vaza memória alocada? *inferência: provável leak*).
7.  **Pós-Inicialização:** Chama `FUN_1007b761(PtrEntidade)` para registrar no mundo/cena.
8.  **Atribuição de Identidade:**
    *   Gera **Unique ID** via `DAT_100d118c()` -> Escreve em `Entidade[0x00]`.
    *   Escreve `0xFFFFFFFF` (-1) em `Entidade[0x04]` (Handle Interno/Pool Index).
9.  **Sucesso:** Retorna `1`.

---

### 5. Chamadas Importantes (Call Graph)

```text
FUN_1007b6ef
 ├── FUN_1007abee()                          ; Setup Global
 ├── DAT_100d1194() -> HandleBase            ; Factory Base (Global Ptr)
 ├── DAT_10080cfc(1, 0x74) -> PtrEntidade    ; Alloc (116 bytes)
 ├── DAT_100d1190(HandleBase, PtrEntidade)   ; Init Específico (Virtual/Callback)
 ├── FUN_1007b761(PtrEntidade)               ; Registro no Mundo/Cena
 └── DAT_100d118c() -> UniqueID              ; Gerador ID Global
```

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Typedefs inferidos para clareza
typedef int (*FactoryFunc_t)(void);
typedef int (*InitEntityFunc_t)(int baseHandle, void* entityStruct);
typedef int (*GenIDFunc_t)(void);
typedef void* (*AllocFunc_t)(int poolFlag, size_t size);
typedef void (*PrePostFunc_t)(void);
typedef void (*RegisterEntityFunc_t)(void* entityStruct);

// Globais (Endereços originais mantidos)
extern GenIDFunc_t       DAT_100d118c;      // 0x100D118C
extern InitEntityFunc_t  DAT_100d1190;      // 0x100D1190
extern FactoryFunc_t     DAT_100d1194;      // 0x100D1194
extern AllocFunc_t       DAT_10080cfc;      // 0x10080CFC
extern int               DAT_100e56a8;      // 0x100E56A8 (Temp Handle)

extern PrePostFunc_t     FUN_1007abee;      // 0x1007ABEE
extern RegisterEntityFunc_t FUN_1007b761;   // 0x1007B761

// Struct da Entidade (Inferida, Tamanho 0x74)
typedef struct Entity_s {
    int unique_id;        // +0x00
    int internal_handle;  // +0x04 (Setado para -1 aqui)
    // char padding[0x6C]; // +0x08 até +0x73 (Restante da struct)
} Entity_t;

int Entity_Create(void)
{
    Entity_t* pEntity = NULL;
    int baseHandle = -1;

    // 1. Preparação global (ex: lock, frame reset, pool prep)
    FUN_1007abee();

    // 2. Cria recurso base (Mesh, Pivot, Buffer) via Factory
    baseHandle = DAT_100d1194();
    DAT_100e56a8 = baseHandle; // Salva em global (legado/debug/outra thread?)

    if (baseHandle == -1) {
        return 0; // Falha na factory base
    }

    // 3. Aloca struct da entidade (116 bytes)
    // Flag '1' sugere pool específico ou zero-fill
    pEntity = (Entity_t*)DAT_10080cfc(1, sizeof(Entity_t)); // 0x74
    if (pEntity == NULL) {
        // INFRACAO: Handle 'baseHandle' não é liberado aqui (possível leak)
        return 0;
    }

    // 4. Inicialização específica do tipo (Polimorfismo via Function Pointer)
    // Preenche pEntity com dados derivados do baseHandle
    if (DAT_100d1190(baseHandle, pEntity) == 0) {
        // INFRACAO: Memória 'pEntity' não é liberada (possível leak)
        // INFRACAO: 'baseHandle' não é liberado
        return 0;
    }

    // 5. Registra entidade no sistema vivo (Scene Graph, Update List, etc.)
    FUN_1007b761(pEntity);

    // 6. Finaliza identidade da entidade
    pEntity->unique_id      = DAT_100d118c(); // ID Global Único
    pEntity->internal_handle = -1;            // 0xFFFFFFFF (Marcador: não gerenciado por pool interno? / Inválido)

    return 1; // Sucesso
}
```

---

### 7. Observações e Riscos (Inferências)

1.  **Gerenciamento de Erros (Leaks):** Em **dois** caminhos de falha (Alocação falha / Init Específico falha), a função retorna `0` sem liberar o `baseHandle` obtido no passo 2 nem a memória `pEntity` (no segundo caso). Se `DAT_100d1194` aloca recursos (handles de GPU, índices de array), há **vazamento de recursos garantido** nesses caminhos.
2.  **Uso de Global `DAT_100e56a8`:** O handle base é salvo em uma variável global antes de ser passado para `DAT_100d1190`. Isso sugere:
    *   Código legado single-threaded.
    *   `DAT_100d1190` (ou callbacks dentro dele) pode acessar essa global em vez de receber o parâmetro.
    *   **Não é thread-safe.**
3.  **Tamanho da Struct (0x74):** 116 bytes é um tamanho comum para entidades Blitz3D contendo: Matrix 4x4 (64b) + Vec3 Pos/Scale/Rot (36b) + Ponteiros/Flags (16b) ≈ 116b. O offset `+0x04` sendo setado como `-1` sugere que o campo `+0x00` é o ID lógico do jogo e `+0x04` é um índice de array/pool interno que ainda não foi atribuído (ou a entidade não reside em pool contíguo).
4.  **Polimorfismo:** O trio de function pointers em `0x100D118C/90/94` forma uma **vtable simplificada** ou tabela de fábrica por tipo de entidade, registrada globalmente em outro local (provavelmente `EntityType_Register` ou similar).