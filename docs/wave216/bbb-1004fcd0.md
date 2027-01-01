## Relatório de Análise: `FUN_1004fcd0`

### 1. Nome Provável
`SetTargetEntity` ou `SetFocusObject` (inferência)  
*Razão: A função armazena um ponteiro/handle (`param_2`) em um campo do objeto (`+0x230`) e reseta um flag de estado (`+0x34c`), típico de definição de alvo ou foco.*

---

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (this) | `pThis` | `Entity*` / `Object*` | Ponteiro para a instância do objeto chamador. |
| `[ESP+4]` | `pTarget` | `void*` / `Entity*` | Ponteiro/handle do objeto a ser atribuído como alvo/foco. |

---

### 3. Passo a Passo
1.  **Reseta Flag de Estado**: Escreve `0` (FALSE) no offset `0x34c` do objeto (`pThis`). Provavelmente indica "não está travado", "não processou" ou "estado ocioso" (inferência).
2.  **Atribui Alvo**: Armazena o valor de `param_2` (`pTarget`) no offset `0x230` do objeto (`pThis`).
3.  **Retorno**: Finaliza a função sem valor de retorno (`void`).

---

### 4. Globais / Estruturas (Offsets)
| Offset | Tamanho | Tipo Provável | Descrição / Uso Contexto |
| :--- | :--- | :--- | :--- |
| `+0x230` | 4 bytes | `void*` / `Entity*` | **Campo `m_pTarget` / `m_pFocus`**: Armazena a referência ao objeto alvo/foco atual. |
| `+0x34C` | 1 byte | `bool` / `char` | **Campo `m_bTargetLocked` / `m_bStateFlag`**: Flag booleana resetada ao definir novo alvo. |

*Nota: Offsets extraídos diretamente do código. Nomes dos campos são inferências baseadas no padrão de uso.*

---

### 5. Chamadas Importantes
**Nenhuma.** A função realiza apenas escrita direta em memória (MOV), sem chamadas a outras funções (`CALL`).

---

### 6. Pseudocódigo Limpo

```cpp
// Classe inferida: Entity / GameObject / AIController
void __thiscall Entity::SetTarget(Entity* this, void* pTarget)
{
    // Reseta flag de estado/travamento ao trocar de alvo (inferência)
    this->m_bStateFlag_0x34C = FALSE;  // Offset +0x34C (byte)

    // Define o novo ponteiro de alvo/foco
    this->m_pTarget_0x230 = pTarget;   // Offset +0x230 (ptr/dword)
}
```