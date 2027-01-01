## Relatório de Análise: `FUN_1002da6e`

### 1. Nome Provável
**`GetEntityFloatProperty`** (inferência)  
*Alternativas:* `GetMeshVertexData`, `GetObjectFloatField`, `Entity_GetFloatArrayElement`

### 2. Assinatura e Parâmetros
```cpp
// Convenção: __thiscall (ECX = this)
float10 GetEntityFloatProperty(Entity* this, int index);
```

| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `this` (`param_1`) | `int*` / `Entity*` | Ponteiro para o objeto/entidade (estrutura com vtable). |
| `index` (`param_2`) | `int` | Índice do campo float desejado (base 0). |

**Retorno:** `float10` (valor `float` promovido para `long double`/`float10` na pilha FPU x87).

---

### 3. Passo a Passo
1.  **Chamada Virtual (Offset +4):**  
    Executa o segundo método da vtable (`vtable[1]`). Em Blitz3D, isso costuma ser `AddRef` (contagem de referência) ou um hook de sincronização/validação *antes* de acessar dados internos (inferência).
2.  **Acesso ao Array de Floats:**  
    Calcula o endereço `this[index + 1]` (ignora o primeiro `int` — geralmente o ponteiro da vtable — e acessa o array de floats subsequente).
3.  **Conversão e Retorno:**  
    Converte o `float` lido para `float10` (precisão estendida x87) e retorna em `ST(0)`.

---

### 4. Globais, Estruturas e Offsets
| Offset (relativo a `this`) | Tipo | Significado (inferência) |
|----------------------------|------|---------------------------|
| `+0` (0x0) | `void**` | Ponteiro para **vtable** (tabela de métodos virtuais). |
| `+4` (0x4) | `float` | **Início do array de floats** da entidade (ex.: posição x, y, z, escala, etc.). |
| `+4 + index*4` | `float` | Campo float alvo. |

> **Nota:** A estrutura aparenta ser:  
> ```c
> struct Entity {
>     void** vtable;      // +0
>     float data[];       // +4  (array flexível de floats)
> };
> ```

---

### 5. Chamadas Importantes
| Endereço / Expressão | Função Provável | Convenção | Observação |
|----------------------|-----------------|-----------|------------|
| `(**(code **)(*param_1 + 4))()` | `vtable[1]` → `AddRef` / `Sync` / `Validate` | `__thiscall` | Chamada **sem argumentos** além de `this`. Comum em Blitz3D para contagem de referência antes de leitura. |

---

### 6. Pseudocódigo Limpo
```cpp
// FUN_1002da6e
// Retorna um float do array interno da entidade, após chamar vtable[1].
long double __thiscall GetEntityFloatProperty(Entity* this, int index)
{
    // 1. Chamada virtual: vtable[1] (offset +4)
    //    Provavelmente AddRef() ou verificação de validade (inferência).
    this->vtable[1](this);  

    // 2. Acesso direto: this[ index + 1 ] 
    //    Como 'this' é int*, this[1] = primeiro float após vtable.
    float value = reinterpret_cast<float*>(this)[index + 1];

    // 3. Promoção para float10 (long double) no retorno x87
    return static_cast<long double>(value);
}
```

---

### 7. Observações Finais
- **Padrão Blitz3D:** Entidades frequentemente armazenam vetores (posição, rotação, escala) em um array contíguo de `float` logo após o ponteiro da vtable.
- **Índice `param_2`:**  
  - `0` → primeiro float do array (ex.: `pos.x`).  
  - `1` → segundo float (ex.: `pos.y`).  
  - `2` → terceiro float (ex.: `pos.z`).
- **Chamada `vtable[1]`:** Se for `AddRef`, a função assume que o chamador fará `Release` depois; se for validação, pode lançar exceção em entidade nula/inválida (inferência).
- **Nenhuma verificação de limites** visível no snippet — cuidado com índices fora do array (inferência).