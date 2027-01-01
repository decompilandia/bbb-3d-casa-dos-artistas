## Relatório de Análise: `FUN_1002afba`

### 1. Informações Gerais
*   **Endereço:** `0x1002AFBA`
*   **Convenção de Chamada:** `__fastcall` (parâmetro em `ECX`/`param_1`)
*   **Nome Provável:** `SetGameStateFlag` / `InitGlobalStateByte` (inferência)
*   **Retorno:** `void`

### 2. Parâmetros
| Registrador/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `uint32_t` / `dword` | Valor de entrada do qual apenas o byte mais significativo (bits 24-31) é utilizado. |

### 3. Globais e Estruturas (Offsets)
A função escreve em uma região de memória global iniciada em `0x100FAF30`. Não há definição de struct no código, mas o padrão sugere uma estrutura de 16 bytes (0x10).

| Endereço Global | Offset (rel. 0x100FAF30) | Tamanho | Valor Escrito | Descrição (inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `DAT_100faf30` | `+0x00` | 1 byte (`undefined1`) | `(param_1 >> 24) & 0xFF` | Byte de estado/configuração extraído do parâmetro. |
| `DAT_100faf34` | `+0x04` | 4 bytes (`dword`) | `0` | Contador, timer ou flag resetado (inferência). |
| `DAT_100faf38` | `+0x08` | 4 bytes (`dword`) | `0` | Contador, timer ou flag resetado (inferência). |
| `_DAT_100faf3c` | `+0x0C` | 4 bytes (`dword`) | `0` | Contador, timer ou flag resetado (inferência). |

> **Nota:** O prefixo `_` em `_DAT_100faf3c` indica que o Ghidra detectou sobreposição de símbolos (provavelmente um `dword` cobrindo bytes que também têm nomes individuais), mas o código trata como um `dword` único zerado.

### 4. Passo a Passo (Análise Lógica)
1.  **Extração do Byte:** O parâmetro `param_1` (32 bits) é deslocado 24 bits para a direita (`>> 0x18`), isolando o byte mais significativo (MSB). O resultado é truncado para `undefined1` (1 byte).
2.  **Armazenamento do Byte:** O byte resultante é armazenado no endereço global `DAT_100faf30` (offset `+0x00`).
3.  **Zeragem de Estado (Offset +0x04):** O `dword` em `DAT_100faf34` é zerado.
4.  **Zeragem de Estado (Offset +0x08):** O `dword` em `DAT_100faf38` é zerado.
5.  **Zeragem de Estado (Offset +0x0C):** O `dword` em `_DAT_100faf3c` é zerado.
6.  **Retorno:** A função finaliza sem valor de retorno.

### 5. Chamadas Importantes
*   **Nenhuma.** A função realiza apenas manipulação direta de memória global (escritas em endereços fixos). Não há chamadas para APIs do Blitz3D, runtime C ou outras funções internas visíveis neste snippet.

### 6. Pseudocódigo Limpo

```c
// Endereço base da estrutura global: 0x100FAF30
// Tamanho aparente: 0x10 bytes

// Estrutura inferida para organização:
/*
struct GlobalState_100FAF30 {
    uint8_t  configByte;   // +0x00
    uint32_t dword_04;     // +0x04
    uint32_t dword_08;     // +0x08
    uint32_t dword_0C;     // +0x0C
};
*/

void __fastcall SetGlobalConfigByte(uint32_t packedValue)
{
    // Extrai o byte mais significativo (bits 24-31)
    uint8_t highByte = (packedValue >> 24) & 0xFF;

    // Atualiza global em 0x100FAF30
    g_GlobalState.configByte = highByte;   // DAT_100faf30

    // Reseta campos subsequentes (inferência: inicialização de contadores/timers)
    g_GlobalState.dword_04 = 0;            // DAT_100faf34
    g_GlobalState.dword_08 = 0;            // DAT_100faf38
    g_GlobalState.dword_0C = 0;            // _DAT_100faf3c
}
```