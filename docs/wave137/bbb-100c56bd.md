# Relatório de Análise: `FUN_100c56bd`

## 1. Informações Gerais
*   **Endereço:** `0x100c56bd`
*   **Convenção de Chamada:** Provavelmente `__thiscall` ou `__fastcall` (recebe `this` em `param_1`/ECX).
*   **Nome Provável:** `AtualizarEstadoAnimacaoEntidade` ou `DefinirFrameAnimacaoPorCondicao` (inferência).
*   **Retorno:** `void`.

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX) | `pEntidade` | `Entidade*` | Ponteiro para a estrutura principal da entidade/objeto do jogo. |

## 3. Estruturas e Offsets Identificados (Inferência de Layout)

Com base nos acessos a `param_1` e desreferências posteriores, infere-se a seguinte estrutura para a entidade principal (`Entidade`) e uma subestrutura apontada pelo offset `0x188` (`Animacao*` ou `EstadoVisual*`).

### Estrutura Principal: `Entidade` (base: `param_1`)
| Offset | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `0x80` | `uint32_t` | `frameAtual` / `indiceFrame` | Comparado com `totalFrames - 1`. |
| `0x11c` | `uint32_t` | `totalFrames` / `numFrames` | Usado para calcular limite superior (`- 1`). |
| `0x124` | `int32_t` | `tipoEntidade` / `estadoPrincipal` | Verifica se `< 2`. |
| `0x128` | `TabelaAnimacao*` | `pTabelaAnimacao` | Ponteiro para estrutura com offsets de frame. |
| `0x188` | `EstadoAnimacao*` | `pEstadoAnimacao` | Estrutura de destino onde os valores são escritos. |

### Subestrutura: `TabelaAnimacao` (base: `*(param_1 + 0x128)`)
| Offset | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `0x0c` | `uint32_t` | `framePadrao` / `idFrameNormal` | Lido se `frameAtual < totalFrames - 1`. |
| `0x48` | `uint32_t` | `frameFinal` / `idFrameLoop` | Lido se `frameAtual >= totalFrames - 1`. |

### Subestrutura: `EstadoAnimacao` (base: `*(param_1 + 0x188)` / `iVar1`)
| Offset | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `0x14` | `uint32_t` | `contadorTempo` / `timer` | Zerado (`= 0`). |
| `0x18` | `uint32_t` | `flagsAnimacao` / `estadoInterno` | Zerado (`= 0`). |
| `0x1c` | `uint32_t` | `frameAlvo` / `idFrameAtivo` | Recebe o valor calculado (`uVar2` ou `1`). |

## 4. Análise Passo a Passo

1.  **Recupera Estado de Animação:** Obtém o ponteiro `pEstadoAnimacao` do offset `0x188` da entidade (`iVar1`).
2.  **Verifica Tipo/Estado Principal (`offset 0x124`):**
    *   **Se `< 2` (Tipos 0 ou 1):**
        1.  Verifica se o frame atual (`offset 0x80`) é **menor** que o total de frames menos 1 (`offset 0x11c - 1`).
        2.  **Verdadeiro (Frame intermediário):** Lê `framePadrao` do offset `0x0c` da `TabelaAnimacao` (`offset 0x128`).
        3.  **Falso (Último frame ou além):** Lê `frameFinal` do offset `0x48` da `TabelaAnimacao`.
        4.  Escreve o valor lido em `pEstadoAnimacao->frameAlvo` (`offset 0x1c`).
    *   **Se `>= 2` (Tipos 2+):**
        1.  Define `pEstadoAnimacao->frameAlvo` (`offset 0x1c`) como **1** (constante).
3.  **Reseta Estado Interno:** Zera `pEstadoAnimacao->contadorTempo` (`offset 0x14`) e `pEstadoAnimacao->flagsAnimacao` (`offset 0x18`).
4.  **Retorno.**

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`) identificada.** A função realiza apenas manipulação de memória (loads/stores) e lógica condicional.

## 6. Pseudocódigo Limpo (C-style)

```c
// Estruturas inferidas (ver seção 3 para offsets)
struct TabelaAnimacao {
    // ... outros campos ...
    uint32_t framePadrao;   // Offset 0x0C
    // ... padding ...
    uint32_t frameFinal;    // Offset 0x48
};

struct EstadoAnimacao {
    // ... outros campos ...
    uint32_t contadorTempo; // Offset 0x14
    uint32_t flagsAnimacao; // Offset 0x18
    uint32_t frameAlvo;     // Offset 0x1C
};

struct Entidade {
    // ... outros campos ...
    uint32_t frameAtual;        // Offset 0x80
    uint32_t totalFrames;       // Offset 0x11C
    int32_t  tipoEntidade;      // Offset 0x124
    TabelaAnimacao* pTabelaAnim; // Offset 0x128
    // ... padding ...
    EstadoAnimacao* pEstadoAnim; // Offset 0x188
};

void AtualizarEstadoAnimacaoEntidade(Entidade* pEnt) {
    EstadoAnimacao* pAnimState = pEnt->pEstadoAnim; // Offset 0x188
    uint32_t frameAlvoCalculado;

    // Lógica baseada no tipo da entidade (offset 0x124)
    if (pEnt->tipoEntidade < 2) {
        // Verifica se não está no último frame (offset 0x80 vs 0x11C)
        // Nota: comparação unsigned implica cuidado com underflow se totalFrames == 0,
        // mas assumimos totalFrames > 0 em contexto de jogo.
        if (pEnt->frameAtual < (pEnt->totalFrames - 1)) {
            // Frame intermediário: usa frame padrão da tabela (offset 0x0C)
            frameAlvoCalculado = pEnt->pTabelaAnim->framePadrao;
        } else {
            // Último frame (ou posterior): usa frame final/loop da tabela (offset 0x48)
            frameAlvoCalculado = pEnt->pTabelaAnim->frameFinal;
        }
        pAnimState->frameAlvo = frameAlvoCalculado; // Offset 0x1C
    } else {
        // Tipos 2+: Força frame alvo para 1 (inferência: estado especial/fixo)
        pAnimState->frameAlvo = 1;
    }

    // Reseta contadores/flags do estado de animação (offsets 0x14, 0x18)
    pAnimState->contadorTempo = 0;
    pAnimState->flagsAnimacao = 0;
}
```