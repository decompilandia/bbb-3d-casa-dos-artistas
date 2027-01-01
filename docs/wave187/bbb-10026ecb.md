## Relatório de Análise: `FUN_10026ecb`

### 1. Informações Gerais
*   **Endereço:** `0x10026ECB`
*   **Convenção de Chamada:** `__thiscall` (método de instância C++)
*   **Nome Provável:** `ValidateOrGetTargetEntity` / `GetValidTarget` (inferência)
*   **Retorno:** `int` (Ponteiro/Handle para entidade validada ou 0/NULL)

### 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `ThisClass*` | Ponteiro `this` para a instância do objeto chamador (provavelmente um Controller, AI ou Player). |
| `[ESP+4]` | `param_2` | `int` (Entity Handle/Ptr) | Handle ou ponteiro de uma entidade candidata a ser validada. |

### 3. Estruturas e Globais (Offsets em `param_1` / `this`)
| Offset | Tipo Provável | Descrição | Contexto |
| :--- | :--- | :--- | :--- |
| `+0x240` | `int` (Entity Handle/Ptr) | **`m_TargetEntity`** ou **`m_CurrentTarget`** (inferência) | Entidade alvo principal armazenada no objeto. |
| `+0x244` | `int` (Entity Handle/Ptr) | **`m_SecondaryTarget`** ou **`m_LastTarget`** (inferência) | Entidade alvo secundária/alternativa armazenada no objeto. |

### 4. Chamadas Importantes
| Endereço | Função | Assinatura Estimada | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100281A3` | `FUN_100281a3` | `int __cdecl(int* entityPtr)` | **Validador de Entidade.** Recebe ponteiro para o handle da entidade (`&param_2`). Retorna `0` se **válida/existente**, não-zero se **inválida/nula/removida** (inferência baseada na lógica `if (iVar1 == 0)`). Pode atualizar o valor apontado. |

### 5. Passo a Passo (Lógica Reversa)
1.  **Validação Externa:** Chama `FUN_100281a3(&param_2)` passando o endereço do parâmetro de entrada.
    *   Se a entidade em `param_2` for **inválida** (função retorna != 0), pula para o final e retorna `param_2` (provavelmente 0 ou handle inválido).
2.  **Checagem de Identidade (Lista Branca):** Se a entidade é **válida** (`iVar1 == 0`), verifica se `param_2` **NÃO** é igual ao alvo principal (`this+0x240`) **E** **NÃO** é igual ao alvo secundário (`this+0x244`).
3.  **Rejeição de "Outsiders":** Se a entidade válida **não** for nenhum dos dois alvos conhecidos/permitidos armazenados no objeto, zera `param_2` (`param_2 = 0`).
4.  **Retorno:** Retorna o handle validado (se for alvo conhecido) ou 0 (se inválido ou não permitido).

### 6. Pseudocódigo Limpo (C++)

```cpp
// Inferência: Classe proprietária (ex: CAIController, CPlayer)
class EntityController {
    // Offsets baseados em param_1 + 0x240 / 0x244
    EntityHandle m_PrimaryTarget;   // 0x240
    EntityHandle m_SecondaryTarget; // 0x244

public:
    // Verifica se a entidade candidata é válida E se é um dos alvos "conhecidos" deste controller.
    // Retorna o handle se permitido, caso contrário 0.
    EntityHandle ValidateTarget(EntityHandle candidate) {
        // 1. Valida existência/estado da entidade via engine/sistema global.
        //    FUN_100281a3 retorna 0 = Sucesso/Válido (inferência).
        //    Passa por referência pois a função pode corrigir/atualizar o handle.
        if (ValidateEntityHandle(&candidate) != 0) {
            // Entidade inválida (morta, removida, nula) -> retorna o resultado da validação (provavelmente 0)
            return candidate; 
        }

        // 2. Entidade é válida. Verifica se é um alvo "autorizado" conhecido por este controller.
        bool isPrimary   = (candidate == this->m_PrimaryTarget);
        bool isSecondary = (candidate == this->m_SecondaryTarget);

        // 3. Se NÃO é primário E NÃO é secundário -> Rejeita (retorna 0).
        if (!isPrimary && !isSecondary) {
            candidate = 0; // NULL / INVALID_HANDLE
        }

        return candidate;
    }

private:
    // Assinatura inferida da chamada externa
    extern int ValidateEntityHandle(int* pHandle); // 0x100281A3
};
```

### 7. Observações Finais
*   **Semântica de `FUN_100281a3`:** A lógica `if (iVar1 == 0)` sugere convenção de retorno "0 = Sucesso/OK" (estilo HRESULT/BOOL invertido ou checagem de erro). Se a entidade for inválida, a função retorna erro != 0 e o `candidate` original é retornado (provavelmente 0).
*   **Propósito:** Funciona como um **gatekeeper de alvos**. Garante que o controller só processe/aceite comandos referentes a entidades que ele já está rastreando (`0x240`, `0x244`) e que ainda existem no mundo.
*   **Uso Provável:** Chamado ao receber evento de dano, comando de movimento ou interação, para confirmar se o `target` do evento pertence ao conjunto de alvos válidos da IA/Jogador.