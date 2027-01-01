## Relatório de Análise: `FUN_1006bbe1`

### 1. Nome Provável
**`Entity_CallMethod_0x14`** ou **`Object_InvokeVTable5`**  
*(inferência: Função wrapper genérica que invoca o 6º método da tabela virtual (índice 5, offset 0x14) do objeto `this`, passando um argumento de contexto e um valor fixo `0`)*.

---

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `this` | `int *` | Ponteiro para o objeto (instância de classe C++). Aponta para a vtable. |
| Stack `[ESP+4]` | `arg1` | `undefined4` | Argumento genérico (provavelmente um handle, ID, ponteiro ou valor inteiro) repassado para o método virtual. |

**Convenção de Chamada:** `__thiscall` (this em `ECX`, argumentos na stack, callee limpa stack se necessário — aqui `ret 4` implícito ou caller clean-up).

---

### 3. Passo a Passo
1.  **Carrega VTable:** Lê o ponteiro da vtable armazenado no primeiro dword do objeto (`*param_1`).
2.  **Calcula Offset:** Acessa o entry no offset `0x14` (20 bytes = 5º ponteiro de função, índice 5 base 0).
3.  **Prepara Argumentos:** Empilha `0` (segundo argumento) e `param_2` (primeiro argumento).
4.  **Chamada Indireta:** Executa `CALL` para o endereço resolvido na vtable.
5.  **Retorno:** Retorna o valor original de `param_2` em `EAX` (propagação de handle/resultado).

---

### 4. Globais / Estruturas (Offsets)
| Offset | Tamanho | Descrição |
| :--- | :--- | :--- |
| `+0x00` | 4 bytes | **VTable Pointer** (Ponteiro para tabela de métodos virtuais). |
| `+0x14` | 4 bytes | **VTable[5]** — Endereço do método virtual alvo (6º método da classe). |

**Estrutura Inferida (inferência):**
```c
struct BaseEntity_vtbl {
    void*   method_0;   // +0x00
    void*   method_1;   // +0x04
    void*   method_2;   // +0x08
    void*   method_3;   // +0x0C
    void*   method_4;   // +0x10
    void*   method_5;   // +0x14  <-- Alvo desta chamada
    // ...
};

struct BaseEntity {
    BaseEntity_vtbl* vptr; // +0x00
    // ... dados da instância ...
};
```

---

### 5. Chamadas Importantes
| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `[*this + 0x14]` | **Virtual Call** | Invocação dinâmica do método índice 5 da vtable. **Comportamento desconhecido sem análise da classe concreta.** |
| `FUN_1006bbe1` (si mesma) | **Wrapper/Thunk** | Função "trampolim" possivelmente usada por sistema de eventos, scripts ou callbacks genéricos que exigem assinatura fixa `(this, arg1)` retornando `arg1`. |

---

### 6. Pseudocódigo Limpo

```c
// Assinatura reconstruída
// __thiscall -> 'this' em ECX
undefined4 Entity_CallMethod_0x14(BaseEntity* this, undefined4 arg1)
{
    // 1. Resolve endereço do método virtual #5 (offset 0x14 na vtable)
    //    Assinatura esperada do alvo (inferência): void __thiscall TargetMethod(BaseEntity* this, undefined4 p1, int p2);
    typedef void (__thiscall *VFunc5_t)(BaseEntity*, undefined4, int);
    VFunc5_t targetMethod = (VFunc5_t)this->vptr[5]; // *(code**)(*this + 0x14)

    // 2. Invoca método virtual passando 'arg1' e constante 0
    targetMethod(this, arg1, 0);

    // 3. Retorna o argumento original (padrão "pass-through" / fluent interface)
    return arg1;
}
```

---

### 7. Observações Finais
*   **Padrão Comum:** Este padrão (`call vfunc; return arg`) é típico de **wrappers de callback** ou **adaptadores de interface** onde o sistema chamador espera um retorno específico (ex: propagação de handle de entidade criada, ou retorno de status), mas o método virtual real retorna `void`.
*   **O `0` fixo:** Sugere que o método virtual alvo possui um parâmetro opcional, *flag* ou índice que este wrapper fixa como "padrão/desligado".
*   **Análise Adicional Necessária:** Para entender a semântica real, deve-se identificar a **classe concreta** (RTTI ou análise de construtores) e analisar a implementação de `VTable[5]` nas subclasses (ex: `Player`, `NPC`, `Prop`, `Camera`).