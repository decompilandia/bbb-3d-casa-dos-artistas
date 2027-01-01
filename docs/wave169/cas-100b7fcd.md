# Relatório de Análise: `FUN_100b7fcd`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100b7fcd`
*   **Nome Sugerido:** `ProcessarEstadoEntidade_ConfigurarTimer` (inferência)
*   **Assinatura:** `void __cdecl ProcessarEstadoEntidade_ConfigurarTimer(int* pEntidade)`

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int*` | Ponteiro para a estrutura da entidade/objeto do jogo (provavelmente `TEntity` ou similar do Blitz3D). |

## 3. Estruturas e Offsets (Inferidos do Uso)
*Baseado em `param_1` (ponteiro base da entidade).*

| Offset | Tipo | Nome Sugerido | Uso Contexto |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int*` | `pComportamento` / `pVTable` | Ponteiro para uma estrutura de comportamento ou vtable. Verificado se não nulo. |
| `+0x10` | `char` / `bool` | `flagEspecial` / `bAtivo` | Flag booleana. Se verdadeira (não zero), define timer longo (200) e zera offset `0x10c`. |
| `+0x14` | `int` | `timer` / `contadorFrames` | Recebe valor `200` ou `100` dependendo da flag em `+0x10`. |
| `+0x10c` | `int` | `subEstado` / `contadorInterno` | Zeraado apenas quando flag `+0x10` é verdadeira. |
| `+0x24` (no objeto `+0x04`) | `void (__cdecl*)(int*, int)` | `fnCallbackEstado` | Função virtual/membro chamada com args `(pEntidade, 1)`. |

## 4. Chamadas Importantes
1.  **`(**(code **)(*(int *)(param_1 + 4) + 0x24))(param_1, 1)`**
    *   Chamada indireta via ponteiro em `param_1 + 0x04` (offset `0x24` nessa sub-estrutura).
    *   Passa a própria entidade (`param_1`) e o valor constante `1`.
    *   Provavelmente notifica mudança de estado ou inicializa comportamento específico (inferência).

## 5. Passo a Passo (Lógica de Alto Nível)
1.  **Verifica Comportamento Válido:** Checa se `pEntidade->pComportamento` (offset `+0x04`) não é nulo.
2.  **Executa Callback de Entrada:** Se válido, chama a função virtual no offset `0x24` do comportamento, passando `(pEntidade, 1)`.
3.  **Verifica Flag de Condição Especial:** Testa `pEntidade->flagEspecial` (offset `+0x10`).
4.  **Ramo Verdadeiro (Flag Ativa):**
    *   Zera `pEntidade->subEstado` (offset `+0x10c`).
    *   Define `pEntidade->timer` (offset `+0x14`) = **200**.
    *   Retorna.
5.  **Ramo Falso (Flag Inativa):**
    *   Define `pEntidade->timer` (offset `+0x14`) = **100**.
6.  **Fim.**

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida para a entidade principal
typedef struct Entidade {
    // ... campos 0x00 a 0x03
    void*           pComportamento;      // +0x04
    // ... campos 0x08 a 0x0F
    char            flagEspecial;        // +0x10
    // ... campos 0x11 a 0x13
    int             timer;               // +0x14
    // ... campos 0x18 a 0x10B
    int             subEstado;           // +0x10C
    // ...
} Entidade;

// Estrutura inferida para o comportamento (VTable/Interface)
typedef struct ComportamentoVTable {
    // ... 0x00 a 0x20
    void (__cdecl *fnCallbackEstado)(Entidade* pEnt, int arg); // +0x24
    // ...
} ComportamentoVTable;

void ProcessarEstadoEntidade_ConfigurarTimer(Entidade* pEnt)
{
    // 1. Valida ponteiro de comportamento
    if (pEnt->pComportamento != NULL)
    {
        // 2. Chama callback virtual (offset 0x24 na vtable do comportamento)
        // Inferência: arg '1' pode indicar "Estado: Iniciar" ou "Tipo: Principal"
        ComportamentoVTable* vtable = *(ComportamentoVTable**)pEnt->pComportamento;
        if (vtable->fnCallbackEstado != NULL) {
            vtable->fnCallbackEstado(pEnt, 1);
        }

        // 3. Lógica de configuração de timer baseada em flag
        if (pEnt->flagEspecial != 0) // (inferência: flag booleana)
        {
            pEnt->subEstado = 0;      // +0x10C
            pEnt->timer = 200;        // +0x14 (inferência: frames/ticks ~3.3s a 60fps)
        }
        else
        {
            pEnt->timer = 100;        // +0x14 (inferência: frames/ticks ~1.6s a 60fps)
        }
    }
}
```