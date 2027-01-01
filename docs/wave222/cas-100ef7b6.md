# Relatório de Análise: `FUN_100ef7b6`

## 1. Assinatura e Nome Provável

| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100EF7B6` |
| **Nome Original** | `FUN_100ef7b6` |
| **Nome Sugerido** | `GetObjectClassInfoField_12` / `GetVTableEntry_4_5` / `GetHandleField_0x12` |
| **Convenção de Chamada** | `__thiscall` (provavelmente `ECX` = `param_1`) ou `__cdecl`/`__stdcall` com ponteiro passado na stack. |
| **Retorno** | `uint32_t` (`undefined4`) |

---

## 2. Parâmetros

| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | **Ponteiro para ponteiro** (Handle) **OU** ponteiro para objeto (`this`) cujo primeiro campo é um ponteiro (VTable ou `ClassInfo`). |

> **Nota Crítica (Inferência):** A descompilação `*(undefined4 *)(*param_1 + 0x12)` indica **dupla indireção** (`*param_1` + offset). Isso difere do acesso direto a membro (`param_1[offset]` ou `*(param_1 + offset)`).
> *   **Cenário A (Handle):** `param_1` é `TObject **` (ponteiro para handle). `*param_1` resolve para `TObject *`. Acesso ao offset `0x12` do objeto.
> *   **Cenário B (VTable/ClassInfo):** `param_1` é `TObject *` (`this`). `*param_1` lê o ponteiro da VTable/`ClassInfo` (offset 0). Acesso ao offset `0x12` da **VTable/ClassInfo**.

---

## 3. Passo a Passo (Lógica da Função)

1.  **Carrega Ponteiro Base:** Dereferencia `param_1` (`mov eax, [ecx]` ou `mov eax, [param_1]`). Obtém endereço base `BasePtr = *param_1`.
2.  **Calcula Endereço Alvo:** Soma `0x12` (18 decimal) ao `BasePtr`. `TargetAddr = BasePtr + 0x12`.
3.  **Lê Valor (32-bit):** Lê um `DWORD` (4 bytes) no endereço `TargetAddr`.
4.  **Retorna:** Devolve o valor lido em `EAX`.

---

## 4. Globais, Estruturas e Offsets (Contexto Blitz3D)

### Estruturas Candidatas (Inferência baseada no SDK Blitz3D / BBB3D)

#### Cenário A: `param_1` = Handle (`TObject **`) → Acesso ao Objeto (`TObject *`)
| Estrutura | Offset | Tamanho | Campo Provável | Notas |
| :--- | :--- | :--- | :--- | :--- |
| `TObject` | `0x00` | 4 | `pVTable` / `pClass` | Ponteiro para info de classe. |
| `TObject` | `0x04` | 4 | `RefCount` | Contador de referências. |
| `TObject` | `0x08` | 4 | `pParent` | Pai na hierarquia (Entity). |
| `TObject` | `0x0C` | 4 | `pChild` | Primeiro filho. |
| `TObject` | `0x10` | 4 | `pSucc` | Irmão seguinte (Next). |
| `TObject` | **`0x12`** | **2/4** | **`Flags` / `UserData` (parcial)** | **Offset 0x12 cai no meio de `pSucc` (0x10) ou `pPred` (0x14).** Leitura de 4 bytes aqui pega 2 bytes finais de `pSucc` + 2 bytes iniciais de `pPred`. **Pouco provável ser campo útil alinhado.** |

#### Cenário B: `param_1` = `this` (`TObject *`) → Acesso à **ClassInfo / VTable** (`*this + 0x12`)
*Blitz3D usa `ClassInfo` apontado pelo primeiro DWORD do objeto.*

| Estrutura | Offset | Tamanho | Campo Provável | Notas |
| :--- | :--- | :--- | :--- | :--- |
| `BBClass` / `ClassInfo` | `0x00` | 4 | `Name` (string) | Nome da classe. |
| `BBClass` | `0x04` | 4 | `Super` | Classe pai. |
| `BBClass` | `0x08` | 4 | `CreateFunc` | Construtor. |
| `BBClass` | `0x0C` | 4 | `FreeFunc` | Destrutor. |
| `BBClass` | `0x10` | 4 | **`InstanceSize`** | **Tamanho da instância em bytes.** |
| `BBClass` | **`0x12`** | **2** | **(High Word de Size / Flags)** | **Offset 0x12 = `InstanceSize + 2`.** Leitura `DWORD` pega `Size[HighWord]` + `Flags[LowWord]`. |
| `BBClass` | `0x14` | 4 | `Flags` / `VTablePtr` | Flags da classe ou ponteiro para VTable de métodos. |

#### Cenário C: VTable Pura (C++ Padrão)
| Estrutura | Offset | Entrada | Descrição |
| :--- | :--- | :--- | :--- |
| `VTable` | `0x00` | 0 | `destructor` / `scalar deleting destructor` |
| `VTable` | `0x04` | 1 | `vector deleting destructor` |
| `VTable` | `0x08` | 2 | `Method_2` |
| `VTable` | `0x0C` | 3 | `Method_3` |
| `VTable` | `0x10` | 4 | `Method_4` |
| `VTable` | **`0x12`** | **4.5** | **Meio do ponteiro `Method_4`** | **Inválido para chamada de função.** |

---

## 5. Chamadas Importantes / Cross-References
*   **Nenhuma chamada externa (`CALL`)** dentro da função. É uma *leaf function* (função folha) puramente de acesso a memória.
*   **Chamadores (Callers):** Provavelmente usado em:
    *   Sistemas de serialização / savegame (lendo `InstanceSize`).
    *   Factory / Pool de objetos (verificando tamanho da classe).
    *   RTTI / Type Checking customizado.
    *   Scripting VM (expondo metadados da classe).

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Definições de tipo baseadas no layout típico do Blitz3D (BBClass)
typedef struct BBClass BBClass;
struct BBClass {
    const char *name;        // 0x00
    BBClass    *super;       // 0x04
    void      *(*create)();  // 0x08
    void       (*free)(void*); // 0x0C
    int         size;        // 0x10 - Tamanho da instância (DWORD)
    int         flags;       // 0x14 - Flags da classe
    // ...
};

// Cenário Mais Provável (Inferência Forte): 
// param_1 é 'this' (TObject*). O primeiro campo do objeto é ponteiro para BBClass.
// A função lê o DWORD no offset 0x12 da BBClass.
// Isso corresponde aos 2 bytes altos de 'size' + 2 bytes baixos de 'flags'.
// Ou, se 'size' for short (improvável em x86), seria 'size' + 'flags'.

uint32_t __thiscall GetClassMeta_SizeFlags(TObject *this) 
{
    // 1. Pega ponteiro para ClassInfo (offset 0 do objeto)
    BBClass *cls = this->pClass;  // == *(BBClass**)this

    // 2. Lê DWORD no offset 0x12 da ClassInfo
    // Offset 0x10 = size (4 bytes). Offset 0x12 = size + 2.
    // Resultado: (size >> 16) | (flags & 0xFFFF)  [Depende de endianness/layout exato]
    return *(uint32_t *)((uint8_t *)cls + 0x12);
}

// Cenário Alternativo (Handle): param_1 é TObject**
uint32_t GetObjectField_0x12(TObject **handle)
{
    TObject *obj = *handle;
    // Offset 0x12 no objeto TObject geralmente não alinhado (meio de ponteiros linked-list).
    // Menos provável para uma função utilitária genérica.
    return *(uint32_t *)((uint8_t *)obj + 0x12);
}
```

---

## 7. Resumo da Inferência Final

> **Classificação:** **Getter de Metadados de Classe (ClassInfo) - Offset 0x12**.
> **Probabilidade:** **Alta (Cenário B)**.
> **Justificativa:**
> 1.  Padrão `*param_1 + offset` com `param_1` em `ECX` é a assinatura clássica de `this->vtable_or_class_ptr[offset]` no Ghidra para código C++/Blitz3D.
> 2.  Offset `0x12` na `BBClass` (Blitz3D) cai exatamente no meio do campo `size` (0x10) e `flags` (0x14), sugerindo leitura combinada ou acesso a `flags` via endereço base `size`.
> 3.  Funções que retornam `undefined4` (DWORD) lendo estruturas de classe são comuns para alocadores (`GetInstanceSize`), serializadores ou sistema de tipos.
> 4.  Acesso a offset `0x12` no **próprio objeto** (`TObject`) cai no meio de ponteiros de lista encadeada (`pSucc`/`pPred`), o que é semanticamente estranho para uma função exposta.