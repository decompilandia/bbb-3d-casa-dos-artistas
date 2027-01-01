# Relatório de Análise: `FUN_100c3b8d`

## 1. Nome Provável
**`InicializarArrayEntidades`** ou **`ResetarPoolObjetos`** (inferência)

## 2. Parâmetros
**Nenhum** (`void`). A função opera exclusivamente sobre uma região de memória global estática.

## 3. Análise Passo a Passo

1.  **Inicialização de Índice e Ponteiro**:
    *   `iVar2` (contador/ID) inicia em `0`.
    *   `puVar1` (ponteiro de trabalho) aponta para o endereço base **`0x10133A64`** (`DAT_10133a64`).

2.  **Loop de Inicialização (`do-while`)**:
    *   O loop itera enquanto o ponteiro `puVar1` for menor que **`0x10137D04`**.
    *   **Cálculo do Tamanho do Array**:
        *   Tamanho total da região: `0x10137D04 - 0x10133A64 = 0x42A0` bytes (`17056` bytes).
        *   Incremento do ponteiro por iteração: `0xA4` * 4 = `0x290` bytes (`656` bytes).
        *   Número de elementos: `0x42A0 / 0x290 = 26` elementos.
    *   **Operações por Elemento (Escrita relativa a `puVar1`)**:
        1.  `puVar1[-0x9E]` (Offset `-0x278`): Escrita de **`0xFFFFFFFF`** (-1 signed). Provavelmente **ID único / Handle / Índice de textura inválido**.
        2.  `puVar1[0]` (Offset `0`): Escrita de **`0`**. Provavelmente **Ponteiro para objeto/entidade (NULL)** ou **Flags de estado**.
        3.  `puVar1[1]` (Offset `+4`, `undefined1`): Escrita de **`0`** (byte). Provavelmente **Flag booleana (ativo/visível/tipo)**.
        4.  `puVar1[-0x9F]` (Offset `-0x27C`): Escrita do valor de **`iVar2`** (0 a 25). Provavelmente **Índice do slot / ID interno do pool**.
    *   **Avanço**: `puVar1` avança `0xA4` `undefined4` (656 bytes). `iVar2` incrementa.

3.  **Retorno**: Fim da função.

## 4. Globais e Estruturas (Offsets)

### Global Base: `DAT_10133a64` (`0x10133A64`)
**Array Global de 26 Slots** (Tamanho total: `0x42A0` bytes).

### Estrutura do Elemento (`STRUCT_POOL_SLOT`) - Tamanho: `0x290` bytes (656 bytes)
*Base do elemento = `puVar1` no momento da escrita.*

| Offset (Relativo à Base do Slot) | Offset (Absoluto Ex: Slot 0) | Tipo | Valor Inicial | Significado Provável (inferência) |
| :--- | :--- | :--- | :--- | :--- |
| **`-0x27C`** (`-636`) | `0x101337E8` | `int` (4 bytes) | `iVar2` (0..25) | **`slotIndex` / `poolID`**: Identificador numérico do slot no pool. |
| **`-0x278`** (`-632`) | `0x101337EC` | `int` (4 bytes) | `0xFFFFFFFF` | **`objectHandle` / `textureID` / `entityPtr`**: Handle inválido (-1) indicando slot vago. |
| ... | ... | *Preenchimento / Outros campos* | *Não inicializados aqui* | *A estrutura tem 656 bytes; apenas 3 campos são tocados.* |
| **`0x000`** | `0x10133A64` | `int` / `void*` (4 bytes) | `0` (NULL) | **`pEntity` / `pData` / `flags`**: Ponteiro principal para dados da entidade (NULL = vazio). |
| **`0x004`** | `0x10133A68` | `char` / `bool` (1 byte) | `0` (FALSE) | **`bActive` / `bUsed` / `type`**: Flag de estado (byte). |

> **Nota**: A estrutura real provavelmente começa em `0x101337E8` (base do slot - `0x27C`). O ponteiro `puVar1` aponta para o meio da estrutura (offset `+0x27C` da base real), facilitando o acesso a campos específicos.

## 5. Chamadas Importantes
**Nenhuma**. Função puramente de inicialização de memória (memset/manual loop).

## 6. Pseudocódigo Limpo (C Style)

```c
// Endereço base do array global (inferido: início do primeiro slot + 0x27C)
#define POOL_ARRAY_BASE_PTR  ((StructPoolSlot*)0x10133A64) 
#define POOL_MAX_SLOTS       26
#define SLOT_STRIDE          0x290 // 656 bytes

// Estrutura inferida baseada nos offsets de escrita (-0x27C, -0x278, 0, +4)
typedef struct StructPoolSlot {
    // Início real da struct estaria em (this - 0x27C)
    char    _padding_before[0x278]; // Offset 0x000 - 0x277
    
    int     slotIndex;              // Offset -0x27C (escrito por último no loop)
    int     objectHandle;           // Offset -0x278 (inicializado com -1)
    
    char    _padding_mid[0x274];    // Offset -0x274 até -0x4
    
    void*   pEntityData;            // Offset 0x000 (inicializado com NULL)
    uint8_t bActiveFlag;            // Offset 0x004 (inicializado com 0)
    // ... resto da struct até completar 0x290 bytes
} StructPoolSlot;

// Nome inferido: InicializarPoolEntidades
void InicializarPoolEntidades(void)
{
    int i;
    StructPoolSlot* pSlot = POOL_ARRAY_BASE_PTR;

    for (i = 0; i < POOL_MAX_SLOTS; i++)
    {
        // Escrita nos offsets negativos (campos de ID/Handle no topo da struct lógica)
        pSlot->slotIndex    = i;           // puVar1[-0x9F] = iVar2
        pSlot->objectHandle = -1;          // puVar1[-0x9E] = 0xFFFFFFFF
        
        // Escrita nos offsets base (ponteiro de dados e flag)
        pSlot->pEntityData  = NULL;        // *puVar1 = 0
        pSlot->bActiveFlag  = 0;           // *(undefined1*)(puVar1 + 1) = 0

        // Avança para o próximo slot (stride 0xA4 dwords = 0x290 bytes)
        pSlot = (StructPoolSlot*)((uintptr_t)pSlot + SLOT_STRIDE);
    }
}
```