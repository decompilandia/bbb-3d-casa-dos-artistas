# Relatório de Análise: `FUN_1001da7c` (Construtor de Objeto Blitz3D)

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1001da7c` |
| **Convenção de Chamada** | `__cdecl` / `__thiscall` (implícito via `EBP`) |
| **Nome Provável** | `bbObjectNew` / `CreateBlitzObject` / `TObject__Create` (inferência) |
| **Retorno** | `void*` (ponteiro para o objeto alocado/inicializado ou `NULL`) |
| **Parâmetros** | **Nenhum parâmetro explícito detectado na assinatura**, mas acessa `*(undefined4 *)(unaff_EBP + 8)` (primeiro argumento da pilha) na chamada final. (inferência: parâmetro `type_id` ou `class_ptr` passado para o destrutor/limpeza em caso de falha). |

---

## 2. Análise Passo a Passo

1.  **Prologo / Frame Setup**: `FUN_1007622c()` configura o *stack frame* e registra manipulador de exceção estruturada (SEH).
2.  **Alocação de Memória**: Chama `FUN_10003eea(0x18)` solicitando **24 bytes (0x18)**. Provavelmente o tamanho base de um `TObject` Blitz3D (vtable + refcount + flags).
3.  **Verificação de Falha**: Se a alocação falhar (`iVar1 == 0`), `uVar2` permanece `0` (NULL).
4.  **Construção (Inicialização)**: Se alocou com sucesso, chama `FUN_10003fba()` (provavelmente construtor padrão `TObject::TObject()` ou inicializador de vtable/refcount). O retorno desta chamada torna-se o valor de retorno final (`uVar2`).
5.  **Desregistro SEH / Epílogo**: Define estado de exceção como `-1` (finally/unwind), chama `FUN_10001e02(1, arg1)`.
    *   *Hipótese*: `FUN_10001e02` é `__bbObjRelease` ou similar. O `1` indica "decrementar contagem" ou "destruir se falhou". O segundo argumento (`arg1` da função original) pode ser um *type descriptor* para limpeza específica em caso de exceção durante a construção.
6.  **Retorno**: Retorna o ponteiro do objeto inicializado (`uVar2`).

---

## 3. Globais, Estruturas e Offsets (Inferidos do Contexto Blitz3D)

| Offset / Registro | Uso Provável | Descrição |
| :--- | :--- | :--- |
| `unaff_EBP + 8` | **Argumento 1 (Entrada)** | Provavelmente `int type_id` ou `BBClass* class_info`. Usado no cleanup. |
| `unaff_EBP - 0x10` | **Variável Local `pObj`** | Ponteiro bruto retornado pelo allocator (`FUN_10003eea`). |
| `unaff_EBP - 4` | **Estado SEH / Scope** | `0` = Try block ativo; `0xFFFFFFFF` = Unwind/Finally. |
| `unaff_EBP - 0xC` | **ExceptionList (SEH)** | Ponteiro para o registro de exceção anterior (salvo por `FUN_1007622c`). |
| `0x18` (Argumento Alloc) | **Tamanho Objeto** | 24 bytes. Compatível com `TObject` padrão: `vptr(4) + refCount(4) + flags(4) + padding/reserved(12)` ou similar. |
| `ExceptionList` | **Global FS:[0]** | Cabeça da lista de exceções da thread (Win32 SEH). |

**Estrutura Inferida `TObject` (24 bytes):**
```c
struct TObject { // Size 0x18
    void*       vtable;      // +0x00
    int         refCount;    // +0x04
    int         flags;       // +0x08
    // ... possíveis 12 bytes de padding ou campos extras (debug, weakrefs, etc)
};
```

---

## 4. Chamadas Importantes (Importadas/Internas)

| Endereço | Nome Sugerido (Inferência) | Função Provável |
| :--- | :--- | :--- |
| `FUN_1007622c` | `__SEH_Prolog` / `_BBEnterScope` | Setup Stack Frame + Registro SEH. |
| `FUN_10003eea` | `bbMemAlloc` / `operator new` | Alocador de memória do runtime (24 bytes). |
| `FUN_10003fba` | `TObject__Construct` / `bbObjectInit` | Inicializa vtable, refCount=1, flags=0. Retorna `this`. |
| `FUN_10001e02` | `bbObjRelease` / `__BBLeaveScope` | Decrementa refcount / Cleanup em caso de exceção. Args: `(int action, int type_id)`. |
| `ExceptionList` (Global) | `FS:[0]` | Manipulação nativa de exceções Windows. |

---

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Inferência: Construtor padrão do sistema de objetos Blitz3D (BBB3D)
// Aloca 24 bytes, inicializa vtable/refcount, registra SEH para cleanup seguro.
void* __cdecl bbObjectCreate(int type_id) // type_id inferido de [EBP+8]
{
    void* pObj = NULL;        // EBP - 0x10
    int   sehState = 0;       // EBP - 4 (Scope state para SEH)

    // 1. Prologo SEH (Salva ExceptionList anterior, instala handler local)
    __SEH_Prolog(); // FUN_1007622c

    // 2. Alocação Bruta (24 bytes = sizeof(TObject))
    pObj = bbMemAlloc(0x18);  // FUN_10003eea

    // 3. Inicialização (Construtor)
    if (pObj != NULL) {
        // Define estado SEH: "Dentro do Try Block" (0)
        sehState = 0; 
        
        // Chama construtor: Seta VTable, RefCount=1, etc.
        // Retorna o próprio ponteiro (padrão Blitz3D)
        pObj = TObject_Construct(pObj); // FUN_10003fba
    }

    // 4. Epílogo / Finally Block (Sempre executado)
    // Marca como "Unwinding" (-1) para o handler saber que não está no try principal
    sehState = -1; 

    // Cleanup seguro: Se exceção ocorreu durante Construct, libera o objeto.
    // 'type_id' (arg original) passado para saber como destruir corretamente.
    bbObjRelease(1, type_id); // FUN_10001e02(1, [EBP+8])

    // 5. Restaura ExceptionList e retorna
    ExceptionList = savedExceptionList; // [EBP - 0xC]
    return pObj;
}
```

---

## 6. Observações Finais
*   **Padrão Blitz3D**: A função implementa o padrão "Allocate -> Construct -> SEH Guard -> Release on Fail" típico do runtime `blitz3d.dll` / `bbb3d.dll`.
*   **Parâmetro Fantasma**: O uso de `[EBP+8]` apenas no `bbObjRelease` sugere que esta função *pode* ser um wrapper interno chamado por uma fábrica de tipos (`CreateObject(type_id)`), onde o `type_id` é necessário apenas para o destrutor virtual correto em caso de falha na construção.
*   **Tamanho Fixo (0x18)**: Confirma que esta é a criação da classe base `TObject` ou uma classe derivada sem membros de dados adicionais (ou que usa alocação separada para dados).