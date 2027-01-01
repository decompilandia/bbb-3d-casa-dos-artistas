# Relatório de Análise: `FUN_100af2c2`

## 1. Informações Gerais
*   **Endereço:** `0x100af2c2`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador)
*   **Nome Provável:** `InicializarEstruturaContexto` / `InitContextStruct` (inferência)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Registro/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `void *` | `pEstrutura` | Ponteiro para um bloco de memória de **20 bytes (0x14)** a ser inicializado. |
| `param_2` | `undefined4` (uint32_t/ptr) | `valorComum` | Valor escrito em dois campos distintos (offsets `0x8` e `0xC`). |
| `param_3` | `undefined4` (uint32_t/ptr) | `valorExtra` | Valor escrito no offset `0x10`. |

## 3. Análise Passo a Passo
1.  **Zerar Memória:** Chama `_memset(param_1, 0, 0x14)` para preencher os 20 bytes da estrutura com zeros.
2.  **Definir Campo 1 (Offset 0x8):** Escreve `param_2` no offset `+0x8` da estrutura.
3.  **Definir Campo 2 (Offset 0xC):** Escreve `param_2` novamente no offset `+0xC` da estrutura.
4.  **Definir Campo 3 (Offset 0x10):** Escreve `param_3` no offset `+0x10` da estrutura.
5.  **Retorno:** Finaliza a função. Os primeiros 8 bytes (offsets `0x0` a `0x7`) permanecem zerados.

## 4. Globais, Estruturas e Offsets
Nenhuma variável global acessada diretamente.

**Layout da Estrutura Inferida (Tamanho: 0x14 bytes / 20 bytes):**
```c
struct EstruturaContexto { // (inferência)
    // Offset 0x00 - 0x07: Reservado / Zerado (possivelmente dois uint32_t ou um uint64_t)
    uint32_t campo_0x0;      // Offset 0x00
    uint32_t campo_0x4;      // Offset 0x04
    
    uint32_t valorComum_1;   // Offset 0x08 - Recebe param_2
    uint32_t valorComum_2;   // Offset 0x0C - Recebe param_2
    
    uint32_t valorExtra;     // Offset 0x10 - Recebe param_3
    // Tamanho total: 0x14
};
```

## 5. Chamadas Importantes
*   **`_memset` (CRT):** Função padrão da biblioteca C para preenchimento de memória. Essencial para garantir estado limpo antes de popular campos específicos.

## 6. Pseudocódigo Limpo

```c
// Inicializa uma estrutura de contexto de 20 bytes com valores padrão e parâmetros específicos.
// Os primeiros 8 bytes são zerados. Dois campos recebem o mesmo valor (param_2).
void InicializarEstruturaContexto(EstruturaContexto* pEstrutura, uint32_t valorComum, uint32_t valorExtra)
{
    // Garante que toda a estrutura (20 bytes) comece zerada
    memset(pEstrutura, 0, sizeof(EstruturaContexto)); // sizeof = 0x14

    // Atribui o valor comum a dois campos consecutivos
    pEstrutura->valorComum_1 = valorComum; // Offset 0x08
    pEstrutura->valorComum_2 = valorComum; // Offset 0x0C

    // Atribui o valor extra ao campo final
    pEstrutura->valorExtra = valorExtra;   // Offset 0x10
}
```