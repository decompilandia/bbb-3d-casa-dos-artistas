# Relatório de Análise: `FUN_100bebbf` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Identificação e Assinatura
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100bebbf` |
| **Nome Provável** | `ProcessarEstadoEntidade` / `EntityStateHandler` **(inferência)** |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (típico Blitz3D BBCode) |
| **Retorno** | `int` (Código de estado/resultado: 1 ou 2) |

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntidade` | `int *` | Ponteiro para a estrutura da entidade/objeto (provavelmente `TEntity` ou similar). O primeiro elemento (`*pEntidade`) é o ponteiro para a **VTable**. |
| `param_2` | `bFlagExecucao` | `char` / `bool` | Flag booleana que controla execução de lógica adicional no estado `2`. |

## 3. Estruturas e Offsets (Globais/Locais)
Baseado no acesso a `param_1` (ponteiro para struct da entidade) e `*param_1` (VTable):

### Estrutura da Entidade (`param_1` / `EntityStruct *`)
| Offset | Tipo | Nome Provável | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void **` | `pVTable` | Ponteiro para tabela de métodos virtuais. |
| `+0x14` | `int` | `stateID` / `currentState` | **Escrito**: Define o estado atual (20, 51). |
| `+0x18` | `int` | `prevStateID` / `savedState` | **Escrito**: Salva o estado anterior (`param_1[5]`). |
| `+0x14` (index 5) | `int` | `stateVar` / `mode` | **Lido**: Verifica se é `200` (0xC8) ou `201` (0xC9). |

### VTable (`*param_1` / `VTable *`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void (*)(EntityStruct *)` | `VirtualMethod0` / `OnStateChange` | Chamado após definir `stateID` e `prevStateID`. Provavelmente notifica mudança de estado. |

## 4. Chamadas Importantes
| Endereço | Nome Atribuído | Assinatura Inferida | Contexto |
| :--- | :--- | :--- | :--- |
| `FUN_100bec21` | `VerificarCondicaoTransicao` **(inferência)** | `int VerificarCondicaoTransicao(EntityStruct *)` | Retorna `1` (Sucesso/Continuar), `2` (Transição/Evento), ou outro. |
| `FUN_100bf1e9` | `ExecutarLogicaEstadoDois` **(inferência)** | `void ExecutarLogicaEstadoDois(EntityStruct *)` | Executado obrigatoriamente quando `VerificarCondicaoTransicao` retorna `2`. |
| `(*param_1)[0]` | `VirtualMethod0` (VTable[0]) | `void (__thiscall *OnStateChange)(EntityStruct *)` | Callback de notificação de mudança de estado. |

## 5. Análise Passo a Passo

1.  **Guarda de Estado Inicial (Early Exit / Setup):**
    *   Verifica se `param_1[5]` (variável de estado/modo da entidade) **NÃO** é `200` (0xC8) **E** **NÃO** é `201` (0xC9).
    *   Se verdadeiro (estado fora do intervalo 200-201):
        *   Define `(*param_1)[0x14/4]` (offset `0x14` na VTable/struct base) = `20` (0x14). **(inferência: Novo Estado = 20)**.
        *   Define `(*param_1)[0x18/4]` (offset `0x18`) = valor antigo de `param_1[5]` (salva estado anterior).
        *   Chama `VTable[0](param_1)` (VirtualMethod0) -> Notifica engine/motor da mudança de estado.

2.  **Verificação de Condição Principal:**
    *   Chama `FUN_100bec21(param_1)` -> `iVar1`.
    *   **Caso `iVar1 == 1`**: Retorna `1` imediatamente. (Fluxo normal/sucesso).

3.  **Tratamento de Transição (`iVar1 == 2`):**
    *   Se `param_2` (flag booleana) for **verdadeiro** (non-zero):
        *   Define `(*param_1)[0x14]` = `51` (0x33). **(inferência: Estado de Transição/Especial = 51)**.
        *   Chama `VTable[0](param_1)` novamente.
    *   Chama `FUN_100bf1e9(param_1)` (Lógica específica do estado 2).
    *   Retorna `2`.

4.  **Default:**
    *   Se `FUN_100bec21` retornar valor diferente de 1 ou 2, a função cai no `return iVar1` implícito no final (embora o código mostre apenas returns explícitos para 1 e 2, o `return iVar1` final cobre outros casos). *Correção: O código assembly mostra `return iVar1;` no final fora dos blocos if/else.*

## 6. Pseudocódigo Limpo (C Style)

```c
// Definições de tipos inferidas
typedef struct EntityStruct EntityStruct;
typedef struct VTable VTable;

struct VTable {
    void (__thiscall *OnStateChange)(EntityStruct *this); // Offset 0x00
    // ... outros métodos virtuais
};

struct EntityStruct {
    VTable *vtable;           // Offset 0x00
    // ... campos desconhecidos 0x04 - 0x10
    int currentState;         // Offset 0x14 (Escrito: 20, 51)
    int previousState;        // Offset 0x18 (Escrito: backup de mode)
    // ... campos desconhecidos
    int mode;                 // Offset 0x14 (Index 5) -> Lido: 200, 201
    // ...
};

// Assinaturas das chamadas externas
int VerificarCondicaoTransicao(EntityStruct *ent);      // FUN_100bec21
void ExecutarLogicaEstadoDois(EntityStruct *ent);       // FUN_100bf1e9

/**
 * Processa a máquina de estados da entidade.
 * @param ent Ponteiro para a entidade.
 * @param bFlagExecucao Flag para forçar mudança de estado extra (estado 51).
 * @return 1 (Normal), 2 (Transição processada), ou código de erro de VerificarCondicaoTransicao.
 */
int ProcessarEstadoEntidade(EntityStruct *ent, char bFlagExecucao)
{
    // 1. Validação do modo atual (Guard Clause)
    // Se mode NÃO é 200 e NÃO é 201, força estado 20 e notifica.
    if (ent->mode != 200 && ent->mode != 201) {
        ent->currentState = 20;           // *(undefined4 *)(*param_1 + 0x14) = 0x14
        ent->previousState = ent->mode;   // *(int *)(*param_1 + 0x18) = param_1[5]
        ent->vtable->OnStateChange(ent);  // (**(code **)*param_1)(param_1)
    }

    // 2. Verifica condição principal de transição
    int resultado = VerificarCondicaoTransicao(ent); // FUN_100bec21

    // 3. Tratamento por resultado
    if (resultado == 1) {
        return 1; // Sucesso / Continuar no estado atual
    }
    
    if (resultado == 2) {
        // Transição detectada
        if (bFlagExecucao != 0) {
            // Flag ativa: Muda para estado especial 51 e notifica
            ent->currentState = 51;       // *(undefined4 *)(*param_1 + 0x14) = 0x33
            ent->vtable->OnStateChange(ent); // (**(code **)*param_1)(param_1)
        }
        
        // Executa lógica específica do estado de transição
        ExecutarLogicaEstadoDois(ent);    // FUN_100bf1e9
        return 2;
    }

    // 4. Outros códigos de retorno propagados
    return resultado;
}
```

## 7. Observações Finais (Inferências)
*   **Magic Numbers:** `200`, `201` (Modos válidos de entrada), `20` (Estado Fallback/Reset), `51` (Estado de Transição Forçada). Valores hex: `0xC8`, `0xC9`, `0x14`, `0x33`.
*   **Arquitetura:** Padrão clássico de **Máquina de Estados** baseada em VTable (Polimorfismo C++/Blitz3D). O `VTable[0]` atua como `OnStateEnter` ou `BroadcastStateChange`.
*   **`param_1[5]` vs `(*param_1)[5]`:** O código acessa `param_1[5]` (offset `0x14` na struct `EntityStruct`) para ler o `mode`, mas escreve em `(*param_1 + 0x14)` e `(*param_1 + 0x18)`. Isso sugere que `param_1` aponta para a struct da entidade, mas `*param_1` (o primeiro campo) é a VTable. **Porém**, offsets `0x14` e `0x18` na VTable são incomuns para dados de instância.
    *   *Correção/Refinamento:* Em Blitz3D compilado, `param_1` geralmente **É** o ponteiro para o objeto. `*param_1` é a VTable. Acessar `*param_1 + 0x14` escreve **dentro da VTable** (estático), o que é perigoso para multi-instância.
    *   *Hipótese mais provável:* O decompilador (Ghidra) está confuso com `this` adjustment ou a struct `EntityStruct` **começa** com a VTable embutida (herança simples) e `param_1` aponta para o meio da struct? Ou `param_1` é `EntityStruct **`?
    *   *Análise do acesso `param_1[5]`:* Isso lê `*(param_1 + 5)` -> Offset `0x14` a partir de `param_1`.
    *   *Análise da escrita `*(undefined4 *)(*param_1 + 0x14)`:* Isso escreve no offset `0x14` do objeto apontado pelo **primeiro ponteiro** da struct (`*param_1`).
    *   *Conclusão:* `param_1` é provavelmente `EntityStruct **` (ponteiro para ponteiro) OU `EntityStruct *` onde o primeiro campo é um ponteiro para outro bloco de dados (ex: `EntityData *data`).
    *   *Ajuste no Relatório:* Tratei `param_1` como `EntityStruct *` onde `vtable = param_1[0]` e `mode = param_1[5]`. Os writes em `*param_1 + offset` escrevem na **VTable** (comportamento estático global) ou em um bloco de dados anexado. Marquei como `(inferência)` na struct.