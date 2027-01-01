# Relatório de Análise: `FUN_100bf1e9`

## 1. Informações Gerais
*   **Endereço:** `0x100BF1E9`
*   **Convenção de Chamada:** Provavelmente `thiscall` (ECX/primeiro argumento = ponteiro para objeto) ou `stdcall`/`cdecl` com ponteiro explícito.
*   **Nome Provável:** `Entity_HandleStateTransition` ou `Object_UpdateStateTimer` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int*` / `Entity*` | Ponteiro para a estrutura do objeto/entidade (`this`). |

## 3. Estruturas e Offsets (Inferidos do Uso)
*Baseado em `param_1` (ponteiro base da estrutura).*

| Offset | Tipo | Nome Provável | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int*` / `VTable*` | `pVTable` / `pComponent` | Ponteiro para tabela virtual ou subcomponente. Verificado se não nulo. |
| `+0x10` | `char` / `bool` | `bFlag` / `bIsActive` | Flag de condição (byte). Testado `!= 0`. |
| `+0x14` | `int` / `float` | `timer` / `stateTimer` / `delay` | Recebe valor `200` ou `100` (provavelmente milissegundos ou ticks). |
| `+0x10C` | `int` | `stateVar` / `counter` / `subState` | Zerado (`0`) quando flag em `+0x10` é verdadeira. |

**VTable / Interface em `+0x04`:**
| Offset na VTable | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x24` | `void (*)(int*, int)` | Função virtual chamada com `(this, 1)`. Provavelmente `SetState`, `Notify` ou `HandleEvent`. |

## 4. Chamadas Importantes
1.  **`*(code **)(*(int *)(param_1 + 4) + 0x24)` (Call Virtual)**
    *   **Endereço:** Offset `0x24` da vtable apontada por `param_1+4`.
    *   **Argumentos:** `(param_1, 1)`.
    *   **Propósito:** Notifica componente/sistema de uma mudança de estado ou evento (ID 1).

## 5. Passo a Passo (Lógica)
1.  **Verificação de Componente:** Checa se o ponteiro no offset `+0x04` (`pVTable`/`pComponent`) não é nulo.
2.  **Chamada Virtual (Se Válido):** Se o componente existe, chama a função virtual no offset `0x24` da vtable desse componente, passando `this` (`param_1`) e o inteiro `1`.
3.  **Verificação de Flag Interna:** Checa o byte no offset `+0x10` (`bFlag`).
4.  **Ramo Verdadeiro (Flag Setada):**
    *   Zera o inteiro no offset `+0x10C` (`stateVar = 0`).
    *   Define o timer no offset `+0x14` como **200**.
    *   Retorna.
5.  **Ramo Falso (Flag Limpa):**
    *   Define o timer no offset `+0x14` como **100**.
    *   Retorna.
6.  **Caso Componente Nulo:** Se `param_1+4` for 0, a função retorna imediatamente sem alterar `+0x14` nem `+0x10C`.

## 6. Pseudocódigo Limpo (C-style)

```c
// Estrutura inferida para o objeto principal (param_1)
typedef struct Entity {
    // +0x00: void* vtable_main; // Não acessado diretamente
    void*       pComponent;     // +0x04: Ponteiro para subcomponente/vtable secundária
    // +0x08 .. +0x0C: padding/outros campos
    char        bFlag;          // +0x10: Flag de condição (bool/char)
    int         timer;          // +0x14: Timer/Delay (ms ou ticks)
    // +0x18 .. +0x108: padding/outros campos
    int         stateVar;       // +0x10C: Variável de estado/contador
    // ...
} Entity;

// Estrutura da VTable do Componente (apontada por pComponent)
typedef struct ComponentVTable {
    // ... 8 entradas anteriores (0x00 a 0x20) ...
    void (*Func_0x24)(Entity* this, int arg1); // +0x24
    // ...
} ComponentVTable;

void Entity_HandleStateTransition(Entity* this)
{
    // 1. Verifica se o subcomponente existe
    if (this->pComponent != NULL)
    {
        // 2. Chama virtual: Offset 0x24 da vtable do componente
        //    Provavelmente notifica mudança de estado (arg=1)
        ComponentVTable* vtable = (ComponentVTable*)this->pComponent;
        vtable->Func_0x24(this, 1);

        // 3. Verifica flag interna do objeto
        if (this->bFlag != 0)
        {
            // 4. Ramo: Flag ativa
            this->stateVar = 0;      // +0x10C = 0
            this->timer = 200;       // +0x14 = 200
            return;
        }

        // 5. Ramo: Flag inativa
        this->timer = 100;           // +0x14 = 100
    }
    // 6. Se pComponent == NULL: nada feito (timers inalterados)
}
```