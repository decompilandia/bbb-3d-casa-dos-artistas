# Relatório de Análise: `FUN_1004dca0` (Construtor/Inicializador de Entidade)

## 1. Informações Gerais
*   **Endereço:** `0x1004DCA0`
*   **Convenção de Chamada:** `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`)
*   **Nome Provável:** `Entity_Init` / `TEntity__Constructor` / `BBEntity_Initialize` (inferência)
*   **Tipo de Retorno:** `int` (Retorna ponteiro `this` para encadeamento)

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `TEntity*` / `void*` | Ponteiro para a estrutura da entidade a ser inicializada (já alocada). |
| Stack `[esp+4]` | `param_2` | `int` / `bool` / `enum` | Valor de configuração inicial (provavelmente ID de tipo, flag de renderização ou grupo de colisão). Propagado para múltiplos campos. |

## 3. Análise Passo a Passo
1.  **Chamada de Inicialização Base:** Chama `FUN_10040f20` (provavelmente inicializador da classe base `TObject` ou `TLink`, ou limpeza de vtable).
2.  **Configuração de Flags/Type (Offset `+0x4`):** Armazena o byte baixo de `param_2` em `this+4`.
3.  **Zeragem de Ponteiros/Contadores Principais (Offsets `+0x8` a `+0x14`):**
    *   `+0x8`, `+0xC`, `+0x10`, `+0x14` = 0 (Provavelmente: `next`, `prev` para lista ligada, `child`, `parent` ou contadores de referência).
4.  **Configuração Secundária (Offset `+0x18`):** Repete `param_2` (byte) em `this+0x18`.
5.  **Zeragem de Bloco Intermediário (Offsets `+0x1C` a `+0x24`):**
    *   `+0x1C`, `+0x20`, `+0x24` = 0 (Provavelmente: matriz de transformação local, vetores de posição/rotação/escala, ou ponteiros de componentes).
6.  **Configuração Terciária (Offset `+0x28`):** Repete `param_2` (byte) em `this+0x28`.
7.  **Zeragem de Bloco Final (Offsets `+0x2C` a `+0x44`):**
    *   `+0x2C` a `+0x44` = 0 (Provavelmente: dados de física, bounding box, user-data, scripts).
8.  **Armazenamento do Valor Completo (Offset `+0x48`):** Armazena `param_2` completo (4 bytes) em `this+0x48`.
9.  **Retorno:** Retorna `this` (`param_1`).

## 4. Globais, Estruturas e Offsets (Mapeamento de Memória)
Estrutura inferida: `TEntity` (Tamanho mínimo: `0x4C` bytes / 76 bytes).

| Offset | Tamanho | Tipo Provável | Valor Inicial | Descrição (Inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | 4 | `void**` | *(não tocado)* | **VTable** (Já configurada pelo alocador `new` / `bbMemAlloc`). |
| `+0x04` | 1 | `char` / `byte` | `param_2 & 0xFF` | **TypeID / RenderFlag / CollisionGroup** (Byte). |
| `+0x08` | 4 | `TEntity*` | `NULL` | **Link: Next** (Lista global ou hierarquia). |
| `+0x0C` | 4 | `TEntity*` | `NULL` | **Link: Prev** (Lista global ou hierarquia). |
| `+0x10` | 4 | `TEntity*` | `NULL` | **Hierarquia: FirstChild** ou **Component**. |
| `+0x14` | 4 | `TEntity*` | `NULL` | **Hierarquia: Parent** ou **Owner**. |
| `+0x18` | 1 | `char` / `byte` | `param_2 & 0xFF` | **Flags / State** (Byte). |
| `+0x1C` | 4 | `float*` / `TMatrix*` | `NULL` | **Transform Local** (Ponteiro ou inline zerado). |
| `+0x20` | 4 | `float*` / `TVec3*` | `NULL` | **Position / Velocity**. |
| `+0x24` | 4 | `float*` / `TVec3*` | `NULL` | **Rotation / Angular Vel**. |
| `+0x28` | 1 | `char` / `byte` | `param_2 & 0xFF` | **SubType / Layer** (Byte). |
| `+0x2C` | 4 | `void*` | `NULL` | **Mesh / Model** pointer. |
| `+0x30` | 4 | `void*` | `NULL` | **Brush / Material** pointer. |
| `+0x34` | 4 | `void*` | `NULL` | **Physics Body / Shape** pointer. |
| `+0x38` | 4 | `int` | `0` | **User Data / Script Handle** (Int). |
| `+0x3C` | 4 | `int` | `0` | **Timer / Lifetime** (Int). |
| `+0x40` | 4 | `int` | `0` | **RefCount / Flags2** (Int). |
| `+0x44` | 4 | `int` | `0` | **Padding / Reserved**. |
| `+0x48` | 4 | `int` | `param_2` | **ConfigValue / EntityID** (Int completo). |

> **Nota:** Offsets `+0x1C` a `+0x24` e `+0x2C` a `+0x44` são zerados como `undefined4` (4 bytes). Se fossem floats inline (matriz 3x4 = 48 bytes), o padrão de zeragem seria contíguo até `+0x44`. A estrutura sugere ponteiros para estruturas de matemática alocadas separadamente ou campos inteiros/ponteiros distintos.

## 5. Chamadas Importantes
| Endereço | Nome (Ghidra) | Análise |
| :--- | :--- | :--- |
| `0x10040F20` | `FUN_10040f20` | **Inicializador Base.** Provavelmente `TObject__Constructor` ou `TLink__Init`. Chamado sem argumentos (`this` já em `ECX` ou passado via stack/convenção). Essencial para configurar VTable ou contadores de referência base. |

## 6. Pseudocódigo Limpo (C++ Style)

```cpp
// Inferência de assinatura baseada em __thiscall e uso
// TEntity* __thiscall Entity_Initialize(TEntity* this, int configValue)

TEntity* __thiscall Entity_Initialize(TEntity* this, int configValue)
{
    // 1. Inicialização da classe base (TObject / TLink)
    //    Preserva 'this' em ECX para a chamada.
    Base_Initialize(this); // FUN_10040f20()

    // 2. Configuração Primária (Bytes)
    this->typeId       = (char)configValue;  // +0x04
    this->flags_18     = (char)configValue;  // +0x18
    this->subType_28   = (char)configValue;  // +0x28

    // 3. Zeragem de Ponteiros de Ligação/Hierarquia (+0x08 a +0x14)
    this->next         = nullptr; // +0x08
    this->prev         = nullptr; // +0x0C
    this->firstChild   = nullptr; // +0x10
    this->parent       = nullptr; // +0x14

    // 4. Zeragem de Componentes/Transformação (+0x1C a +0x24)
    this->transformPtr = nullptr; // +0x1C
    this->physicsPtr   = nullptr; // +0x20
    this->animPtr      = nullptr; // +0x24 (Inferência de nomes)

    // 5. Zeragem de Recursos Gráficos/Físicos/Script (+0x2C a +0x44)
    this->mesh         = nullptr; // +0x2C
    this->material     = nullptr; // +0x30
    this->collShape    = nullptr; // +0x34
    this->userData     = 0;       // +0x38
    this->lifetime     = 0;       // +0x3C
    this->refCount     = 0;       // +0x40
    this->reserved     = 0;       // +0x44

    // 6. Armazenamento do valor bruto de configuração (+0x48)
    this->configValue  = configValue; // +0x48

    return this;
}
```

## 7. Observações Finais
*   **Padrão Blitz3D:** A função segue o padrão de construtores do runtime Blitz3D (`bbObjectNew` -> `Constructor`), onde a memória é zerada (`memset`) ou inicializada campo a campo antes de lógica específica.
*   **`param_2` Polimórfico:** O fato de `param_2` ser escrito como `byte` em 3 offsets distintos (`+4, +18, +28`) e como `int` em `+48` sugere que ele codifica múltiplos estados iniciais (ex: `Type` no byte baixo, `Flags` nos bytes altos), ou que a estrutura tem campos legados/duplicados para compatibilidade com subsistemas (Render, Physics, Script).
*   **Ausência de `memset`:** A inicialização campo a campo em vez de `rep stosd` sugere compilação em modo Debug ou otimização baixa (`/Od`), típica de builds de scripting Blitz3D.