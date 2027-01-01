## Relatório de Análise: `FUN_1006afb9` (Destrutor/Desalocador de Objeto)

### 1. Nome Provável
**`Object_Destructor`** ou **`Class_Delete`** (inferência)
*   Padrão clássico de "Vector Deleting Destructor" do MSVC: chama o destrutor lógico (`FUN_1006afd5`) e, se a flag mais baixa estiver setada (`param_2 & 1`), chama o operador `delete` / liberador de memória (`FUN_10069565`).

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `this` | `void*` / `Class*` | Ponteiro para a instância do objeto (parâmetro `param_1`). |
| `AL` / Stack | `flags` | `uint8_t` | Flags de controle de desalocação (parâmetro `param_2`). Bit 0 (`0x1`): se setado, libera memória após destrutor. |

### 3. Passo a Passo
1.  **Chama Destrutor Lógico:** Invoca `FUN_1006afd5()` (provavelmente o destrutor `~Class()` ou `Release()`) passando `this` implicitamente via `ECX`.
2.  **Verifica Flag de Liberação:** Testa o bit menos significativo de `param_2` (`param_2 & 1`).
3.  **Libera Memória (Condicional):** Se a flag estiver setada, chama `FUN_10069565(this)` para desalocar o bloco de memória do objeto (equivalente a `operator delete` ou `free`).
4.  **Retorna Ponteiro:** Retorna o ponteiro `this` original em `EAX` (convenção de *vector deleting destructor* para permitir encadeamento em arrays).

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso direto a globais ou offsets de estrutura identificado neste trecho.* O acesso a membros ocorre dentro de `FUN_1006afd5`.

### 5. Chamadas Importantes
| Endereço | Nome Sugerido | Função Presumida |
| :--- | :--- | :--- |
| `FUN_1006afd5` | `Object_Dtor_Logic` / `Release` | Destrutor lógico: libera recursos internos (texturas, buffers, referências), **não** libera o `this`. |
| `FUN_10069565` | `Mem_Free` / `Operator_Delete` | Liberador de memória global do motor (provavelmente wrapper de `free` ou pool allocator). |

### 6. Pseudocódigo Limpo (C++)

```cpp
// Convenção: __thiscall (this em ECX)
// Assinatura típica de "Vector Deleting Destructor" do MSVC
Class* __thiscall Object_VectorDeletingDestructor(Class* this, uint8_t flags)
{
    // 1. Executa lógica de destruição (fecha handles, decrementa refs, etc.)
    //    'this' passado implicitamente em ECX para FUN_1006afd5
    Object_Dtor_Logic(this);          // FUN_1006afd5()

    // 2. Se bit 0 de flags == 1, libera a memória do próprio objeto
    //    Padrão: delete this; (flags=1) vs ~Class() apenas (flags=0)
    if ((flags & 1) != 0)             // (param_2 & 1)
    {
        Mem_Free(this);               // FUN_10069565(this)
    }

    // 3. Retorna this (útil para 'vector deleting destructor' em arrays)
    return this;
}
```

---
**Notas de Inferência:**
*   A assinatura `__thiscall` com `byte param_2` e o padrão `call dtor; test flag; call free; ret` é a assinatura canônica do **Vector Deleting Destructor** gerado pelo compilador Microsoft Visual C++ (versões 6.0 a 2010+).
*   `FUN_1006afd5` é o **destrutor escalar** (scalar destructor).
*   `FUN_10069565` é o **operador delete** escalar ou função de free do motor.
*   O retorno de `param_1` (`this`) permite que o *vector deleting destructor* (versão para arrays) itere sobre os elementos decrementando o ponteiro.