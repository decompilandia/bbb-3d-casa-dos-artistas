# Relatório de Análise: `FUN_1002eee4`

## 1. Informações Gerais
*   **Endereço:** `0x1002eee4`
*   **Convenção de Chamada:** `__thiscall` (método de instância C++)
*   **Tamanho:** Pequeno (apenas 2 atribuições de memória)
*   **Contexto:** Jogo Blitz3D (BBB3D / Casa dos Artistas)

---

## 2. Nome Provável
*   **`SetVector2DComponents`** ou **`SetPositionXY`** (inferência)
*   **Razão:** A função escreve dois valores `undefined4` (provavelmente `float` ou `int`) em offsets consecutivos (`0x60` e `0x64`), típico de componentes X/Y de um vetor 2D ou coordenadas de posição.

---

## 3. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (this) | `this` | `ClassType*` | Ponteiro para a instância do objeto (estrutura desconhecida). |
| `param_2` | `valueX` / `x` | `float` ou `int` | Valor a ser escrito no offset `0x60`. |
| `param_3` | `valueY` / `y` | `float` ou `int` | Valor a ser escrito no offset `0x64` (100 decimal). |

> **Nota:** Blitz3D usa `float` para coordenadas 3D/2D na maioria das estruturas internas (TEntity, TMesh, etc.), mas `int` é possível para índices ou contadores. O tipo `undefined4` indica apenas 4 bytes.

---

## 4. Passo a Passo (Análise Lógica)
1.  **Entrada:** Recebe ponteiro `this` em `ECX` e dois argumentos de 4 bytes na pilha/registradores (`param_2`, `param_3`).
2.  **Escrita Offset 0x60:** Armazena `param_2` no endereço `this + 0x60` (96 decimal).
3.  **Escrita Offset 0x64:** Armazena `param_3` no endereço `this + 0x64` (100 decimal).
4.  **Retorno:** Retorna ao chamador (`ret`). Não há valor de retorno explícito (`void`).

---

## 5. Globais, Estruturas e Offsets
Nenhuma variável global acessada diretamente. Acesso apenas a campos da estrutura apontada por `this`.

| Offset (Hex) | Offset (Dec) | Tamanho | Uso Observado | Comentário |
| :--- | :--- | :--- | :--- | :--- |
| `0x60` | 96 | 4 bytes | `param_2` | Primeiro componente (X / Largura / Valor A). |
| `0x64` | 100 | 4 bytes | `param_3` | Segundo componente (Y / Altura / Valor B). |

**Estrutura Parcial Inferida (inferência):**
```c
struct UnknownStruct {
    // ... 96 bytes de padding/campos anteriores ...
    // offset 0x60
    float field_60_x; // ou int
    float field_64_y; // ou int
    // ...
};
```
*Offsets `0x60`/`0x64` sugerem uma estrutura de tamanho considerável (>= 104 bytes), compatível com objetos de entidade/gráficos do Blitz3D (ex: `TEntity` + campos customizados).*

---

## 6. Chamadas Importantes (Calls)
**Nenhuma.** Função *leaf* (folha) — apenas escrita de memória.

---

## 7. Pseudocódigo Limpo

```cpp
// Inferência de tipos: 'float' é o padrão Blitz3D para coords, mas 'int' possível.
// Nome da classe desconhecido -> 'GameObject' genérico.

void __thiscall GameObject::SetComponentsXY(GameObject* this, float x, float y)
{
    // Offset 0x60 (96)
    this->field_60_x = x; 
    
    // Offset 0x64 (100)
    this->field_64_y = y;
}
```

**Alternativa com `int` (se flags/índices):**
```cpp
void __thiscall GameObject::SetIntPair(GameObject* this, int valA, int valB)
{
    this->field_60 = valA;
    this->field_64 = valB;
}
```