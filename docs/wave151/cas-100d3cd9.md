# Relatório de Análise: `FUN_100d3cd9`

## 1. Informações Gerais
*   **Endereço:** `0x100d3cd9`
*   **Convenção de Chamada:** `thiscall` (provavelmente método de classe C++, `param_1` é `this`) ou `stdcall`/`cdecl` com ponteiro de contexto.
*   **Nome Provável:** `ProcessPlayerAction` / `HandlePlayerInteraction` / `ExecutePlayerCommand` (inferência baseada na lógica de verificação de estado e envio de comando).
*   **Retorno:** `int` (Booleano: `1` = Sucesso/Ação executada, `0` = Falha/Estado inválido).

## 2. Parâmetros
| Nome (Original) | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `param_1` | `Player*` / `Entity*` / `struct GameContext*` | Ponteiro para a estrutura da entidade/jogador que está tentando realizar a ação. Offset `0x4b4` e `0xa24` são acessados. |

## 3. Globais e Estruturas (Offsets)

### Globais
| Endereço | Nome Original | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1013a9d4` | `DAT_1013a9d4` | `int*` / `GameManager*` | Ponteiro global para o gerenciador de jogo/sessão. Se `NULL` (0), indica ausência de sessão ativa ou modo single-player/local. |
| `0x1013a9d0` | `DAT_1013a9d0` | `INetworkInterface**` / `vtable*` | Ponteiro para a interface de rede (provavelmente DirectPlay/IDirectPlay4). Usado para enviar dados. |
| `0x101337d8` | `DAT_101337d8` | `int` | **Variável de Estado Global do Jogo** (Game State). Valores observados: `2` (Menu/Espera?), `0xB` (11 - Erro/Estado Inválido?). |
| `0x1011d2c8` | `DAT_1011d2c8` | `int[]` / `LUT*` | **Tabela de Lookup (Array de Inteiros)**. Indexada pelo ID do jogador/tipo (`param_1 + 0x4b4`). Base para cálculo de ID de rede. |
| `0x101038e0` | `DAT_101038e0` | `GUID` / `DPNID` / `struct` | Buffer/Parâmetro constante passado para `Send` (provavelmente ID do destinatário ou Grupo "All Players"). |

### Estrutura do Parâmetro `param_1` (Offsets Relativos)
| Offset | Tipo Provável | Descrição | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x4b4` | `int` | **Player Index / Slot ID / Team ID** | Usado para indexar `DAT_1011d2c8` e passado para `FUN_100d0c1e`. |
| `+0xa24` | `int` / `bool` | **Flag de Permissão / Estado "Vivo" / "Ativo" / "HasControl"** | Verificado `!= 0` para permitir a execução da ação de rede. |

## 4. Chamadas Importantes

1.  **`(**(code **)(*DAT_1013a9d0 + 0x88))(...)`** (Offset `0x88` na vtable de `DAT_1013a9d0`)
    *   **Identificação Provável:** `IDirectPlay4::Send` ou `IDirectPlay4A::SendEx` (Offset `0x88` é compatível com vtable do DirectPlay 4/5 para `Send`).
    *   **Argumentos:**
        *   `this`: `DAT_1013a9d0` (Interface de Rede).
        *   `&DAT_101038e0`: `lpvBuffer` / `dpnidTo` (Destinatário/Grupo).
        *   `&param_1`: `lpvBuffer` / `lpdwSize` (Ponteiro para variável local contendo o **Message ID** calculado).
        *   `4`: `dwBufferSize` / `dwFlags` (Tamanho = 4 bytes / `DPSEND_GUARANTEED`).
    *   **Função:** Envia um pacote de rede (provavelmente um comando de ação) para o servidor/outros clientes.

2.  **`FUN_100d0c1e(1, *(undefined4 *)(iVar1 + 0x4b4))`**
    *   **Nome Provável:** `LogAction` / `UpdateLocalState` / `PlaySoundEffect` / `TriggerLocalFeedback`.
    *   **Argumentos:** `1` (Tipo de Ação/Evento), `PlayerIndex` (do offset `0x4b4`).
    *   **Função:** Executa lógica local imediata (feedback visual/sonoro, log, mudança de estado local) após o envio bem-sucedido do pacote.

## 5. Passo a Passo (Lógica da Função)

1.  **Salva Contexto:** Copia `param_1` para `iVar1` (preserva ponteiro original `this`).
2.  **Verifica Sessão de Rede (`DAT_1013a9d4 == 0`):**
    *   **Se NÃO houver sessão de rede (NULL):**
        *   Define `DAT_101337d8 = 2` (Estado: "Modo Local/Menu/Espera"?).
        *   Retorna `0` (Falha em enviar rede).
    *   **Se HÁ sessão de rede:**
3.  **Verifica Permissão Local (`*(int *)(iVar1 + 0xa24) != 0`):**
    *   **Se Flag ZERO (Sem permissão/Morto/Inativo):**
        *   Define `DAT_101337d8 = 0xB` (11 - Estado: "Ação Negada/Inválida"?).
        *   Retorna `0`.
    *   **Se Flag NÃO ZERO (Permitido):**
4.  **Calcula Message ID:**
    *   Lê `PlayerIndex` em `iVar1 + 0x4b4`.
    *   Busca valor base na tabela global `DAT_1011d2c8[PlayerIndex]`.
    *   Soma `1000` (Offset base para comandos de "Ação/Jogada"?). Resultado armazenado na variável local `param_1` (reuso de stack).
5.  **Envia Pacote de Rede:**
    *   Chama `Send` na interface `DAT_1013a9d0` passando o Message ID calculado (4 bytes).
6.  **Executa Feedback Local:**
    *   Chama `FUN_100d0c1e(1, PlayerIndex)`.
7.  **Retorna Sucesso:** `return 1`.

## 6. Pseudocódigo Limpo (C Style)

```c
// Inferências de tipos marcadas com (inferência)

// Globais (inferência)
extern int*       g_pGameSession;          // 0x1013a9d4
extern void**     g_pNetworkInterface;     // 0x1013a9d0 (vtable IDirectPlay4*)
extern int        g_GameState;             // 0x101337d8
extern int        g_PlayerNetIdBaseLUT[];  // 0x1011d2c8
extern void*      g_TargetAllPlayersGUID;  // 0x101038e0 (DPNID ou GUID do grupo)

// Estrutura da Entidade/Jogador (inferência)
struct PlayerEntity { // Tamanho >= 0xA28
    // ... outros campos ...
    int playerIndex;      // Offset 0x4B4
    // ... outros campos ...
    int actionPermission; // Offset 0xA24 (bool/int: pode agir?)
};

// Protótipos das chamadas (inferência)
// Send da vtable IDirectPlay4 (offset 0x88)
// HRESULT Send(DPNID dpnidTo, LPVOID lpvBuffer, DWORD dwBufferSize, DWORD dwFlags);
typedef HRESULT (__stdcall *SendFunc)(void* thisPtr, void* dpnidTo, void* buffer, int size, int flags);
// Função local de feedback
void __stdcall HandleLocalActionFeedback(int actionType, int playerIndex); // FUN_100d0c1e

int __thiscall ProcessPlayerAction(PlayerEntity* pPlayer)
{
    PlayerEntity* pThis = pPlayer; // iVar1

    // 1. Sem sessão de rede ativa (Single Player / Desconectado)
    if (g_pGameSession == NULL) {
        g_GameState = 2; // Estado: "Local/Offline" (inferência)
        return 0;        // Falha: não enviou pacote
    }

    // 2. Verifica se o jogador tem permissão/estado válido para agir
    if (pThis->actionPermission != 0) // Offset 0xA24
    {
        // 3. Calcula ID da Mensagem (Message ID)
        // Base da tabela [playerIndex] + 1000 (Range de comandos de ação)
        int messageId = g_PlayerNetIdBaseLUT[pThis->playerIndex] + 1000; // Offset 0x4B4

        // 4. Envia para Rede (DirectPlay Send)
        // g_pNetworkInterface[0x88/4] -> Send
        // Flags: 4 (provavelmente DPSEND_GUARANTEED ou tamanho fixo 4 bytes)
        SendFunc pSend = (SendFunc)g_pNetworkInterface[0x88 / sizeof(void*)];
        pSend(g_pNetworkInterface, &g_TargetAllPlayersGUID, &messageId, 4, 4); // (inferência args)

        // 5. Feedback Local Imediato
        HandleLocalActionFeedback(1, pThis->playerIndex); // FUN_100d0c1e

        return 1; // Sucesso
    }

    // 3b. Jogador sem permissão (morto, espectador, turno errado)
    g_GameState = 0xB; // Estado: "Ação Inválida/Negada" (inferência)
    return 0;          // Falha
}
```

## 7. Observações Finais
*   **Arquitetura Cliente-Servidor/P2P:** A função assume que `g_pNetworkInterface` é válida se `g_pGameSession` não for nula. O envio é "fire-and-forget" (não checa `HRESULT` de retorno do `Send`).
*   **Message ID:** A codificação `BaseLUT[Index] + 1000` sugere um protocolo onde cada jogador/tipo tem um range de IDs reservado (ex: Jogador 0 usa 1000+, Jogador 1 usa 2000+, etc., ou IDs de ação específicos por slot).
*   **Estado Global (`g_GameState`):** A função muta estado global (`0x101337d8`) como efeito colateral para refletir o resultado da tentativa de ação (sucesso implícito não muda o state para sucesso explícito, apenas falhas mudam para 2 ou 11). Isso sugere que a UI ou loop principal lê essa variável para mostrar mensagens de erro ("Sem conexão", "Ação não permitida").
*   **Reuso de `param_1`:** O compilador reutilizou o slot de stack do argumento `param_1` para armazenar a variável local `messageId` antes da chamada `Send`. No pseudocódigo limpo, separei em variáveis distintas.