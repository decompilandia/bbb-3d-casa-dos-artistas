## Relatório de Análise: `FUN_100af03a`

### 1. Informações Gerais
*   **Endereço:** `0x100af03a`
*   **Convenção de Chamada:** `thiscall` (inferência: parâmetro `param_1` passado em `ECX`, uso de `*param_1` para vtable).
*   **Tipo de Retorno:** `void` (não retorna, lança exceção).

### 2. Nome Provável
*   `Object_ReleaseAndThrow` ou `Entity_DestructorAndThrow` (inferência: chama destrutor virtual, limpeza específica e lança exceção C++).

### 3. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro `this` para o objeto C++ (provavelmente uma entidade/objeto Blitz3D). |

### 4. Análise Passo a Passo
1.  **Preservação do `this`:** Copia `param_1` para `piVar1` (variável local/registrador) para uso posterior, pois `param_1` será sobrescrito.
2.  **Chamada do Destrutor Virtual (Offset +8):**
    *   Acessa a vtable: `*param_1`.
    *   Chama a função no offset `+8` (3º entrada da vtable): `(**(code **)(*param_1 + 8))(param_1)`.
    *   *Nota:* Em C++ padrão, offset 0 costuma ser `scalar deleting destructor` ou primeiro método virtual. Offset 8 (x86 32-bit) geralmente corresponde ao **destrutor virtual** ou `Release` (inferência).
3.  **Limpeza Específica (`FUN_100b8000`):**
    *   Chama `FUN_100b8000(piVar1)` passando o ponteiro original do objeto.
    *   *Inferência:* Libera recursos internos, remove de listas globais, decrementa contadores de referência ou limpa estado específico do motor (Blitz3D).
4.  **Preparação da Exceção:**
    *   Sobrescreve `param_1` (local/registrador) com o valor `0x1`.
    *   *Inferência:* Código de erro ou tipo de exceção específico do motor (ex: `BB_EXCEPTION_OBJECT_FREED` ou similar).
5.  **Lançamento da Exceção (`__CxxThrowException_8`):**
    *   Chama o runtime do MSVC para lançar a exceção C++.
    *   Argumentos: Endereço do "objeto" da exceção (`&param_1`, que agora aponta para o inteiro `1`) e `ThrowInfo` (`&DAT_1010b048`).
    *   **Fluxo:** Função **não retorna** (`noreturn`).

### 5. Globais, Estruturas e Offsets
| Endereço / Offset | Uso | Descrição |
| :--- | :--- | :--- |
| `*param_1` (Offset 0) | Leitura | Ponteiro para **VTable** do objeto. |
| `*param_1 + 8` (Offset 8) | Call | **Destrutor Virtual** / `Release` (3º slot vtable x86). |
| `DAT_1010b048` | Leitura | Estrutura `__TI` (Type Info) / `ThrowInfo` do MSVC para a exceção sendo lançada. |
| `FUN_100b8000` | Call | Função de limpeza interna do motor (provavelmente `bbObjectFree` ou similar). |

### 6. Chamadas Importantes
1.  **`(VTable + 8)`**: Destrutor virtual do objeto polimórfico.
2.  **`FUN_100b8000`**: Rotina de desalocação/limpeza específica do BBB3D.
3.  **`__CxxThrowException_8`**: Runtime MSVC (VC++ 6.0 / 7.x) para propagação de exceção C++.

### 7. Pseudocódigo Limpo

```cpp
// Inferência: Assinatura baseada em thiscall e comportamento noreturn
void __thiscall Object_ReleaseAndThrow(CBlitzObject* this)
{
    // 1. Chama destrutor virtual (offset 8 da vtable)
    // Equivalente a: this->~CBlitzObject() ou this->Release()
    this->vtable->Destroy(this); 

    // 2. Limpeza específica do motor (listas, contadores, recursos)
    // Inferência: bbObjectFree ou similar
    Blitz3D_CleanupObject(this); // FUN_100b8000

    // 3. Prepara e lança exceção C++ (valor inteiro 1 como payload)
    // Inferência: Exceção de "Objeto Inválido/Ja Liberado" para interromper fluxo chamador
    int exceptionCode = 1; 
    __CxxThrowException_8(&exceptionCode, &ThrowInfo_1010b048); // DAT_1010b048
    
    // UNREACHABLE
}
```

### 8. Observações Finais
*   O padrão "Destruir -> Limpar Contexto -> Lançar Exceção" sugere uma verificação de segurança crítica (ex: uso após liberação, double free, ou acesso a entidade nula) onde o motor decide abortar a execução do frame/script atual via exceção C++ nativa.
*   O valor `1` passado como exceção é um inteiro simples, não um objeto de classe complexo (inferência baseada em `param_1 = (int*)0x1`).
*   `FUN_100b8000` recebe o ponteiro original (`piVar1`), confirmando que o destrutor virtual (passo 1) **não** desaloca a memória do objeto (`operator delete`), deixando isso para a rotina específica do motor ou para o chamador da exceção.