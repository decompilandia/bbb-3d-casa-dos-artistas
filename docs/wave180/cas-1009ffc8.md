# Relatório de Análise: `FUN_1009ffc8`

## 1. Informações Gerais
*   **Endereço:** `0x1009FFC8`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), recebe 1 argumento inteiro em `param_1` (stack/registrador).
*   **Retorno:** `uint` (endereço de estrutura/objeto ou `0` se não encontrado).
*   **Nome Provável:** `FindEntityByAddress` / `GetObjectAtAddress` / `LocateStructInPool` (inferência).
*   **Propósito Geral:** Percorre um array/pool de estruturas globais verificando se o valor `param_1` está contido dentro de um intervalo de `0x100000` (1MB) a partir de um ponteiro base armazenado em cada elemento (offset `+0xC`). Retorna o endereço do elemento encontrado ou 0.

---

## 2. Parâmetros
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Valor alvo (provavelmente um endereço de memória, handle ou ID numérico) a ser buscado dentro dos intervalos gerenciados pelo pool. |

---

## 3. Globais e Estruturas (Offsets)

### Globais Acessadas
| Endereço | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1016A47C` | `DAT_1016a47c` | `uint` / `Struct*` | **Base do Pool/Array:** Ponteiro para o início do array de estruturas a ser iterado. |
| `0x1016A478` | `DAT_1016a478` | `int` / `uint` | **Contagem/Capacidade:** Número total de elementos (slots) no pool. |

### Layout da Estrutura do Elemento (Tamanho: `0x14` bytes / 20 bytes)
O incremento do loop é `0x14`, definindo o stride da estrutura.

| Offset | Tamanho | Tipo Provável | Descrição / Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | 4 bytes | `uint`/`void*` | Desconhecido (não acessado na função). |
| `+0x04` | 4 bytes | `uint`/`void*` | Desconhecido (não acessado na função). |
| `+0x08` | 4 bytes | `uint`/`void*` | Desconhecido (não acessado na função). |
| **`+0x0C`** | **4 bytes** | **`int*` / `uint`** | **`BaseAddress` (inferência):** Ponteiro base lido via `*(int *)(uVar1 + 0xc)`. Usado para calcular a distância até `param_1`. |
| `+0x10` | 4 bytes | `uint`/`void*` | Desconhecido (não acessado na função). |

---

## 4. Lógica Passo a Passo

1.  **Inicialização:** Carrega o ponteiro base do pool (`DAT_1016a47c`) para a variável de iteração `uVar1`.
2.  **Loop Principal:** Entra em um loop `while(true)`.
3.  **Verificação de Fim (Bounds Check):**
    *   Calcula o endereço *após* o último elemento: `Base + Count * 0x14`.
    *   Se `uVar1` (iterador atual) >= `EndAddress`: **Retorna `0`** (Não encontrado / Fim do pool).
4.  **Leitura do Ponteiro Base do Slot:** Lê o `int` armazenado no offset `+0xC` da estrutura atual (`*(int *)(uVar1 + 0xC)`).
5.  **Cálculo de Diferença (Unsigned):** Calcula `param_1 - BasePointerDoSlot`.
    *   *Nota:* A comparação é feita como `uint` (sem sinal). Isso verifica se `param_1` está no intervalo `[BasePointer, BasePointer + 0xFFFFF]`.
6.  **Verificação de Intervalo (Range Check):**
    *   Se a diferença (unsigned) `< 0x100000` (1.048.576 bytes / 1MB): **Match encontrado**. Sai do loop.
    *   Caso contrário: Avança para o próximo slot (`uVar1 += 0x14`) e repete.
7.  **Retorno Sucesso:** Retorna `uVar1` (endereço da estrutura/elemento que contém o intervalo válido).

---

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`) identificada no corpo da função.**
*   Acesso direto à memória global (`MOV` / `CMP` / `SUB`).

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Tamanho do elemento do pool: 0x14 bytes
// Offset do ponteiro base dentro do elemento: 0x0C
// Tamanho do intervalo válido: 0x100000 (1MB)

typedef struct _PoolEntry {
    char    padding_0[0xC];   // Offset 0x00 - 0x0B
    uint32_t BaseAddress;     // Offset 0x0C - Ponteiro base para checagem de range
    char    padding_1[0x8];   // Offset 0x10 - 0x13 (Total 0x14)
} PoolEntry; // (inferência)

// Globais (Endereços fixos do binário)
extern PoolEntry* g_PoolBase;      // 0x1016A47C (DAT_1016a47c)
extern int        g_PoolCount;     // 0x1016A478 (DAT_1016a478)

/**
 * Busca no pool global a estrutura cujo BaseAddress (offset 0xC) 
 * inicia um bloco de 1MB que contém o 'targetAddress'.
 * 
 * @param targetAddress Endereço/Valor alvo a ser localizado.
 * @return Ponteiro para a PoolEntry encontrada, ou NULL (0) se não existir.
 */
PoolEntry* FindEntryContainingAddress(uint32_t targetAddress) 
{
    PoolEntry* current = g_PoolBase;
    PoolEntry* end     = (PoolEntry*)((uintptr_t)g_PoolBase + g_PoolCount * sizeof(PoolEntry));

    while (current < end) 
    {
        // Lê o ponteiro base armazenado no slot atual
        uint32_t slotBase = current->BaseAddress; // *(uint32_t*)((uintptr_t)current + 0xC)

        // Verifica se targetAddress está no range [slotBase, slotBase + 0x100000)
        // A subtração unsigned wrap-around garante a checagem de limites correta.
        if ((targetAddress - slotBase) < 0x100000) 
        {
            return current; // Encontrado
        }

        current++; // Avança 0x14 bytes (sizeof(PoolEntry))
    }

    return NULL; // Não encontrado
}
```

---

## 7. Observações e Inferências Adicionais

*   **Semântica de "Pool de Memória / Arenas" (inferência):** A estrutura sugere um gerenciador de memória onde cada entrada (`PoolEntry`) gerencia uma região contígua de **1MB** (`0x100000`). O campo em `+0xC` seria o endereço base dessa região.
*   **Verificação Unsigned (inferência):** O uso de `uint` na comparação `(param_1 - base) < 0x100000` é a forma padrão em C/C++ de verificar `param_1 >= base && param_1 < base + 0x100000` em uma única instrução, lidando corretamente com *wrap-around* se `param_1 < base` (resultando em um número grande > `0x100000`).
*   **Estrutura Parcial:** Apenas o offset `+0xC` é lido. Os primeiros 12 bytes (`+0x0` a `+0xB`) e os 4 bytes finais (`+0x10` a `+0x13`) não são tocados por esta função. Podem conter flags, contadores de referência, ponteiros para próximo/anterior, ou dados específicos da entidade (inferência).
*   **Ordenação:** A função retorna a **primeira** entrada que satisfaz a condição. Se houver sobreposição de ranges (o que seria inválido para um allocator padrão), a de menor índice vence.
*   **Contexto Blitz3D (inferência):** Em engines baseados em Blitz3D (BBB3D), isso pode corresponder à busca de uma `TEntity`, `TMesh`, `TTexture` ou bloco de memória customizado a partir de um handle/ponteiro bruto passado por script ou sistema de física/colisão.