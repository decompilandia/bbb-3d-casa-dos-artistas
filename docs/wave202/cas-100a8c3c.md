# Relatório de Análise: `FUN_100a8c3c`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100A8C3C`
*   **Assinatura:** `byte FUN_100a8c3c(uint param_1)`
*   **Nome Provável:** `Entity_CheckFlag_Active` ou `Entity_IsFlagSet_0x40` (inferência)
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), parâmetro em registrador/pilha (`param_1`).

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint` | Índice/ID da entidade a ser verificada (provavelmente `entity_index` ou `handle`). |

## 3. Variáveis Globais e Estruturas (Offsets)

### `DAT_1016a5a0` (Endereço: `0x1016A5A0`)
*   **Tipo:** `uint` (ou `int`)
*   **Significado:** Contador global do número total de entidades válidas/alocadas ou limite superior do array de entidades (`g_entityCount` ou `g_maxEntities`) (inferência).
*   **Uso:** Verificação de limite superior (`bounds check`).

### `DAT_1016a4a0` (Endereço: `0x1016A4A0`)
*   **Tipo:** `uint *` (Array de ponteiros para `uint` / `void **`)
*   **Significado:** Tabela de páginas/blocos do pool de entidades (`g_entityPoolPages` ou `g_entityDirectory`) (inferência).
*   **Organização:** Array onde cada entrada aponta para um bloco contíguo de estruturas de entidade.
*   **Indexação:** `param_1 >> 5` (divisão por 32). Cada página contém **32 entidades**.

### Estrutura da Entidade (Inferida: `Entity` ou `TEntity`)
*   **Tamanho do Stride:** `0x24` bytes (36 bytes decimais).
*   **Offset do Campo Alvo:** `+ 0x4` (4 bytes após o início da estrutura).
*   **Campo Alvo:** `byte` (provavelmente `flags` ou `status_flags`).
*   **Bit Testado:** `0x40` (Bit 6).

**Layout Parcial da Estrutura (Inferência):**
```c
struct Entity { // Size: 0x24
    // Offset 0x00: Desconhecido (4 bytes - possivelmente vtable, next pointer, ou type ID)
    uint field_0x00; 
    // Offset 0x04: Flags de status
    byte flags;       // Bit 0x40 verificado aqui
    byte padding_0x05[3]; // Padding para alinhamento ou outros bytes de flags
    // Offset 0x08 .. 0x23: Demais campos (posição, mesh, etc.)
    byte data[0x1C]; 
};
```

## 4. Passo a Passo (Lógica da Função)

1.  **Validação de Índice (Bounds Check):**
    *   Compara `param_1` (índice da entidade) com `DAT_1016a5a0` (total de entidades/limite).
    *   Se `param_1 >= DAT_1016a5a0`: Índice inválido/fora do range.
    *   **Retorna `0` (Falso).**

2.  **Cálculo de Endereço da Entidade (Two-Level Lookup):**
    *   **Seleção da Página:** Calcula `page_index = param_1 >> 5` (equivalente a `param_1 / 32`).
    *   **Base da Página:** Obtém ponteiro base da página: `page_base = DAT_1016a4a0[page_index]`.
    *   **Índice Local:** Calcula `local_index = param_1 & 0x1F` (equivalente a `param_1 % 32`).
    *   **Offset na Página:** Calcula `offset = 4 + local_index * 0x24`.
        *   `+4`: Pula os primeiros 4 bytes da estrutura (offset do campo `flags`).
        *   `* 0x24`: Stride da estrutura (36 bytes).
    *   **Endereço Final:** `flag_ptr = page_base + offset`.

3.  **Leitura e Teste de Flag:**
    *   Lê `byte` em `flag_ptr`.
    *   Aplica máscara bitwise `AND` com `0x40` (Bit 6).
    *   **Retorna** resultado (não-zero = True/Setado, zero = False/Limpo).

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** identificada no corpo da função. É uma rotina de acesso a memória pura (leaf function).

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Endereços originais mantidos para referência)
extern uint g_entityCount;        // DAT_1016a5a0
extern Entity** g_entityPages;    // DAT_1016a4a0 (Array de ponteiros para blocos de 32 entidades)

// Estrutura inferida (Tamanho 0x24, Flag em offset 0x4)
typedef struct Entity {
    uint   field_0x0;   // Offset 0x00
    byte   flags;       // Offset 0x04 - Bit 0x40 verificado
    byte   _pad[3];     // Offset 0x05-0x07
    byte   data[0x1C];  // Offset 0x08-0x23 (Restante da struct)
} Entity; // Size = 0x24

/**
 * Verifica se a flag 0x40 (Bit 6) está setada na entidade 'index'.
 * Comum para flags de: Ativo, Visível, Colidível, ou "Marked for Deletion" (inferência).
 * 
 * @param index Índice global da entidade (0 a g_entityCount-1).
 * @return 1 (True) se flag setada, 0 (False) se limpa ou índice inválido.
 */
bool Entity_CheckFlag_0x40(uint index) 
{
    // 1. Bounds Check
    if (index >= g_entityCount) {
        return false;
    }

    // 2. Two-Level Array Indexing (Page + Offset)
    // Cada página comporta 32 entidades (0x20).
    uint page_index   = index >> 5;        // index / 32
    uint local_index  = index & 0x1F;      // index % 32
    
    Entity* page_base = g_entityPages[page_index];
    
    // Calcula endereço do byte 'flags' (offset 0x4 dentro da struct)
    // Stride = 0x24 (36 bytes)
    byte* flag_ptr = (byte*)page_base + 0x4 + (local_index * 0x24);

    // 3. Test Bit 0x40 (Bit 6)
    return (*flag_ptr & 0x40) != 0;
}
```