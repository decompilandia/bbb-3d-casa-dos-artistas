# Relatório de Análise: `FUN_1008fde5`

## 1. Informações Gerais
*   **Endereço:** `0x1008FDE5`
*   **Convenção de Chamada:** `__cdecl` (limpeza de stack pelo chamador, uso de `EBP` para frame).
*   **Nome Provável:** `ShutdownEngine` / `CleanupGameSystems` / `BB3D_Terminate` (inferência).
*   **Parâmetros:** Nenhum detectado (`void`).
*   **Retorno:** `void`.

---

## 2. Análise Passo a Passo

1.  **`FUN_10099a6c()`**: Chamada inicial de limpeza/desinicialização de alto nível (possivelmente liberação de recursos gráficos, áudio ou estado global do motor).
2.  **`FUN_1008cbab(extraout_ECX)`**: Chamada de rotina de limpeza secundária. Recebe o valor residual em `ECX` (provavelmente `this` pointer ou handle de contexto) como argumento (inferência).
3.  **Configuração de Exception Handler (SEH)**:
    *   `*(undefined4 *)(unaff_EBP + -4) = 0;`: Define o *state* do unwind handler para `0` (início de bloco `try` ou escopo de destrutores).
4.  **Obtenção de Instância/Objeto**:
    *   `puVar1 = (undefined4 *)FUN_10025ac0();`: Chama fábrica/singleton getter. Retorna ponteiro para vtable (primeiro DWORD é ponteiro para vtable).
5.  **Chamada Virtual (Release/Shutdown)**:
    *   `if (puVar1 != 0) { (**(code **)*puVar1)(1); }`: Se objeto válido, chama o **primeiro método da vtable** (offset `0x0`) passando `1` como argumento. Padrão clássico de `Release(refCount)` ou `Shutdown(force)` em COM/Blitz3D (inferência).
6.  **Limpeza de Global**:
    *   `DAT_101331d0 = 0;`: Zera variável global (provavelmente flag de "Engine Initialized" ou ponteiro de contexto principal).
7.  **Finalização de Escopo SEH**:
    *   `*(undefined4 *)(unaff_EBP + -4) = 0xffffffff;`: Define *state* para `-1` (fim do bloco `try`/escopo), disparando chamadas de destrutores de objetos locais C++ se houver.
8.  **`FUN_1008cc47()`**: Rotina final de limpeza (possivelmente restauração de modo de vídeo, liberação de DLLs, ou `CoUninitialize`).
9.  **Epilogo SEH Padrão**: Restaura `ExceptionList` do frame anterior (`unaff_EBP + -0xc`) e retorna.

---

## 3. Globais e Estruturas (Offsets)

| Endereço / Offset | Tipo | Descrição / Uso |
| :--- | :--- | :--- |
| `DAT_101331d0` | `DWORD` (Global) | Flag de estado global / Ponteiro de contexto principal. Zereado na finalização. |
| `unaff_EBP + -4` | `DWORD` (Stack) | **SEH Scope State** (Estado de unwind C++). `0` = Início escopo protegido; `-1` = Fim escopo. |
| `unaff_EBP + -0xc` | `PVOID` (Stack) | **Saved ExceptionList** (Cabeça da lista SEH do frame anterior). |
| `puVar1 + 0x0` | `DWORD` (VTable) | Ponteiro para **VTable** do objeto retornado por `FUN_10025ac0`. |
| `VTable[0]` | `Function` | **Método Virtual #0** (Destrutor / `Release` / `Shutdown`). Chamado com arg `1`. |

---

## 4. Chamadas Importantes (Importadas/Internas)

| Endereço | Nome / Assinatura Inferida | Papel Provável |
| :--- | :--- | :--- |
| `0x10099A6C` | `FUN_10099a6c()` | Desinicialização primária do motor (Gráficos/Input/Audio). |
| `0x1008CBAB` | `FUN_1008cbab(DWORD context)` | Limpeza de subsistema específico (recebe `ECX` residual). |
| `0x10025AC0` | `FUN_10025ac0() -> DWORD*` | **Getter Singleton/Fábrica**. Retorna ponteiro para objeto gerenciador (vtable ptr). |
| `VTable[0]` | `VirtualMethod_0(DWORD* this, int flag)` | **Liberação/Desligamento do Objeto Principal**. Argumento `1` sugere "forçado" ou "decremento refcount". |
| `0x1008CC47` | `FUN_1008cc47()` | Limpeza final / Restauração de sistema (ex: `ChangeDisplaySettings(NULL)`, `FreeLibrary`). |

---

## 5. Pseudocódigo Limpo (Reconstruído)

```c
// Estrutura inferida do objeto gerenciador (inferência)
typedef struct _EngineManager {
    void** vtable; // vtable[0] = Shutdown/Release
    // ... outros membros
} EngineManager;

// Protótipos das chamadas internas (inferência)
void Subsystem_PreShutdown(void);
void Subsystem_CleanupContext(DWORD context);
EngineManager* GetEngineManagerSingleton(void);
void FinalizeSystemState(void);

// vtable offset 0
// typedef void (__thiscall *FnShutdown)(EngineManager* this, int forceFlag);

void ShutdownEngine(void)
{
    // 1. Desinicialização geral de subsistemas (Gráficos, Áudio, Input)
    Subsystem_PreShutdown();                 // FUN_10099a6c()

    // 2. Limpeza de contexto específico (passa ECX residual, possivelmente 'this' global)
    Subsystem_CleanupContext((DWORD)__readfsdword(0x1C)); // FUN_1008cbab(extraout_ECX) - Inferência: ECX pode vir de TLS/Global

    // 3. Bloco SEH / Escopo C++ para garantia de destrutores
    __SEH_Scope_Enter(0);                    // *(EBP-4) = 0

    // 4. Obtém instância principal do motor (Singleton)
    EngineManager* pManager = GetEngineManagerSingleton(); // FUN_10025ac0()

    // 5. Chama método virtual de desligamento (vtable[0]) com flag=1
    if (pManager != NULL)
    {
        // Chamada: pManager->vtable[0](pManager, 1);
        // Provavelmente: Release(1) ou Shutdown(TRUE)
        pManager->vtable[0](pManager, 1);    
    }

    // 6. Zera flag global de "Engine Ativo/Inicializado"
    g_EngineInitialized = 0;                 // DAT_101331d0 = 0

    // 7. Fim do escopo SEH (dispara unwind/destrutores locais)
    __SEH_Scope_Exit(-1);                    // *(EBP-4) = -1

    // 8. Finalização tardia (restauração modo vídeo, CoUninitialize, etc)
    FinalizeSystemState();                   // FUN_1008cc47()

    // 9. Retorno padrão (Epilogo SEH restaurado automaticamente pelo compilador)
    // ExceptionList = *(EBP-0xC); // Feito no epílogo asm
}
```

---

## 6. Observações Finais
*   **Padrão Blitz3D/BB3D:** A sequência `PreShutdown -> GetSingleton -> VirtualCall(Release) -> ZeroGlobal -> Finalize` é consistente com o desligamento ordenado de motores baseados em componentes (inferência).
*   **Argumento `1` na Virtual Call:** Fortemente sugestivo de `IUnknown::Release` (decremento de contagem) ou `Shutdown(TRUE)` (forçar liberação). Dado o contexto de "Fim de Jogo", `Shutdown(TRUE)` é mais provável (inferência).
*   **`extraout_ECX`:** O uso do registrador `ECX` não inicializado visivelmente na função sugere que ele já continha um valor válido ao entrar (ex: `this` pointer passado via `fastcall` pelo chamador, ou valor de Thread Local Storage). A assinatura `void` na declaração Ghidra pode estar incompleta (inferência).