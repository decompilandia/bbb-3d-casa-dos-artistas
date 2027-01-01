# Relatório de Análise: `FUN_100bc2fe`

## 1. Informações Gerais
*   **Endereço:** `0x100bc2fe`
*   **Convenção de Chamada:** `cdecl` (provavelmente `thiscall` implícito via `param_1` como `this`)
*   **Nome Provável:** `Entity_InitComponent` ou `Object_SetupVTable` (inferência)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `this` | `void*` / `Entity*` | Ponteiro para a instância do objeto/entidade sendo inicializada. |

## 3. Análise Passo a Passo
1.  **Obtenção do Alocador:** Lê o ponteiro para a tabela de funções virtuais (vtable) localizado no offset `+0x4` de `param_1`. Chama a primeira entrada dessa vtable (offset `0x0`) com argumentos `(param_1, 1, 0x1c)`.
    *   *Interpretação:* Chamada ao operador `new` ou alocador personalizado do motor (Blitz3D `bbMemAlloc` ou similar) solicitando **28 bytes (0x1c)**. O argumento `1` sugere flags de alocação (ex: zerar memória, pool específico).
2.  **Armazenamento do Componente:** Salva o ponteiro retornado (`puVar1`) no offset `+0x180` da estrutura principal (`param_1`).
3.  **Inicialização de Campo Interno:** Zera o byte no offset `+0x8` da estrutura recém-alocada (`puVar1 + 2`).
4.  **Configuração da VTable do Componente:** Escreve dois ponteiros de função na estrutura alocada:
    *   Offset `+0x0`: `LAB_100bc56b` (Provavelmente `Update` ou `Tick`).
    *   Offset `+0x4`: `LAB_100bc681` (Provavelmente `Render`, `Draw` ou `Destructor`).
5.  **Chamada de Inicialização Adicional:** Chama `FUN_100bc32f(param_1)` passando o objeto pai.

## 4. Globais, Estruturas e Offsets (Inferidos)

### Estrutura Principal (`param_1` / `Entity`)
| Offset | Tamanho | Descrição |
| :--- | :--- | :--- |
| `+0x004` | 4 bytes | Ponteiro para **VTable do Sistema/Alocador** (usado para alocar o componente). |
| `+0x180` | 4 bytes | Ponteiro para **Estrutura do Componente** alocada (provavelmente dados de IA, Física ou Script específico). |

### Estrutura do Componente (`puVar1` / `Component` - Tamanho: 0x1c bytes)
| Offset | Tamanho | Tipo | Valor/Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | 4 bytes | `void*` | **VTable do Componente** -> `LAB_100bc56b` (Método 0). |
| `+0x04` | 4 bytes | `void*` | **VTable do Componente** -> `LAB_100bc681` (Método 1). |
| `+0x08` | 1 byte | `char`/`bool` | **Flag/Estado Inicial** = `0`. |
| `+0x0C` ... `+0x1B` | 16 bytes | `undefined` | Dados não inicializados explicitamente nesta função (provavelmente preenchidos por `FUN_100bc32f`). |

## 5. Chamadas Importantes
| Endereço | Nome/Assinatura | Propósito Provável |
| :--- | :--- | :--- |
| `**(undefined4 **)(param_1 + 4)` | `Allocator_VTable->Alloc(this, 1, 0x1c)` | Alocação de memória gerenciada pelo motor. |
| `FUN_100bc32f` | `void FUN_100bc32f(Entity* this)` | Inicialização secundária do componente/entidade (setup de variáveis, links, etc). |
| `LAB_100bc56b` | `void Method_0(Component* this)` | Callback principal do componente (ex: `Update`/`Process`). |
| `LAB_100bc681` | `void Method_1(Component* this)` | Callback secundário (ex: `Render`/`Shutdown`/`Collide`). |

## 6. Pseudocódigo Limpo (C-style)

```c
// Estrutura inferida para o Componente alocado (0x1c bytes)
typedef struct Component_s {
    void* vtable_method_0;  // +0x00 -> LAB_100bc56b
    void* vtable_method_1;  // +0x04 -> LAB_100bc681
    char  field_08;         // +0x08 -> Inicializado com 0
    char  padding[0x13];    // +0x09 a +0x1B (Restante dos 0x1c bytes)
} Component;

// Estrutura inferida para a Entidade Principal (parcial)
typedef struct Entity_s {
    // ... campos 0x00 a 0x03 ...
    void* pAllocatorVTable; // +0x04
    // ... campos 0x08 a 0x17F ...
    Component* pComponent;  // +0x180
    // ...
} Entity;

// Assinatura do alocador virtual (inferência)
typedef void* (*AllocFunc)(Entity* this, int flags, size_t size);

void Entity_InitComponent(Entity* this)
{
    // 1. Aloca 28 bytes (0x1c) usando o alocador virtual do motor (offset +0x4 da entidade)
    AllocFunc alloc = (AllocFunc)*(void**)*(void**)(this + 0x4);
    Component* comp = (Component*)alloc(this, 1, 0x1c);

    // 2. Anexa o componente à entidade no offset 0x180
    this->pComponent = comp;

    // 3. Inicializa campo de estado/flag em 0
    comp->field_08 = 0;

    // 4. Configura a VTable específica deste tipo de componente
    comp->vtable_method_0 = (void*)LAB_100bc56b; // Ex: Update/Process
    comp->vtable_method_1 = (void*)LAB_100bc681; // Ex: Render/Destruct

    // 5. Executa inicialização específica adicional
    FUN_100bc32f(this);
}
```