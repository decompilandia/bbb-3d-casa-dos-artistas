## Relatório de Análise: `FUN_1009ddce`

### 1. Nome Provável
**`ReleaseEntityListResources`** / **`CleanupEntityReferences`** (inferência)
*   **Justificativa:** A função itera sobre uma lista de 4 ponteiros globais distintos (`PTR_DAT_101145a4` a `PTR_DAT_101145e4`) e invoca a mesma rotina de liberação/desreferenciamento (`DAT_10100128`) para cada um. Padrão típico de *shutdown* ou troca de nível (*level transition*) em engines Blitz3D para liberar listas de entidades, pivôs ou partículas.

---

### 2. Parâmetros
**Nenhum** (`void`).
*   A função opera exclusivamente sobre estado global (ponteiros estáticos na seção `.data`/`.bss`).

---

### 3. Passo a Passo (Análise Lógica)

1.  **Obtenção do Manipulador de Liberação:** Carrega o endereço da função de callback/liberação armazenado em `DAT_10100128` para o registrador `pcVar1` (otimização: evita múltiplos acessos à memória global).
2.  **Liberação do Recurso 1:** Invoca o manipulador passando `PTR_DAT_101145e4` (offset `0x101145e4`).
3.  **Liberação do Recurso 2:** Invoca o manipulador passando `PTR_DAT_101145d4` (offset `0x101145d4`).
4.  **Liberação do Recurso 3:** Invoca o manipulador passando `PTR_DAT_101145c4` (offset `0x101145c4`).
5.  **Liberação do Recurso 4:** Invoca o manipulador passando `PTR_DAT_101145a4` (offset `0x101145a4`).
6.  **Retorno:** Finaliza a execução.

> **Observação:** A ordem de chamadas é decrescente de endereço (`0xE4` -> `0xA4`). Em C, arrays de structs costumam ser contíguos; a diferença de `0x10` (16 bytes) entre `0xE4`, `0xD4`, `0xC4` sugere um array de 3 estruturas de 16 bytes, enquanto `0xA4` está 32 bytes antes (`0x20`), podendo ser um cabeçalho, sentinela ou array separado.

---

### 4. Globais e Estruturas (Offsets)

| Símbolo (Ghidra) | Endereço (Offset) | Tipo Provável | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| **`DAT_10100128`** | `0x10100128` | `void (*)(void*)` | **Ponteiro para função de liberação** (ex: `FreeEntity`, `ReleaseList`, `bbFreeObject`). Armazena o endereço da rotina que sabe como destruir o objeto apontado. |
| **`PTR_DAT_101145e4`** | `0x101145e4` | `void*` / `Entity*` | **Recurso/Lista 4** (Maior endereço). Provavelmente o último elemento de um array `[3]` ou lista principal. |
| **`PTR_DAT_101145d4`** | `0x101145d4` | `void*` / `Entity*` | **Recurso/Lista 3** (Offset `-0x10` do anterior). |
| **`PTR_DAT_101145c4`** | `0x101145c4` | `void*` / `Entity*` | **Recurso/Lista 2** (Offset `-0x10` do anterior). |
| **`PTR_DAT_101145a4`** | `0x101145a4` | `void*` / `Entity*` | **Recurso/Lista 1** (Offset `-0x20` do `0xC4`). Início do bloco ou objeto distinto (ex: câmera, player, root node). |

**Estrutura de Memória Inferida (Bloco `0x101145A4` a `0x101145F3`):**
```c
// Tamanho total: 0x50 bytes (80 bytes)
struct GlobalEntityContext { // (inferência)
    void*  field_0x00;  // PTR_DAT_101145a4  -> Índice 0
    char   padding_0x04[0x1C]; // Gap até 0xC4? Ou array de 3 structs de 16 bytes começando em 0xC4?
    void*  field_0x20;  // PTR_DAT_101145c4  -> Índice 1 (se array contíguo a partir daqui)
    void*  field_0x30;  // PTR_DAT_101145d4  -> Índice 2
    void*  field_0x40;  // PTR_DAT_101145e4  -> Índice 3
};
// Nota: O gap entre 0xA4 e 0xC4 (32 bytes) sugere 2 ponteiros extras ou uma struct maior no início.
```

---

### 5. Chamadas Importantes (Call Graph)

| Endereço / Símbolo | Convenção | Descrição |
| :--- | :--- | :--- |
| **`DAT_10100128`** (Indireta) | `cdecl` / `stdcall` (Blitz3D usa `cdecl` geralmente) | **Função de Cleanup Genérica.** Recebe 1 argumento (`void* ptr`). Responsável por decrementar refcount, liberar memória, remover do mundo 3D, etc. |
| *Nenhuma chamada de API direta (Win32/D3D)* | - | A lógica de baixo nível (DirectX, Memory Free) está encapsulada no callback. |

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Definições de tipo para clareza (inferência baseada em padrões Blitz3D)
typedef void (*CleanupCallback_t)(void* object_ptr);

// Globais (Endereços fixos do binário original)
extern CleanupCallback_t g_pfnCleanupHandler;        // 0x10100128 (DAT_10100128)
extern void*             g_pResourceList_0;          // 0x101145a4 (PTR_DAT_101145a4)
extern void*             g_pResourceList_1;          // 0x101145c4 (PTR_DAT_101145c4)
extern void*             g_pResourceList_2;          // 0x101145d4 (PTR_DAT_101145d4)
extern void*             g_pResourceList_3;          // 0x101145e4 (PTR_DAT_101145e4)

/**
 * @brief Libera os 4 recursos globais principais usando o handler registrado.
 * 
 * Chamado tipicamente em:
 *   - Fim de jogo (Shutdown)
 *   - Troca de mapa/cena (Level Unload)
 *   - Reset de estado (Game Over / Restart)
 */
void ReleaseEntityListResources(void)
{
    // Cache do ponteiro de função (otimização de registrador observada no asm)
    CleanupCallback_t pfnRelease = g_pfnCleanupHandler;

    // Ordem inversa de endereço (3 -> 0). 
    // Se forem listas encadeadas, ordem não importa. 
    // Se houver dependência (ex: pai -> filho), esta ordem sugere que 
    // g_pResourceList_3 é o mais "independente" ou "folha".
    
    pfnRelease(g_pResourceList_3); // 0x101145e4
    pfnRelease(g_pResourceList_2); // 0x101145d4
    pfnRelease(g_pResourceList_1); // 0x101145c4
    pfnRelease(g_pResourceList_0); // 0x101145a4
    
    // Nota: Não zera os ponteiros globais (dangling pointers).
    // O callback interno (ex: bbFreeEntity) costuma lidar com NULL/Double-free 
    // ou o engine assume execução única deste shutdown.
}
```

---

### 7. Notas Finais e Inferências Críticas

1.  **Callback `DAT_10100128`:** Quase certamente aponta para `bbFreeEntity` (Blitz3D) ou wrapper interno `FreeEntityList`. Em BBB3D, costuma ser uma função que percorre uma `TList` (linked list) e libera cada nó + entidade 3D.
2.  **Ausência de Null-Check:** O código não testa `if (ptr) pfnRelease(ptr);`. Isso implica:
    *   Os ponteiros **sempre** são válidos quando esta função roda (inicializados no `Init`).
    *   O callback `pfnRelease` é **seguro para NULL** (comum em Blitz: `FreeEntity(null)` é no-op).
3.  **Não-Zeroing:** Os globais **não são setados para NULL/0** após a liberação. Se o jogo permite "Restart" sem fechar o processo, isso causaria *Double Free* ou *Use-After-Free* na próxima chamada, a menos que a rotina de `Init` re-atribua endereços válidos *antes* de qualquer uso ou o allocator seja um *Pool* que tolera double free.
4.  **Layout de Memória (`0xA4` vs `0xC4`):** O salto de 32 bytes (`0x20`) entre o primeiro e o segundo grupo sugere fortemente que `g_pResourceList_0` (`0xA4`) é um objeto singular (ex: `g_pPlayerEntity`, `g_pCamera`, `g_pRootNode`) e `g_pResourceList_1..3` (`0xC4`..`0xE4`) formam um array fixo `[3]` de listas (ex: `g_pEnemyLists[3]`, `g_pEffectLayers[3]`).