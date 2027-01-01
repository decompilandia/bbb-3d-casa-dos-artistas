# Relatório de Análise: `FUN_100ac8ae`

## 1. Informações Gerais
*   **Endereço:** `0x100ac8ae`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador)
*   **Nome Provável:** `ProcessEntityCallback` / `ExecuteEntityMethod` / `DispatchEntityEvent` (inferência)
*   **Retorno:** `undefined4` (provavelmente `int` ou `bool`, 0 para falha/sem processamento, valor de retorno do callback para sucesso)

## 2. Parâmetros
| Reg/Pilha | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` | `entityHandle` / `entityPtr` | Identificador ou ponteiro para a entidade alvo. |
| `param_2` | `int` | `vtablePtr` / `classInstance` | Ponteiro para uma estrutura contendo uma **vtable** (tabela de funções virtuais). Espera-se offsets `+0x8`, `+0xc`. |
| `param_3` | `undefined4` | `eventData` / `arg` | Argumento genérico passado para os callbacks (ex: ponteiro para struct de evento, delta time, etc). |

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_101337a0`** (`0x101337a0`): Flag global de estado do sistema/motor.
    *   Tipo: `int` / `bool`.
    *   Uso: Guarda de entrada ("early exit"). Se 0, a função retorna 0 imediatamente.
    *   Significado provável: `g_EngineInitialized`, `g_GameRunning`, `g_SystemActive` (inferência).

### Estrutura Apontada por `param_1` (Retorno de `FUN_100ac230`)
*   **Offset `+0x0`**: (Desconhecido, ponteiro base)
*   **Offset `+0x8`**: `int*` -> **Ponteiro para VTable da Entidade** (Chamado `entityVTable` no código).
    *   **VTable Offset `+0x28`**: `code*` -> **Callback/Method 10** (ex: `OnEvent`, `HandleMessage`, `Process`).
*   **Offset `+0x10`**: `int` -> **Flag/Condição de Habilitação** (ex: `isActive`, `hasHandler`, `flags`).
    *   Verificado `!= 0` antes de chamar o callback da VTable `+0x28`.

### Estrutura Apontada por `param_2` (VTable Externa/Contexto)
*   **Offset `+0x8`**: `code*` -> **Função `Cleanup` / `Release` / `PostProcess`**.
    *   Assinatura: `func(param_3, uVar3, 0)`.
    *   Chamada **sempre** no final (se `FUN_100ac230` sucesso), independentemente da flag `+0x10`.
*   **Offset `+0xC`**: `code*` -> **Função `Prepare` / `Acquire` / `PreProcess`**.
    *   Assinatura: `func(param_3)` -> retorna `undefined4` (`uVar3`).
    *   Chamada **antes** do callback da entidade.
    *   Resultado (`uVar3`) passado para a função `Cleanup` (`+0x8`).

## 4. Chamadas Importantes
1.  **`FUN_100ac230(param_1)`**: Resolve `param_1` para um ponteiro de estrutura interna da entidade (`iVar2`). Retorna 0 se inválido.
2.  **`(*(code **)(param_2 + 0xc))(param_3)`** (`PreProcess`): Prepara contexto, retorna token/estado (`uVar3`).
3.  **`(*(code **)(entityVTable + 0x28))(param_2, param_3)`** (`EntityCallback`): Callback principal da entidade (offset 10 da vtable). Executa apenas se `ent->flags & 0x10 != 0` e ponteiro válido. Retorno vira `uVar4` (retorno da função principal).
4.  **`(*(code **)(param_2 + 0x8))(param_3, uVar3, 0)`** (`Cleanup`): Libera/Finaliza contexto usando token do `PreProcess`. Chamada **garantida** (finally-like).

## 5. Passo a Passo (Lógica)
1.  **Verificação Global:** Checa `DAT_101337a0`. Se falso (0), retorna 0 imediatamente.
2.  **Resolução de Entidade:** Chama `FUN_100ac230(param_1)` para obter ponteiro interno (`iVar2`). Se falhar (retorna 0), retorna 0.
3.  **Fase de Preparação (Externo):** Chama função no offset `+0xC` de `param_2` (`PreProcess`), passando `param_3`. Salva retorno em `uVar3`.
4.  **Fase de Execução (Entidade - Condicional):**
    *   Verifica se `iVar2 + 0x10` (flag da entidade) é não-zero.
    *   Verifica se VTable da entidade (`iVar2 + 0x8`) tem função válida no offset `+0x28`.
    *   Se ambos verdadeiros: Chama callback da entidade (`EntityCallback`) passando `param_2` (contexto externo) e `param_3`. Salva retorno em `uVar4`.
5.  **Fase de Limpeza (Externo - Obrigatória):** Chama função no offset `+0x8` de `param_2` (`Cleanup`), passando `param_3`, `uVar3` (token do prep), e `0` (flag/constante).
6.  **Retorno:** Retorna `uVar4` (resultado do callback da entidade, ou 0 se não executou).

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef void (*CallbackFunc)(void* arg1, void* arg2, int arg3);
typedef void* (*PreProcessFunc)(void* arg);
typedef int  (*EntityCallbackFunc)(void* externalContext, void* eventData);
typedef int  (*EntityLookupFunc)(void* handle);

// Globals
extern int g_SystemActive; // DAT_101337a0

// Offsets de Estrutura Entidade Interna (EntityInternal)
#define OFF_ENT_VTABLE      0x08 // EntityVTable*
#define OFF_ENT_FLAGS       0x10 // int (flags/active)

// Offsets de VTable da Entidade (EntityVTable)
#define VT_ENT_ON_EVENT     0x28 // EntityCallbackFunc (10th virtual method)

// Offsets de Estrutura Contexto Externo (ExternalContext/VTable)
#define OFF_CTX_CLEANUP     0x08 // CallbackFunc (Cleanup/Release)
#define OFF_CTX_PREPARE     0x0C // PreProcessFunc (Prepare/Acquire)

int ProcessEntityCallback(void* entityHandle, ExternalContext* ctx, void* eventData)
{
    // 1. Guarda Global
    if (!g_SystemActive) {
        return 0;
    }

    // 2. Resolve Entidade
    EntityInternal* ent = FUN_100ac230(entityHandle); // (inferência: nome da função)
    if (!ent) {
        return 0;
    }

    int returnValue = 0; // uVar4

    // 3. Fase Prepare (Contexto Externo)
    // ctx->Prepare(eventData) -> retorna token/estado
    void* prepToken = ctx->vtable[OFF_CTX_PREPARE / 4](eventData); // uVar3

    // 4. Fase Execução (Callback da Entidade) - Condicional
    // Checa flag ent->flags (offset 0x10) e existência do handler na vtable (offset 0x28)
    if (ent->flags != 0) { // *(int*)(iVar2 + 0x10)
        EntityVTable* entVTable = ent->vtable; // *(int*)(iVar2 + 0x8)
        if (entVTable && entVTable->OnEvent) { // offset 0x28
            // Chama ent->OnEvent(ctx, eventData)
            returnValue = entVTable->OnEvent(ctx, eventData); // uVar4
        }
    }

    // 5. Fase Cleanup (Contexto Externo) - Sempre executa (Finally)
    // ctx->Cleanup(eventData, prepToken, 0)
    ctx->vtable[OFF_CTX_CLEANUP / 4](eventData, prepToken, 0);

    // 6. Retorna resultado do callback da entidade (ou 0)
    return returnValue;
}
```