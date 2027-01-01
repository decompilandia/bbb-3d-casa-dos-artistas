# Relatório de Análise: `FUN_100dc3cc`

## 1. Informações Gerais
*   **Endereço:** `0x100dc3cc`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__thiscall` (recebe `this` em `param_1`).
*   **Nome Provável:** `Entity_TransitionToState4` ou `HandleState3Logic` (inferência).
*   **Retorno:** `void`.

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `this` / `entityPtr` | `int*` / `struct Entity*` | Ponteiro para a estrutura da entidade/objeto do jogo. |

## 3. Estrutura da Entidade (Offsets Observados)
*Baseado em `param_1` (ponteiro base da estrutura).*

| Offset | Tipo | Nome Provável | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int` | `field_4` / `modeFlag` | Verificado se == 0 para decidir cálculo de índice. |
| `+0x48` | `int` | `basePtr` / `animTableBase` | Ponteiro base usado no cálculo do endereço de animação. |
| `+0x58` | `int` | `currentState` | **Estado atual**. Verificado se == `3`. Atualizado para `4` ao final. |
| `+0x60` | `int` | `animIndex` / `subState` | Índice multiplicado por `0x20` (32) se `field_4 != 0`. |
| `+0x68` | `int` | `field_68` / `timerOrCounter` | Zerado (`0`) durante a transição. |
| `+0x64` (100d) | `int` | `field_64` / `flagsOrCounter` | Zerado (`0`) durante a transição. |
| `+0x1d8` | `struct` (tamanho >= ?) | `animState` / `blendContext` | Passado para `FUN_100f0bfa` e `FUN_100f0798`. |
| `+0x248` | `struct` / `int*` | `targetAnimData` / `nextAnimPtr` | Passado como 2º arg para `FUN_100f0798`. |

## 4. Chamadas Importantes (Importadas/Outras Funções)
| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100f0bfa` | `AnimState_Init` / `SetupAnimContext` | `void (void* context, int animDataPtr)` | Inicializa/Configura estrutura de animação em `param_1 + 0x1d8` com o ponteiro calculado (`iVar1`). |
| `FUN_100f0798` | `AnimState_Blend` / `TransitionAnim` | `void (void* context, void* targetData)` | Processa transição/mistura (blend) da animação atual para `param_1 + 0x248`. |

## 5. Passo a Passo (Lógica da Função)
1.  **Guarda de Estado:** Verifica se `currentState` (offset `0x58`) é igual a **3**. Se não for, a função retorna imediatamente sem fazer nada.
2.  **Cálculo do Ponteiro de Animação (`iVar1`):**
    *   Se `field_4` (offset `0x4`) for **0**: Usa diretamente `basePtr` (offset `0x48`).
    *   Se `field_4` for **não-zero**: Calcula `animIndex * 32 + basePtr` (offset `0x60 * 0x20 + 0x48`). Sugere seleção de uma entrada em uma tabela de animações (stride 32 bytes).
3.  **Configuração da Animação:** Chama `FUN_100f0bfa` passando o contexto local (`param_1 + 0x1d8`) e o ponteiro de dados de animação calculado (`iVar1`).
4.  **Inicialização de Transição (Blend):** Chama `FUN_100f0798` passando o contexto local (`param_1 + 0x1d8`) e o ponteiro de dados alvo (`param_1 + 0x248`).
5.  **Reset de Contadores/Flags:** Zera `field_64` (offset `100` / `0x64`) e `field_68` (offset `0x68`).
6.  **Mudança de Estado:** Atualiza `currentState` (offset `0x58`) para **4**.

## 6. Pseudocódigo Limpo

```c
// Inferência: Estrutura parcial da Entidade
struct Entity {
    // ... campos anteriores ...
    int field_4;        // +0x04: Flag/Modo de seleção de animação
    int field_48;       // +0x48: Ponteiro base para tabela de animações
    int currentState;   // +0x58: Estado atual da máquina de estados
    int animIndex;      // +0x60: Índice da animação (se field_4 != 0)
    int field_64;       // +0x64: Contador/Timer/Flags (zerado aqui)
    int field_68;       // +0x68: Contador/Timer/Flags (zerado aqui)
    // ... padding ...
    char animContext[?]; // +0x1D8: Contexto de animação (estado atual/blend)
    char targetAnimData[?]; // +0x248: Dados da animação alvo (próxima)
    // ...
};

void Entity_TransitionState3To4(Entity* this)
{
    // Executa apenas se estiver no Estado 3
    if (this->currentState != 3) {
        return;
    }

    int animDataPtr;

    // Seleciona ponteiro de dados de animação baseado na flag field_4
    if (this->field_4 == 0) {
        // Modo direto: usa ponteiro base
        animDataPtr = this->field_48;
    } else {
        // Modo indexado: calcula offset na tabela (stride 0x20 = 32 bytes)
        animDataPtr = this->animIndex * 0x20 + this->field_48;
    }

    // 1. Prepara contexto de animação com os dados de origem
    AnimState_Init(&this->animContext, animDataPtr); // FUN_100f0bfa

    // 2. Inicia blend/transição para a animação alvo (offset 0x248)
    AnimState_Blend(&this->animContext, &this->targetAnimData); // FUN_100f0798

    // 3. Reseta contadores internos
    this->field_64 = 0;
    this->field_68 = 0;

    // 4. Avança máquina de estados para Estado 4
    this->currentState = 4;
}
```