# Relatório de Análise: `FUN_100aed87`

## 1. Informações Gerais
*   **Endereço:** `0x100aed87`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86 32-bit).
*   **Nome Provável:** `ConsumirBufferStream` / `AvancarPosicaoStream` / `ReadSkipBytes` (inferência).
*   **Propósito Geral:** Consome/avança uma quantidade específica de bytes (`param_2`) em um buffer de stream gerenciado, chamando uma rotina de recarga (`FUN_100aed1c`) sempre que o buffer atual se esgota.

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pStreamContext` | `int *` / `struct StreamContext *` | Ponteiro para a estrutura de controle do stream (contexto). |
| `param_2` | `bytesToConsume` | `int` | Número de bytes a consumir/avançar no stream. |

## 3. Estruturas e Globais (Offsets)
Acesso via `param_1` (ponteiro base para estrutura de contexto):

| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x18` | `int *` / `struct BufferState *` | `pBufferState` | Ponteiro para uma subestrutura que gerencia o buffer de dados atual. |
| `pBufferState[0]` (`+0x0`) | `int` | `bufferPos` / `consumedCount` | Posição atual de leitura / bytes já consumidos no buffer ativo. |
| `pBufferState[1]` (`+0x4`) | `int` | `bytesRemaining` / `bufferAvail` | Bytes restantes disponíveis para leitura no buffer ativo. |

> **Nota:** A estrutura em `+0x18` parece ser um par de inteiros (`int[2]`) representando estado do buffer (posição/contador e restante).

## 4. Chamadas Importantes
| Endereço | Nome | Assinatura Provável | Função |
| :--- | :--- | :--- | :--- |
| `0x100aed1c` | `FUN_100aed1c` | `void (int pStreamContext)` | **Recarrega/Preenche o buffer** (Refill). Chamada quando `bytesRemaining` < `bytesToConsume`. Provavelmente lê do disco/rede para o buffer interno e reseta `bytesRemaining` e `bufferPos`. |

## 5. Passo a Passo (Lógica do Algoritmo)
1.  **Obter Estado do Buffer:** Carrega o ponteiro para a estrutura de estado do buffer (`pBufferState`) a partir do offset `0x18` do contexto principal (`param_1`).
2.  **Verificação Inicial:** Se `bytesToConsume` (`param_2`) <= 0, retorna imediatamente (nada a fazer).
3.  **Loop de Consumo (Enquanto houver mais bytes a consumir do que o buffer atual tem):**
    *   Lê `bytesRemaining` (`pBufferState[1]`).
    *   Se `bytesRemaining` < `bytesToConsume`:
        *   Chama `FUN_100aed1c(param_1)` para recarregar o buffer (inferência: reseta `bytesRemaining` para o tamanho do buffer cheio e `bufferPos` para 0).
        *   Subtrai `bytesRemaining` de `bytesToConsume` (contabiliza o que foi "pulado" no buffer velho).
        *   Repete o loop.
4.  **Consumo Final (Buffer Atual Suficiente):**
    *   Incrementa `bufferPos` (`pBufferState[0]`) em `bytesToConsume` (restante).
    *   Decrementa `bytesRemaining` (`pBufferState[1]`) em `bytesToConsume` (restante).
5.  **Retorno.**

## 6. Pseudocódigo Limpo

```c
// Estrutura inferida para o estado do buffer (apontada por offset 0x18)
struct BufferState {
    int bufferPos;      // Offset 0x0: Bytes já consumidos / posição atual no buffer
    int bytesRemaining; // Offset 0x4: Bytes válidos restantes no buffer atual
};

// Estrutura inferida para o contexto principal do Stream
struct StreamContext {
    // ... outros campos ...
    // Offset 0x18
    struct BufferState *pBufferState; 
    // ...
};

/**
 * Avança a posição de leitura do stream em 'bytesToConsume' bytes.
 * Gerencia recarga automática de buffer via FUN_100aed1c.
 * 
 * @param pCtx Contexto do stream (this pointer).
 * @param bytesToConsume Quantidade de bytes a pular/consumir.
 */
void ConsumirBufferStream(struct StreamContext *pCtx, int bytesToConsume)
{
    struct BufferState *pBuf = pCtx->pBufferState; // *(int**)(param_1 + 0x18)

    // Nada a consumir
    if (bytesToConsume <= 0) {
        return;
    }

    // Loop enquanto a quantidade a consumir for maior que o disponível no buffer atual
    while (pBuf->bytesRemaining < bytesToConsume) 
    {
        int available = pBuf->bytesRemaining; // piVar1[1]
        
        // Esgota o buffer atual e pede mais dados
        FUN_100aed1c(pCtx); // Recarrega buffer (inferência: reseta bytesRemaining e bufferPos)
        
        // Desconta o que foi consumido do buffer que acabou de ser esvaziado
        bytesToConsume -= available;
    }

    // Consome o restante no buffer recém-carregado (ou já existente)
    pBuf->bufferPos     += bytesToConsume; // *piVar1 = *piVar1 + param_2
    pBuf->bytesRemaining -= bytesToConsume; // piVar1[1] = piVar1[1] - param_2
}
```