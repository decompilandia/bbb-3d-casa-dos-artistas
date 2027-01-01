## Relatório de Análise: `FUN_100cb34c`

### 1. Nome Provável
`Entity_GetStateOrValidate` / `GetEntityStateFlag` (inferência)
*   A função verifica condições de validade da entidade e estado global, retornando um byte de status/flag localizado no offset `0x5CC` da estrutura da entidade.

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (Entity*) | Ponteiro para a estrutura da entidade/objeto do jogo. |

### 3. Análise Passo a Passo
1.  **Chama `FUN_100ce919`**: Obtém um valor inteiro (provavelmente ID de jogador local, índice de cliente ou estado de conexão atual) e armazena em `iVar2`.
2.  **Verificação de Contexto Global**: Compara o valor retornado (`iVar2`) com um ponteiro global indexado (`PTR_DAT_1011b8c4 + 0x1C`).
    *   Se **iguais**: Zera a variável global `DAT_101337d8` (estado de erro/flag global = 0).
3.  **Validação do Parâmetro `param_1`**:
    *   Se `param_1` for **NULL (0)** OU se o byte no offset `0xB44` da entidade for **0 (falso/nulo)**:
        *   Define `DAT_101337d8` = `0xE` (14 decimal) — **Código de Erro/Estado Inválido** (inferência).
        *   Retorna `0` (falha).
4.  **Verificação de Tipo/Estado Específico (Offset `0x30`)**:
    *   Se o byte no offset `0x30` da entidade for igual a `5`:
        *   Chama `FUN_100d3d4f(param_1)` — Provavelmente rotina de atualização, sincronização ou limpeza específica para esse tipo/estado (inferência).
5.  **Retorno de Sucesso**:
    *   Retorna o byte armazenado no offset `0x5CC` da entidade (`uVar1`).

### 4. Globais e Estruturas (Offsets)

#### Variáveis Globais
| Endereço / Símbolo | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `void**` / `struct Context*` | Ponteiro base para estrutura de contexto global/jogo (provavelmente `g_gameContext` ou similar). |
| `PTR_DAT_1011b8c4 + 0x1C` | `int` | Campo dentro do contexto global comparado com retorno de `FUN_100ce919` (ex: `currentPlayerID` ou `localClientIndex`). |
| `DAT_101337d8` | `int` / `char` | **Variável de Estado Global / Código de Erro**. Zera em sucesso de contexto, seta `0xE` (14) em falha de parâmetro. |

#### Estrutura da Entidade (`param_1` / `Entity`)
| Offset | Tipo | Descrição / Uso na Função |
| :--- | :--- | :--- |
| `+0x30` | `char` / `uint8` | **Tipo de Entidade / Estado Principal**. Verificado se `== 5`. |
| `+0xB44` | `char` / `bool` | **Flag de Validade/Ativo**. Se `0`, entidade considerada inválida. |
| `+0x5CC` | `uchar` / `uint8` | **Valor de Retorno / Flag de Estado**. Byte lido e retornado em caso de sucesso. |

### 5. Chamadas Importantes
| Endereço | Nome Atribuído | Propósito Inferido |
| :--- | :--- | :--- |
| `FUN_100ce919` | `GetCurrentContextID` / `GetLocalPlayerIndex` | Retorna ID/índice do contexto atual (jogador local, cliente, etc). |
| `FUN_100d3d4f` | `Entity_HandleType5State` / `ProcessSpecificEntityLogic` | Processamento específico para entidades com `type == 5` no offset `0x30`. |

### 6. Pseudocódigo Limpo

```c
// Variáveis Globais (inferência de nomes)
extern int g_GlobalErrorState;          // DAT_101337d8
extern GameContext* g_pGameContext;     // PTR_DAT_1011b8c4

// Estrutura da Entidade (parcial, inferência)
typedef struct Entity {
    // ... outros campos ...
    char        type_or_state_0x30;     // Offset 0x30
    // ... padding ...
    char        isValid_0xB44;          // Offset 0xB44
    // ... padding ...
    unsigned char stateFlag_0x5CC;      // Offset 0x5CC
    // ...
} Entity;

/**
 * Verifica validade da entidade e contexto, processa lógica específica se tipo 5,
 * e retorna flag de estado da entidade (offset 0x5CC).
 *
 * @param pEntity Ponteiro para a entidade.
 * @return Byte de estado (offset 0x5CC) se válido, 0 se inválido.
 */
unsigned char Entity_GetStateOrValidate(Entity* pEntity)
{
    int currentContextID = GetCurrentContextID(); // FUN_100ce919()

    // Verifica se o contexto global corresponde ao contexto atual
    // g_pGameContext->field_0x1C parece ser um ID de referência (ex: ID do jogador local hospedeiro)
    if (g_pGameContext->refContextID_0x1C == currentContextID) {
        g_GlobalErrorState = 0; // Limpa erro global se contexto bate
    }

    // Validação Básica da Entidade
    if (pEntity == NULL || pEntity->isValid_0xB44 == 0) {
        g_GlobalErrorState = 0xE; // Erro 14: Entidade Nula ou Inválida (inferência)
        return 0;
    }

    // Lógica Específica para Tipo/Estado 5
    if (pEntity->type_or_state_0x30 == 5) {
        Entity_HandleType5State(pEntity); // FUN_100d3d4f(pEntity)
    }

    // Retorna flag de estado específico da entidade
    return pEntity->stateFlag_0x5CC;
}
```