## Relatório de Análise: `FUN_1008fb6d` (Construtor de Entidade/Jogador)

### 1. Identificação e Assinatura
*   **Endereço:** `0x1008FB6D`
*   **Convenção de Chamada:** `thiscall` (ponteiro `this` em `ECX`)
*   **Provável Nome:** `CEntity::CEntity` ou `CPlayer::CPlayer` (Construtor da classe base de entidade)
*   **Retorno:** `undefined4 *` (ponteiro `this` para o objeto construído)
*   **Parâmetros:**
    *   `this` (`ECX`): Ponteiro para a memória alocada do objeto.
    *   `arg_1` (`[EBP+8]`): Ponteiro para estrutura de configuração/inicialização (provavelmente `EntityCreateInfo*` ou similar).

### 2. Estruturas e Globais (Offsets Conhecidos)
| Offset (relativo a `this`) | Tipo | Nome Provável | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void**` | `vftable` | Ponteiro para tabela de funções virtuais (`PTR_FUN_10100eec`). |
| `+0x04` | `void*` | `m_pInitData` | Armazena o parâmetro `arg_1` (`[EBP+8]`). |
| `+0x08` | `int` | `m_refCount` / `m_state` | Inicializado com `0` via `FUN_10099a6c` (provavelmente `memset`/`zeromem`). |

**Globais/Constantes:**
*   `PTR_FUN_10100eec` (`0x10100EEC`): Endereço da **vtable** da classe.
*   `DAT_10110ea4` (`0x10110EA4`): String literal ou ID de recurso (passado para `FUN_1008d9e5`).
*   `ExceptionList` (`FS:[0]`): Manipulação padrão de frame SEH (Structured Exception Handling) do MSVC.

### 3. Chamadas Importantes (Importadas/Internas)
| Endereço | Nome Provável | Descrição (Inferida) |
| :--- | :--- | :--- |
| `FUN_10099a6c` | `memset_zero` / `ZeroMemory` | Zera a memória do objeto (`this`) antes da inicialização. |
| `FUN_1008d9e5` | `String_Create` / `Resource_Find` | Cria/Busca um objeto string ou recurso com base em `DAT_10110ea4`. Retorna handle/ponteiro em `EAX`. |
| `FUN_1008f361` | `Entity_InitComponent` / `SetupModel` | Inicializa um componente da entidade (ex: modelo, física) usando o retorno de `FUN_1008d9e5`. |
| `FUN_1008da9e` | `String_Release` / `Resource_DecRef` | Libera/decrementa referência do recurso temporário criado em `FUN_1008d9e5`. |

### 4. Passo a Passo (Análise Lógica)
1.  **Prólogo e Limpeza:** Chama `FUN_10099a6c` para zerar a memória do objeto (`this`).
2.  **Guarda `this`:** Salva `ECX` (`this`) na stack local (`[EBP-0x10]`).
3.  **Armazena Parâmetro:** Copia o argumento de entrada (`[EBP+8]`) para o offset `+0x04` do objeto (`this[1]`).
4.  **Configura SEH:** Inicializa o cookie de exceção (`[EBP-4] = 0`).
5.  **Define VTable:** Escreve o endereço da vtable (`PTR_FUN_10100eec`) no offset `+0x00` (`*this`).
6.  **Cria Recurso Temporário:** Chama `FUN_1008d9e5(&DAT_10110ea4)` para obter um recurso (string/modelo padrão?). Marca estado SEH como `1`.
7.  **Inicializa Componente:** Passa o recurso obtido para `FUN_1008f361` (configura modelo/visual da entidade).
8.  **Limpa Recurso Temporário:** Marca estado SEH como `0` e chama `FUN_1008da9e` para liberar o recurso temporário (provavelmente contagem de referências).
9.  **Epílogo:** Restaura `ExceptionList` e retorna `this` (`extraout_ECX`).

### 5. Pseudocódigo Limpo (C++ Estilo)

```cpp
// Inferência: Classe base de entidade do jogo (BBB3D/Casa dos Artistas)
class CEntity {
public:
    // VTable no offset 0x0
    void* m_pInitData;      // Offset 0x04
    int     m_refCount;     // Offset 0x08 (inferido, zerado no início)

    // Construtor (thiscall)
    // param: pCreateInfo - Ponteiro para dados de criação da entidade
    CEntity* __thiscall Constructor(void* pCreateInfo) {
        // 1. Zera a estrutura inteira (tamanho inferido >= 0xC)
        ZeroMemory(this, sizeof(CEntity)); // FUN_10099a6c

        // 2. Guarda parâmetro de criação
        this->m_pInitData = pCreateInfo;   // extraout_ECX[1] = [EBP+8]

        // 3. Configura VTable (Polimorfismo)
        this->vftable = &vtable_CEntity;   // *this = &PTR_FUN_10100eec

        // 4. Inicialização de Recurso Visual/Modelo (Bloco Try/Finally implícito via SEH)
        // __SEH_Enter(1); // *(undefined1*)(EBP-4) = 1
        ResourceHandle hResource = ResourceManager::Acquire("default_entity_model"); // FUN_1008d9e5(&DAT_10110ea4)
        
        // Configura o componente visual/físico com o recurso
        this->SetupVisualComponent(hResource); // FUN_1008f361(hResource)
        
        // __SEH_Enter(0); // *(undefined1*)(EBP-4) = 0
        ResourceManager::Release(hResource);   // FUN_1008da9e()

        return this;
    }

private:
    // VTable real em 0x10100EEC
    static void* vtable_CEntity[]; 
    
    // Métodos virtuais chamados internamente
    void SetupVisualComponent(ResourceHandle hRes); // Correspondente a FUN_1008f361
};
```

---
**Notas Finais:**
*   O uso de `ExceptionList` e flags em `EBP-4` indica compilação MSVC com `/EHsc` (C++ Exceptions) ou uso explícito de `__try/__finally` para garantir `Release` do recurso mesmo em falha.
*   `DAT_10110ea4` é quase certamente uma string literal (ex: `"player.mdl"`, `"entity_default"`) armazenada na seção `.rdata`.
*   `FUN_10099a6c` recebe `this` implicitamente via registrador/stack setup não mostrado no snippet, mas padrão em `thiscall` prologues.