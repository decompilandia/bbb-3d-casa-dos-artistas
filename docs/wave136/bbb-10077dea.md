# Relatório de Análise: `FUN_10077dea`

## 1. Informações Gerais
*   **Endereço:** `0x10077DEA`
*   **Nome Provável:** `ProcessKeyInput` / `HandleKeyboardMapping` (inferência)
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (Blitz3D BB runtime usa `__cdecl` tipicamente; `unaff_retaddr` sugere acesso ao endereço de retorno via registrador `EAX`/`EDX` ou stack frame não padrão).
*   **Retorno:** `int` (Código de tecla processado/mapeado).

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Código bruto da tecla pressionada (provavelmente *Virtual Key Code* ou *Scan Code*). |

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Nome (Ghidra) | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x100FE7E8` | `DAT_100fe7e8` | `int` / `bool` | **Flag de estado global**. Se `0` (falso), executa lógica simples de mapeamento ASCII. Se não-zero (verdadeiro), executa lógica complexa com callbacks. |
| `0x100D113C` | `DAT_100d113c` | `void (*)(void*)` | **Ponteiro de Função 1 (Callback Enter/Pre)**. Chamado com `&DAT_1012F938` antes de processar a tecla se flag ativa. |
| `0x100D1138` | `DAT_100d1138` | `void (*)(void*)` | **Ponteiro de Função 2 (Callback Leave/Post)**. Chamado com `&DAT_1012F938` após processar (se flag `DAT_1012F934` ativa) ou no `else` final. |
| `0x1012F938` | `DAT_1012f938` | `struct` / `void*` | **Contexto/Estado Compartilhado**. Passado como argumento para os callbacks acima. Tamanho desconhecido. |
| `0x1012F934` | `DAT_1012f934` | `int` / `bool` | **Flag de Condição Interna**. Verificada dentro do bloco `DAT_100FE7E8 != 0`. Controla se `FUN_1007AC83`/`FUN_1007ACE4` são chamados. |

## 4. Chamadas Importantes (Funções Externas)

| Endereço | Nome (Ghidra) | Assinatura Estimada | Propósito (Inferência) |
| :--- | :--- | :--- | :--- |
| `0x10077E59` | `FUN_10077e59` | `int FUN_10077e59(int ret_addr)` | **Processamento Principal da Tecla**. Recebe o endereço de retorno original (`unaff_retaddr`). Provavelmente faz lookup em tabela de mapeamento ou chama hook de script. |
| `0x1007AC83` | `FUN_1007ac83` | `void FUN_1007ac83(int param)` | **Push State / Lock / Enter Context**. Chamado com `0x13` (19 decimal). Pode ser "Enter Critical Section", "Push Input Context" ou "Set Focus". |
| `0x1007ACE4` | `FUN_1007ace4` | `void FUN_1007ace4(int param)` | **Pop State / Unlock / Leave Context**. Chamado com `0x13`. Par simétrico de `FUN_1007AC83`. |

## 5. Análise Passo a Passo

1.  **Verificação de Modo Global (`DAT_100FE7E8`):**
    *   Se **`0` (Modo Simples/Bruto)**:
        *   Verifica se `param_1` está no intervalo `0x61` a `0x7A` (`'a'` a `'z'` minúsculo).
        *   Se sim, retorna `param_1 - 0x20` (converte para maiúsculo `'A'`-`'Z'`).
        *   Se não, cai no `return param_1` final (retorna código original inalterado).
    *   Se **Não-Zero (Modo Avançado/Com Hooks)**:
        1.  Chama **Callback Pre** (`DAT_100D113C`) passando Contexto (`&DAT_1012F938`).
        2.  Salva **Callback Post** (`DAT_100D1138`) em `pcVar1`.
        3.  Verifica **Flag Interna** (`DAT_1012F934 != 0`).
        4.  **Se Flag Interna Ativa (`bVar2 == true`):**
            *   Chama **Callback Post** (`DAT_100D1138`) *novamente* (com Contexto).
            *   Chama `FUN_1007AC83(0x13)` (**Enter Context/Lock**).
        5.  **Processamento Principal:**
            *   Chama `FUN_10077E59(unaff_retaddr)`. **Nota:** Passa o endereço de retorno da função *chamadora* (`unaff_retaddr`), não `param_1`. O resultado sobrescreve `param_1`.
        6.  **Finalização Condicional:**
            *   **Se Flag Interna Ativa:** Chama `FUN_1007ACE4(0x13)` (**Leave Context/Unlock**).
            *   **Se Flag Interna Inativa:** Chama **Callback Post** (`pcVar1`) passando Contexto.
        7.  Retorna `param_1` (resultado de `FUN_10077E59`).

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Tipos inferidos para clareza
typedef void (*CallbackFunc)(void* context);

// Globals (Endereços originais mantidos)
extern int      g_InputModeFlag;        // 0x100FE7E8
extern CallbackFunc g_Callback_Pre;     // 0x100D113C
extern CallbackFunc g_Callback_Post;    // 0x100D1138
extern void*    g_InputContext;         // 0x1012F938
extern int      g_InternalInputFlag;    // 0x1012F934

// Forward declarations
int  ProcessKeyInternal(int return_address); // FUN_10077E59
void EnterInputContext(int id);              // FUN_1007AC83 (0x13)
void LeaveInputContext(int id);              // FUN_1007ACE4 (0x13)

int ProcessKeyInput(int raw_key_code)
{
    // Modo Simples: Apenas normalização ASCII minúsculo -> maiúsculo
    if (g_InputModeFlag == 0) {
        // 'a'(0x61) <= raw_key_code <= 'z'(0x7A)
        if (raw_key_code > 0x60 && raw_key_code < 0x7B) {
            return raw_key_code - 0x20; // Para maiúsculo
        }
        return raw_key_code; // Fora do intervalo, retorna bruto
    }

    // --- Modo Avançado (Hooks/Contexto) ---

    // 1. Notificação Pré-Processamento
    if (g_Callback_Pre) {
        g_Callback_Pre(g_InputContext);
    }

    CallbackFunc post_callback = g_Callback_Post;
    bool internal_flag_active = (g_InternalInputFlag != 0);

    // 2. Preparação de Contexto Interno (se flag ativa)
    if (internal_flag_active) {
        // Chama Post antecipadamente? Ou notificação de "Enter"?
        if (post_callback) {
            post_callback(g_InputContext);
        }
        // Entra seção crítica/contexto ID 0x13 (19)
        EnterInputContext(0x13);
    }

    // 3. Processamento Core (Passando endereço de retorno do caller original!)
    // Inferência: FUN_10077E59 usa o return address para stack walking / security check / JIT lookup.
    int processed_key = ProcessKeyInternal(__builtin_return_address(0)); // unaff_retaddr

    // 4. Limpeza / Pós-Processamento
    if (internal_flag_active) {
        // Sai seção crítica/contexto ID 0x13
        LeaveInputContext(0x13);
    } else {
        // Notificação Pós-Processamento padrão
        if (post_callback) {
            post_callback(g_InputContext);
        }
    }

    return processed_key;
}
```

## 7. Observações e Inferências Críticas

1.  **`unaff_retaddr` (Inferência Forte):** O uso do endereço de retorno (`unaff_retaddr`) como argumento para `FUN_10077E59` é atípico para lógica de jogo padrão. Sugere:
    *   **Anti-Debug / Integridade:** Verificação se o caller é legítimo.
    *   **Scripting VM / JIT:** A VM Blitz3D pode usar o endereço de retorno para identificar qual instrução bytecode/chamada nativa solicitou o input.
    *   **Hooking:** Sistema de hook que precisa saber quem chamou para encadear corretamente.
2.  **Lógica de Callbacks Duplos (Inferência):** No bloco `internal_flag_active`, `g_Callback_Post` é chamado **duas vezes**: uma antes de `EnterInputContext` e outra (implícita) não acontece pois o `else` pula a chamada final. Parece um padrão *Enter/Leave* onde o "Enter" notifica o contexto e o "Leave" limpa, mas o `else` garante notificação se não houver contexto interno.
3.  **Constante `0x13` (19):** ID fixo passado para Enter/Leave. Provavelmente um índice de *Input Context Stack* ou *Critical Section ID* específico do módulo de input.
4.  **Intervalo `0x61`-`0x7A`:** Confirma tratamento de caracteres ASCII minúsculos (`a-z`) para maiúsculos (`A-Z`) no modo simples. O modo avançado delega totalmente para `FUN_10077E59`.
5.  **`DAT_100FE7E8` como "Modo Jogo/Editor":** Pode distinguir entre *Runtime do Jogo* (hooks ativos, scripts rodando) vs *Launcher/Tool/Modo Bruto* (apenas mapeamento de tecla).