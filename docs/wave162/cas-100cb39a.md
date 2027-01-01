# Relatório de Análise: `FUN_100cb39a`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100cb39a` |
| **Nome Provável** | `SetEntityFlag_Or_ValidateEntityState` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D) |
| **Retorno** | `int` (`undefined4`) - `1` (Sucesso/True), `0xFF` (-1/Erro), `0` (não observado diretamente, mas `DAT_101337d8` é setado). |

## 2. Parâmetros
| Ordem | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ponteiro) | `entityPtr` | Ponteiro para uma estrutura de entidade/objeto do jogo. Offset `0xb44` sugere estrutura grande (~2.8KB). |
| `param_2` | `undefined1` (`char`/`byte`) | `flagValue` | Valor booleano (0 ou 1) a ser escrito no offset `0x5cd` da entidade. |

## 3. Globais e Estruturas (Offsets)

### Globais
| Endereço | Nome Sugerido | Tipo | Contexto |
| :--- | :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `g_gameContextPtr` / `g_currentContext` | `int *` | Ponteiro global para contexto principal do jogo/engine. |
| `DAT_101337d8` | `g_lastErrorCode` / `g_operationResult` | `int` | Código de resultado/erro global. Valores observados: `0`, `0xE` (14), inalterado em sucesso. |

### Estrutura da Entidade (`param_1` / `entityPtr`) — (inferência)
| Offset | Tamanho | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x1c` | `int` | `contextId` / `ownerContext` | Comparado com retorno de `FUN_100ce919` (contexto ativo). |
| `+0x5cd` | `byte` (`undefined1`) | `specificFlag` / `stateByte` | **Escrita**: Recebe `param_2`. |
| `+0xb44` | `byte` (`char`) | `isActive` / `validFlag` / `exists` | **Leitura**: Verifica se `!= '\0'` (entidade válida/ativa). |

## 4. Chamadas Importantes
| Endereço | Nome Original | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100ce919` | `FUN_100ce919` | `GetCurrentContextId` / `GetActiveContext` | Retorna um `int` representando o ID do contexto/thread/escopo ativo no momento. |

## 5. Passo a Passo (Lógica)
1.  **Obter Contexto Atual**: Chama `FUN_100ce919()` para obter o ID do contexto ativo (`iVar1`).
2.  **Verificar Contexto da Entidade**: Compara `entityPtr->contextId` (offset `0x1c`) com o contexto ativo (`iVar1`).
    *   Se **iguais**: Reseta global `DAT_101337d8` para `0` (sucesso/sem erro prévio).
3.  **Validar Ponteiro e Estado da Entidade**:
    *   Se `entityPtr == NULL` **OU** `entityPtr->isActive` (offset `0xb44`) == `0` (falso):
        *   Seta global `DAT_101337d8` = `0xE` (14 decimal — código de erro "Entidade Inválida/Inativa" (inferência)).
        *   Retorna `0xFF` (-1 / `FALSE` / Falha).
4.  **Executar Operação Principal (Sucesso na Validação)**:
    *   Escreve `param_2` (`flagValue`) em `entityPtr->specificFlag` (offset `0x5cd`).
    *   Retorna `1` (`TRUE` / Sucesso).

## 6. Pseudocódigo Limpo (C-style)

```c
// Globals (inferidos)
int *g_gameContextPtr;        // PTR_DAT_1011b8c4
int  g_lastErrorCode;         // DAT_101337d8

// Entity Structure (inferida - offsets parciais)
typedef struct Entity {
    // ... (0x00 - 0x1b)
    int  contextId;           // +0x1C
    // ... (0x20 - 0x5CC)
    char specificFlag;        // +0x5CD
    // ... (0x5CE - 0xB43)
    char isActive;            // +0xB44 (0 = Inativo/Inválido, !=0 = Ativo)
    // ...
} Entity;

/**
 * Define uma flag específica na entidade se ela estiver ativa e no contexto correto.
 * 
 * @param entityPtr Ponteiro para a entidade.
 * @param flagValue Valor (0 ou 1) a ser escrito no offset 0x5CD.
 * @return 1 (Sucesso), -1 (0xFF) (Falha: ponteiro nulo ou entidade inativa).
 */
int SetEntitySpecificFlag(Entity *entityPtr, char flagValue)
{
    int activeContextId;
    
    // 1. Pega ID do contexto ativo globalmente
    activeContextId = GetCurrentContextId(); // FUN_100ce919()

    // 2. Se a entidade pertence ao contexto ativo, limpa código de erro global
    //    (Indica que a entidade é "local" ao contexto atual)
    if (g_gameContextPtr != NULL && entityPtr != NULL) // Proteção implícita contra null ptr no accesso a 0x1c
    {
        if (entityPtr->contextId == activeContextId) {
            g_lastErrorCode = 0; // OK / No Error
        }
    }

    // 3. Validação Principal: Ponteiro nulo OU Entidade marcada como inativa
    if (entityPtr == NULL || entityPtr->isActive == 0) {
        g_lastErrorCode = 0xE; // Erro 14: Entidade Inválida / Inativa / Nula
        return -1;             // 0xFF
    }

    // 4. Operação Sucesso: Escreve a flag
    entityPtr->specificFlag = flagValue;
    
    return 1; // Sucesso (True)
}
```

## 7. Observações Finais
*   **Contexto de Thread/Player**: A verificação do offset `0x1c` sugere que o jogo gerencia múltiplos contextos (ex: multiplayer, threads de lógica, players diferentes) e esta função garante que a entidade pertence ao contexto chamador antes de limpar o erro global.
*   **Código de Erro `0xE`**: Valor 14. Comum em engines Blitz3D/BBB para "Invalid Handle/Entity" ou "Object Not Found".
*   **Offset `0xB44`**: Estrutura grande (2884 bytes). Comum para entidades complexas (malhas, física, IA, scripts anexados).
*   **Retorno `0xFF`**: Em Blitz3D/BlitzMax, funções booleanas frequentemente retornam `-1` para `True` e `0` para `False`. Aqui, `1` é Sucesso e `0xFF` (-1) é Falha, o que é inverso ou apenas convenção de "Código de Erro" vs "Booleano".