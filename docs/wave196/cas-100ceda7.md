## Relatório de Análise: `FUN_100ceda7`

### 1. Informações Gerais
*   **Endereço:** `0x100ceda7`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BB3D)
*   **Tipo de Retorno:** `int` (ponteiro/handle)
*   **Nome Provável:** `bbSetEntityParent` ou `AttachEntityToParent` (inferência baseada na assinatura e chamada de vtable)

### 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `int`/`BBObject*`) | `self` / `entity` | Provavelmente o ponteiro `this` do objeto filho (não utilizado no corpo, mas passado via registrador/pilha padrão do `thiscall` ou ignorado). |
| `param_2` | `int` | `childHandle` | Handle/ponteiro da entidade filha a ser anexada. |
| `param_3` | `int` | `parentHandle` | Handle/ponteiro da entidade pai. |

> **Nota:** `param_1` não é referenciado no corpo da função. Em Blitz3D, métodos de instância costumam receber `this` em `ECX` (fastcall) ou pilha. A presença dele na assinatura do Ghidra sugere análise de protótipo incorreta ou convenção `thiscall` onde o `this` é o primeiro argumento da pilha. A lógica real opera apenas sobre `param_2` e `param_3`.

### 3. Globais e Estruturas (Offsets)
| Símbolo / Endereço | Offset | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `+0x30` | `void***` / `VTable*` | Ponteiro global para uma **Interface / VTable do Sistema de Cena/Entidades** (inferência: `g_pEntitySystem` ou similar). |
| `VTable[0x30/4]` | `+0x0C` | `void (*)(int, int)` | Ponteiro para função membro **`SetParent`** (offset `0xC` na vtable). Assinatura: `func(child, parent)`. |

### 4. Chamadas Importantes
1.  **Chamada Virtual (VCall):**
    ```c
    (**(code **)(*(int *)(PTR_DAT_1011b8c4 + 0x30) + 0xc))(param_2, param_3);
    ```
    *   Resolve o ponteiro da VTable em `PTR_DAT_1011b8c4 + 0x30`.
    *   Acessa o 4º entrada da tabela (índice 3, offset `0xC`).
    *   Chama a função passando `childHandle` (`param_2`) e `parentHandle` (`param_3`).
    *   **Semântica:** Anexa `childHandle` como filho de `parentHandle` na hierarquia de cena.

### 5. Passo a Passo (Lógica)
1.  **Validação de Parâmetros:** Verifica se `param_2` (filho) **E** `param_3` (pai) são não-nulos (diferentes de 0).
2.  **Execução do Anexo:** Se ambos válidos, invoca o método virtual `SetParent` (offset `0xC` na vtable do sistema global) passando o handle do filho e o handle do pai.
3.  **Retorno:** Retorna o handle do filho (`param_2`) independentemente de sucesso ou falha na validação (padrão *fluent interface* ou apenas propagação de handle).

### 6. Pseudocódigo Limpo

```c
// Inferência: Assinatura real provável: int bbSetEntityParent(int child, int parent)
// 'self' (param_1) é ignorado pelo corpo da função.
int bbSetEntityParent(undefined4 self, int childHandle, int parentHandle)
{
    // Valida se ambos os handles são válidos (não nulos)
    if (childHandle != 0 && parentHandle != 0)
    {
        // Acessa a VTable do sistema de entidades global
        // g_pEntitySystemVTable = *(void***)(PTR_DAT_1011b8c4 + 0x30);
        // pfnSetParent = g_pEntitySystemVTable[3]; // Offset 0xC
        
        // Chama o método virtual SetParent(child, parent)
        (*(void (__cdecl **)(int, int))(*(int *)(PTR_DAT_1011b8c4 + 0x30) + 0xC))
            (childHandle, parentHandle);
    }

    // Retorna o handle do filho (permite encadeamento ou verificação posterior)
    return childHandle;
}
```

### 7. Observações Finais
*   A função atua como *wrapper* de segurança (null-check) sobre uma chamada de método virtual C++.
*   O global `PTR_DAT_1011b8c4 + 0x30` aponta para a instância do gerenciador de entidades/gráfico de cena.
*   O offset `0xC` na vtable corresponde tipicamente ao 4º método virtual (após `QueryInterface`, `AddRef`, `Release` se for COM-like, ou `Create`, `Destroy`, `Update` se motor próprio). Em Blitz3D, costuma ser `SetEntityParent`.