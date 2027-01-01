# Relatório de Análise: `FUN_10095ecd`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x10095ECD` |
| **Convenção de Chamada** | `__cdecl` (limpeza de stack pelo chamador, `EBP` frame pointer) |
| **Retorno** | `void` |
| **Nome Provável** | `ShutdownEngine` / `CleanupRuntime` / `BBGame_Shutdown` (inferência) |
| **Contexto** | Rotina de finalização/desligamento do motor Blitz3D (BBB3D/Casa dos Artistas). Libera instância principal e zera estado global. |

---

## 2. Parâmetros
**Nenhum parâmetro explícito detectado.** A função utiliza registradores não voláteis (`ECX` via `extraout_ECX`) e variáveis locais na stack (`unaff_EBP`).

---

## 3. Variáveis Locais & Stack Frame (Offsets relativos a `EBP`)
| Offset | Tipo | Nome (Atribuído) | Descrição |
| :--- | :--- | :--- | :--- |
| `-0x4` | `DWORD` | `local_state` / `seh_state` | Controle de estado do *Structured Exception Handling* (SEH) / escopo de destruição (0 -> -1). |
| `-0xC` | `PVOID` | `prev_seh_handler` | Ponteiro para o handler de exceção anterior (salvo no prólogo SEH padrão MSVC). |
| `+0x8` | `DWORD` | `arg_ecx` (via `extraout_ECX`) | Valor de `ECX` na entrada (provavelmente `this` pointer de um singleton/global manager). |

> **Nota:** `unaff_EBP` indica que o descompilador não resolveu o prólogo padrão (`push ebp; mov ebp, esp`), mas os offsets `-4` e `-C` são consistentes com frame SEH (`__try`/`__finally` ou destruidores de escopo).

---

## 4. Globais & Estruturas Acessadas
| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `DAT_1013326c` | `DWORD` / `BOOL` | **Flag global de estado do motor**. Zereada ao final (`0`). Provavelmente `g_bEngineRunning` ou `g_GameActive`. |
| `ExceptionList` (FS:[0]) | `PVOID` | Head da lista SEH do thread. Restaurada no epílogo. |

---

## 5. Chamadas Importantes (Callees)
| Endereço | Nome Atribuído (inferência) | Argumentos | Retorno | Papel no Fluxo |
| :--- | :--- | :--- | :--- | :--- |
| `FUN_10099a6c` | `ReleaseResources` / `CleanupSubsystems` | `void` | `void` | Libera recursos gráficos, áudio, assets, etc. |
| `FUN_1008cbab` | `DestroyMainObject` / `ShutdownCore` | `ECX` (this) | `void` | Destrói objeto principal do motor (passa `this` via `ECX`). |
| `FUN_10025ac0` | `GetSingletonInstance` / `GetGlobalManager` | `void` | `void**` (vtable ptr) | Retorna ponteiro para instância global (vtable). Retorna `NULL` se já destruída. |
| `*(vtable[0])` | `VirtualRelease` / `ReleaseRef` | `this`, `1` | `void` | **Chamada virtual** (offset 0 da vtable). Provavelmente `Release()` ou `Delete()` com flag `force=1`. |
| `FUN_1008cc47` | `FinalizeRuntime` / `CoUninitializeWrapper` | `void` | `void` | Finalização final (COM, threads, TLS). |

---

## 6. Passo a Passo (Análise Lógica)

1.  **Prólogo SEH / Inicialização de Escopo**
    *   Chama `FUN_10099a6c()`: Limpeza geral de subsistemas (gráficos, som, input).
    *   Chama `FUN_1008cbab(extraout_ECX)`: Destrói o objeto "core" do jogo/motor passado em `ECX`.
    *   Seta `local_state` (`[EBP-4]`) = `0`. Marca entrada em bloco protegido/escopo de destruição.

2.  **Liberação da Instância Global (Singleton/Manager)**
    *   Chama `FUN_10025ac0()`: Obtém ponteiro para a instância global (provavelmente um `TObject` Blitz ou `BBGame` manager).
    *   **Se ponteiro não nulo:**
        *   Executa chamada virtual: `pInstance->vtable[0](1)`.
        *   Offset 0 da vtable em Blitz3D/BlitzMax costuma ser `Release` / `Delete` / `Destructor`.
        *   Argumento `1` sugere liberação forçada ou decremento de refcount final.

3.  **Finalização de Estado Global**
    *   `DAT_1013326c = 0`: Sinaliza que o motor não está mais ativo/rodando.

4.  **Epílogo SEH / Limpeza Final**
    *   Seta `local_state` = `-1` (`0xFFFFFFFF`): Indica fim do escopo protegido (destruidores de stack já rodaram).
    *   Chama `FUN_1008cc47()`: Limpeza final de runtime (ex: `CoUninitialize`, liberação TLS).
    *   Restaura `ExceptionList` (FS:[0]) = `prev_seh_handler`: Desmonta frame SEH.
    *   `return`.

---

## 7. Pseudocódigo Limpo (Estilo C)

```c
// Globals
extern int DAT_1013326c; // 0x1013326C - Engine Running Flag (inferência)

// Forward Declarations
void ReleaseResources(void);           // FUN_10099a6c
void DestroyCoreObject(void* thisPtr); // FUN_1008cbab
void** GetGlobalManagerInstance(void); // FUN_10025ac0
void FinalizeRuntime(void);            // FUN_1008cc47

// VTable layout inference for Global Manager (Blitz TObject style)
struct GlobalManagerVTable {
    void (*Release)(void* this, int forceFlag); // Offset 0
    // ... outros métodos virtuais
};

void ShutdownEngine(void)
{
    // 1. Libera subsistemas (Gráficos, Áudio, Assets, etc.)
    ReleaseResources();

    // 2. Destrói objeto principal do jogo (passado em ECX)
    //    'extraout_ECX' é o valor de ECX na entrada da função.
    void* pCoreObject = (void*)get_ECX(); // Inferência: parâmetro oculto 'this'
    DestroyCoreObject(pCoreObject);

    // 3. Início de bloco protegido (SEH Scope / Destructor Scope)
    //    Estado 0 = "Dentro do bloco try"
    int seh_state = 0; 

    // 4. Tenta liberar instância global singleton (Manager)
    GlobalManagerVTable** ppManagerVTable = GetGlobalManagerInstance();
    
    if (ppManagerVTable != NULL) 
    {
        // Chama vtable[0](this, 1) -> Release(1) ou Delete(1)
        // Convenção thiscall: ECX = this, Stack = args
        (*ppManagerVTable)->Release(*ppManagerVTable, 1);
    }

    // 5. Marca engine como parado
    DAT_1013326c = 0;

    // 6. Fim do bloco protegido
    //    Estado -1 = "Fora do bloco / Cleanup completo"
    seh_state = -1;

    // 7. Finalização baixa nível (COM, CRT, TLS)
    FinalizeRuntime();

    // 8. Restaura SEH Chain (Epílogo padrão MSVC __except_handler3/4)
    //    ExceptionList = saved_prev_handler; // Feito implicitamente pelo epílogo assembly
    return;
}
```

---

## 8. Observações & Inferências Finais
*   **`extraout_ECX`**: O Ghidra não rastreou a origem de `ECX`. Em Blitz3D, a função `bbEndGame` / `Shutdown` costuma receber o ponteiro do `BBGame` ou `TGame` em `ECX` (convenção `thiscall` otimizada). **(Inferência forte)**.
*   **`FUN_10025ac0`**: Retorna `void**` (ponteiro para vtable). Padrão clássico de singleton Blitz: `static TObject* instance; return &instance->vtable;`.
*   **Offset 0 da VTable**: Em C++ MSVC e Blitz, o primeiro slot virtual é quase sempre o destrutor escalar (`scalar deleting destructor`) ou `Release`. A passagem de `1` como argumento bate com a assinatura `scalar deleting destructor(uint flags)` onde `flags & 1` significa `delete this`. **(Inferência técnica forte)**.
*   **`DAT_1013326c`**: Endereço `0x1013326C` está na seção `.data`/`.bss`. Zerar no shutdown é padrão para evitar reentrância ou double-free.
*   **SEH**: A manipulação de `[EBP-4]` (state) e `[EBP-0xC]` (prev handler) + `ExceptionList` confirma compilação MSVC com `/EHsc` (C++ Exceptions) ou uso de `__try`/`__finally` para garantir `FinalizeRuntime` mesmo em crash.