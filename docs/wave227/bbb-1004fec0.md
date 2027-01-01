## Relatório de Análise: `FUN_1004fec0`

### 1. Nome Provável
**`Entity_GetHealth`** ou **`Entity_GetFloatProperty_0x274`** (inferência)
*   *Razão:* A função lê um valor `float` em um offset fixo (`0x274`) de uma estrutura de entidade/objeto. Em jogos, offsets nessa faixa (perto de 600 bytes) costumam armazenar estado dinâmico como **vida (health)**, energia, cooldowns ou posição física (ex: velocidade Y).

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (Fastcall) | `Entity*` / `void*` | `entityPtr` | Ponteiro para a estrutura da entidade/objeto do jogo. |

---

### 3. Passo a Passo
1.  Recebe o ponteiro base da entidade em `ECX` (`param_1`).
2.  Calcula o endereço absoluto somando o offset **`0x274`** ao ponteiro base.
3.  Realiza o *dereference* (leitura) de um valor **`float`** (32 bits / 4 bytes) nesse endereço.
4.  Retorna o valor carregado no registrador de ponto flutuante `ST(0)` (convenção `float10` / x87).

---

### 4. Globais / Estruturas (Offsets)
| Offset | Tamanho | Tipo Provável | Contexto (Inferência) |
| :--- | :--- | :--- | :--- |
| **`+0x274`** | 4 bytes | `float` | **Campo de estado numérico.** Candidatos: `health` (vida atual), `maxHealth`, `stamina`, `shield`, `timer`, `scale`, `speed`. (inferência) |

> **Nota sobre a Estrutura:** O offset `0x274` (628 decimal) sugere uma estrutura de entidade de tamanho médio/grande, típica de engines como Blitz3D onde a struct `TEntity` ou similar contém matrizes de transformação, ponteiros para mesh, lista de filhos, e por fim campos de gameplay.

---

### 5. Chamadas Importantes
**Nenhuma.** Função *leaf* (folha) — apenas acesso a memória e retorno.

---

### 6. Pseudocódigo Limpo

```c
// Convenção de chamada: __fastcall (param_1 em ECX)
// Retorno: float em ST(0) (x87)

float Entity_GetHealth(Entity* entityPtr)  // (inferência: nome semântico baseado no offset)
{
    // Offset 0x274: Campo float genérico (provavelmente vida/energia)
    return entityPtr->field_274; 
}

// Definição de estrutura parcial para contexto (inferência)
struct Entity {
    // ... 0x270 bytes de campos anteriores (matrizes, ponteiros, flags, etc) ...
    float field_274;  // +0x274 - Valor lido por esta função
    // ... demais campos ...
};
```

---

### 7. Observações Finais
*   **Simplicidade:** Trata-se de um *getter* trivial otimizado pelo compilador (Blitz3D compila para C nativo via BB2C/BlitzCC).
*   **Uso Provável:** Chamado em loops de HUD (desenhar barra de vida), sistemas de dano (`if (GetHealth(e) <= 0) Kill(e)`), ou IA (decisão baseada em vida baixa).
*   **Verificação Recomendada:** Cruzar referências (XREFs) para ver onde é chamado. Se usado em `DrawText`/`DrawHUD` → **Vida**. Se usado em `MoveEntity`/física → **Velocidade/Força**.