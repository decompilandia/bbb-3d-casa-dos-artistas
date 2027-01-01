# Relatório de Análise: Função `_rand` (Blitz3D / BBB3D)

## 1. Identificação
*   **Nome Provável:** `rand` (Gerador de Números Pseudo-Aleatórios padrão do MSVC CRT)
*   **Endereço:** Não especificado no snippet (chamada via `FUN_1009e954` para obter estado).
*   **Convenção de Chamada:** `__cdecl`
*   **Tipo:** Função de Biblioteca (Runtime C - MSVC 2003/2005/2008)

## 2. Assinatura e Parâmetros
```c
int rand(void);
```
*   **Parâmetros:** Nenhum.
*   **Retorno:** `int` (valor pseudo-aleatório entre 0 e 32767 / `0x7FFF`).

## 3. Globais e Estruturas (Offsets)
A função acessa o estado do gerador aleatório armazenado em **Thread Local Storage (TLS)** ou estrutura de dados do CRT (`_ptiddata` / `_tiddata`).

| Offset (Hex) | Offset (Dec) | Tipo | Descrição | Inferência |
| :--- | :--- | :--- | :--- | :--- |
| `+0x14` | `+20` | `uint32_t *` | **Seed (Estado Atual / `holdrand`)**. Armazena o valor anterior para calcular o próximo. | Sim (Padrão MSVC CRT) |

*   **Estrutura Provável (`_tiddata` ou similar):**
    ```c
    struct _tiddata {
        // ... outros campos (0x00 a 0x10) ...
        uint32_t holdrand; // Offset 0x14
        // ...
    };
    ```

## 4. Chamadas Importantes
1.  **`FUN_1009e954()` (Inferência: `__getptd` ou `_getptd_noexit`)**
    *   Retorna ponteiro para a estrutura de dados da thread atual (`_ptiddata`).
    *   Essencial para acessar o `holdrand` específico da thread (thread-safe).

## 5. Passo a Passo (Lógica do Algoritmo)
1.  **Obter Contexto da Thread:** Chama `FUN_1009e954()` para obter o ponteiro base da estrutura de dados da thread (`iVar1`).
2.  **Carregar Seed Atual:** Lê o valor de 32 bits armazenado no offset `0x14` (`*(int *)(iVar1 + 0x14)`).
3.  **Aplicar LCG (Linear Congruential Generator):**
    *   **Multiplicador:** `0x343FD` (214013 decimal).
    *   **Incremento:** `0x269EC3` (2531011 decimal).
    *   **Fórmula:** `new_seed = (old_seed * 214013 + 2531011)`.
    *   *Nota:* A multiplicação ocorre em precisão de 32 bits (overflow implícito `uint32_t`).
4.  **Atualizar Estado:** Escreve o `new_seed` calculado de volta no offset `0x14`.
5.  **Extrair Resultado:** Desloca o `new_seed` 16 bits para a direita (`>> 0x10`) e aplica máscara `0x7FFF` (15 bits).
    *   Retorna os **bits 16 a 30** do seed (bits altos da palavra baixa / bits baixos da palavra alta).
6.  **Retorno:** Valor final no registrador `EAX` (0 a 32767).

## 6. Pseudocódigo Limpo

```c
// Implementação padrão do MSVC CRT rand() (LCG: x = x * 214013 + 2531011)

int __cdecl rand(void)
{
    // 1. Obtém ponteiro para dados da thread atual (TLS/CRT)
    // Inferência: FUN_1009e954 == __getptd()
    _ptiddata ptd = (_ptiddata)FUN_1009e954(); 

    // 2. Recupera seed atual (offset 0x14 -> holdrand)
    uint32_t current_seed = ptd->holdrand; 

    // 3. Calcula próximo seed (LCG 32-bit)
    // Multiplicador: 0x343FD (214013), Incremento: 0x269EC3 (2531011)
    uint32_t next_seed = current_seed * 0x343FD + 0x269EC3;

    // 4. Atualiza estado global da thread
    ptd->holdrand = next_seed;

    // 5. Retorna bits 16-30 (15 bits de aleatoriedade)
    // Equivalente a (next_seed >> 16) & 0x7FFF
    return (int)(next_seed >> 16) & 0x7FFF;
}
```

## 7. Observações Finais
*   **Determinismo:** Dado um `srand(seed)` inicial idêntico, a sequência gerada será **idêntica** à do MSVC CRT nativo (Visual Studio 2003-2008).
*   **Qualidade:** Baixa qualidade criptográfica; previsível se o seed for conhecido. Adequado para lógica de jogo (spawn, drops, IA simples).
*   **Thread Safety:** O uso de `FUN_1009e954` (TLS) garante que cada thread tenha sua própria sequência de números aleatórios, evitando contenção (race conditions) no seed global.