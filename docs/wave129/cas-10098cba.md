## Relatório de Análise: `FUN_10098cba` (Construtor de Entidade/UI)

### 1. Assinatura e Nome Provável
*   **Convenção de Chamada:** `thiscall` (MSVC padrão para métodos de classe C++). `this` passado em `ECX`.
*   **Nome Provável:** `CEntity::CEntity` ou `CUIElement::CUIElement` (inferência: padrão de construtor Blitz3D/BBB3D configurando vtable e chamando inicializadores internos).
*   **Retorno:** `undefined4 *` (ponteiro para `this` / objeto construído).
*   **Parâmetros (inferidos da stack `EBP`):**
    *   `arg_0` (`[EBP+8]`): `undefined4` (provavelmente ponteiro para estrutura de parâmetros, `BBEntity*` ou `void*` de configuração).
    *   `arg_1` (`[EBP+0xC]`): `undefined1` (provavelmente `bool` ou `char` de flag de inicialização/visibilidade).

```cpp
// Assinatura Reconstruída (Inferência)
ClassType* __thiscall FUN_10098cba(ClassType* this, void* pParam, char bFlag);
```

---

### 2. Análise Passo a Passo

| Endereço / Instrução | Ação | Detalhes |
| :--- | :--- | :--- |
| `FUN_10099a6c()` | **Chamada de Inicialização Base** | Provavelmente construtor da classe pai (`BaseClass::BaseClass`) ou alocação/limpeza de memória interna. |
| `*(EBP-0x10) = ECX` | **Salva `this`** | Armazena ponteiro do objeto no frame stack para uso posterior/exception handling. |
| `ECX[1] = [EBP+8]` | **Armazena Arg 1** | Salva 1º parâmetro no offset `+0x4` do objeto (`this->field_4 = pParam`). |
| `[EBP-4] = 0` | **Estado SEH/Unwind = 0** | Inicia bloco `try` / escopo de construtor (estado 0 = pré-vtable). |
| `*(ECX+0x28) = [EBP+0xC]` | **Armazena Arg 2** | Salva 2º parâmetro (byte) no offset `+0x28` (`this->field_28 = bFlag`). |
| `*ECX = &PTR_FUN_101013c8` | **Instala VTable** | Define ponteiro de tabela virtual. **Offset `0x0`**. |
| `uVar1 = FUN_1008d9e5(&DAT_10110ea4)` | **Cria/Obtém Recurso** | Chama factory/loader com string/ID global `DAT_10110ea4`. Retorna handle/ponteiro em `EAX`. |
| `[EBP-4] = 1` | **Estado SEH/Unwind = 1** | VTable instalada, recurso `uVar1` alocado. Destrutor deve limpar `uVar1` se falhar daqui pra frente. |
| `FUN_1009811d(uVar1)` | **Inicialização Específica** | Passa recurso criado para método membro (provavelmente `SetupMesh`, `LoadAnimation` ou `InitComponent`). |
| `[EBP-4] = 0` | **Estado SEH/Unwind = 0** | Finalização bem-sucedida, escopo de exceção encerrado. |
| `FUN_1008da9e()` | **Limpeza/Finalização Frame** | Epílogo padrão `__eh_epilog` ou similar (restaura `ESP`, `EBP`, lista SEH). |
| `return ECX` | **Retorna `this`** | Padrão construtor C++. |

---

### 3. Globais, Estruturas e Offsets Identificados

#### Globais (Endereços Fixos)
| Endereço | Nome Simbólico (Ghidra) | Tipo Provável | Contexto |
| :--- | :--- | :--- | :--- |
| `0x101013c8` | `PTR_FUN_101013c8` | `void**` (VTable) | Tabela de funções virtuais da classe. |
| `0x10110ea4` | `DAT_10110ea4` | `const char*` / `int` | ID/Nome de recurso (modelo, textura, script) passado para `FUN_1008d9e5`. |

#### Layout do Objeto (`this` / `ECX`) — **Offsets Reais do Código**
| Offset | Tamanho | Uso no Código | Nome Sugerido (Inferência) |
| :--- | :--- | :--- | :--- |
| `+0x00` | 4 bytes | `*this = &VTable` | `vfptr` (Ponteiro VTable) |
| `+0x04` | 4 bytes | `this[1] = arg_0` | `m_pUserData` / `m_pConfig` / `m_pParent` |
| `+0x28` | 1 byte | `*(this+10) = arg_1` | `m_bFlag` / `m_bVisible` / `m_bActive` |
| `+0x29..+0x2B` | 3 bytes | *Padding/Alinhamento* | (provavelmente parte de `int` ou flags) |

> **Nota:** `extraout_ECX[10]` acessa `ECX + 10*4 = ECX + 0x28`. O cast para `undefined1*` escreve apenas 1 byte.

---

### 4. Chamadas Importantes (Callees)

| Função | Endereço | Papel Provável (Inferência) |
| :--- | :--- | :--- |
| `FUN_10099a6c` | `0x10099A6C` | **Construtor Base / Inicialização Memória** (Chamado antes de VTable). |
| `FUN_1008d9e5` | `0x1008D9E5` | **Resource Loader / Factory** (`LoadMesh`, `LoadAnim`, `CreateEntity`). Recebe `DAT_10110ea4`. |
| `FUN_1009811d` | `0x1009811D` | **Método de Setup Específico** (`InitComponent`, `AttachMesh`, `SetupPhysics`). Recebe retorno do loader. |
| `FUN_1008da9e` | `0x1008DA9E` | **SEH Epilog / Frame Cleanup** (`__seh_epilog4` ou similar). |

---

### 5. Pseudocódigo Limpo (C++ Reconstruído)

```cpp
// Inferência: Classe derivada de uma base com RTTI/VTable padrão Blitz3D/BBB3D
class CGameEntity // Nome genérico inferido
{
public:
    // VTable @ 0x101013c8
    void* vfptr;           // +0x00
    void* m_pParam;        // +0x04 (arg_0)
    // ... gap 0x08..0x27 (outros membros herdados ou padding) ...
    bool  m_bFlag;         // +0x28 (arg_1, 1 byte)
    // char  padding[3];    // +0x29

    // Construtor @ 0x10098CBA
    // thiscall: this=ECX, arg_0=[EBP+8], arg_1=[EBP+0xC]
    CGameEntity* __thiscall Construct(void* pParam, bool bFlag)
    {
        // 1. Chamada Base (Inicializa campos herdados / Zera memória)
        BaseClass::Construct(); // FUN_10099a6c()

        // 2. Guarda parâmetros
        this->m_pParam = pParam;      // Offset +0x04
        this->m_bFlag  = bFlag;       // Offset +0x28

        // 3. Instala VTable (Marca objeto como totalmente construído para RTTI/Exceptions)
        this->vfptr = &VTABLE_101013C8; // PTR_FUN_101013c8

        // 4. Carrega recurso associado (Modelo/Anim/Script)
        //    DAT_10110ea4 = "modelo.b3d" ou ID_NUMERICO (inferência)
        void* pResource = ResourceLoader::Load(&DAT_10110EA4); // FUN_1008d9e5

        // 5. Inicialização específica com recurso carregado
        //    Ex: Anexa mesh, configura physics, inicia IA
        this->SetupResource(pResource); // FUN_1009811d

        // 6. Retorna this (padrão C++)
        return this;
    }

private:
    // Métodos virtuais prováveis na VTable 0x101013c8:
    // virtual void Update();
    // virtual void Render();
    // virtual void Destroy(); // Destruidor chama FUN_1008da9e logicamente inverso
};
```

---

### 6. Observações Finais
*   **Padrão Blitz3D/BBB3D:** O código segue fielmente o prolog/epilog de exceção estruturada (SEH) do MSVC (`[EBP-4]` como state variable), típico de builds *Release* com `/EHsc` ou debug de engine C++ antiga.
*   **`DAT_10110ea4`:** Provavelmente uma string literal (ex: `"player.b3d"`, `"npc_script"`) ou um ID inteiro definido no `.rdata`. Necessário inspecionar o endereço `0x10110ea4` no Ghidra para confirmar.
*   **`FUN_1009811d`:** Recebe o recurso carregado. Se falhar (ex: retorna NULL), o unwind state `1` garante que o destrutor/base cleanup seja chamado corretamente via SEH.
*   **Tamanho Mínimo Objeto:** `0x2C` bytes (44 bytes) considerando o último membro em `+0x28` + padding para alinhamento de 4 bytes.