# Relatório de Análise: `FUN_1001fcf4`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1001FCF4` |
| **Nome Provável** | `DispatchRenderCall` / `HookedGraphicsFunction` / `GraphicsWrapper` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, 4 parâmetros na pilha/registradores) |
| **Tamanho** | Pequeno (bloco condicional único) |

---

## 2. Parâmetros
A função recebe 4 argumentos genéricos de 32 bits (`undefined4`). Dado o contexto de engine gráfica (Blitz3D), é **provável (inferência)** que correspondam a parâmetros padrão de uma chamada de desenho ou configuração de estado (ex: `x, y, width, height` ou `r, g, b, a` ou ponteiros para estruturas).

| Ordem | Nome Sugerido | Tipo | Observação |
| :--- | :--- | :--- | :--- |
| 1 | `param_1` | `uint32_t` / `float*` / `void*` | Contexto dependente da função alvo |
| 2 | `param_2` | `uint32_t` / `float*` / `void*` | |
| 3 | `param_3` | `uint32_t` / `float*` / `void*` | |
| 4 | `param_4` | `uint32_t` / `float*` / `void*` | |

---

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100FAE08` | `DAT_100fae08` | `int` / `bool` / `uint32_t` | **Flag de estado global / Hook Ativo**. Controla o fluxo de execução (0 = Original, !=0 = Hook/Custom). |
| `0x100D125C` | `DAT_100d125c` | `void (*)(undefined4, undefined4, undefined4, undefined4)` | **Ponteiro de Função Original**. Armazena o endereço da função original da engine (ex: `bbDrawRect`, `bbSetColor`, etc.) que está sendo hookada. |

> **Nota:** Os offsets são absolutos (base `0x10000000` típica de módulos BBB3D/Blitz3D).

---

## 4. Chamadas Importantes (Call Graph)

| Endereço | Função | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1001F8F6` | `FUN_1001f8f6` | **Custom / Hook Handler** | Lógica personalizada do mod/jogo (ex: renderização customizada, cheat, logging). Recebe os mesmos 4 parâmetros. |
| `*DAT_100D125C` | `(Indireto)` | **Original Engine Function** | Executa a funcionalidade original da Blitz3D se o hook não estiver ativo. |

---

## 5. Passo a Passo (Lógica)

1.  **Verificação de Flag**: Lê a variável global `DAT_100fae08` (offset `0x100FAE08`).
2.  **Branch `FALSE` (Flag == 0)**:
    *   Chama a função original da engine via ponteiro armazenado em `DAT_100d125c` (offset `0x100D125C`), repassando os 4 parâmetros inalterados.
3.  **Branch `TRUE` (Flag != 0)**:
    *   Chama a função interna `FUN_1001f8f6` (provavelmente o handler do hook/mod), repassando os 4 parâmetros.
4.  **Retorno**: `void` (não há valor de retorno observado).

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Definições de tipo para clareza (inferência)
typedef void (*GraphicsFunc_t)(uint32_t p1, uint32_t p2, uint32_t p3, uint32_t p4);

// Globais (Offsets reais do binário)
/* 0x100FAE08 */ extern int32_t g_HookActiveFlag;        // DAT_100fae08
/* 0x100D125C */ extern GraphicsFunc_t g_OriginalFuncPtr; // DAT_100d125c

// Forward declaration do handler customizado
void CustomGraphicsHandler(uint32_t p1, uint32_t p2, uint32_t p3, uint32_t p4); // FUN_1001f8f6

// ---------------------------------------------------------
// Função: DispatchRenderCall (FUN_1001fcf4)
// ---------------------------------------------------------
void DispatchRenderCall(uint32_t param_1, uint32_t param_2, uint32_t param_3, uint32_t param_4)
{
    // Se o hook NÃO está ativo (flag == 0), chama a função original da engine
    if (g_HookActiveFlag == 0)
    {
        // Chamada indireta via ponteiro salvo no hook setup
        if (g_OriginalFuncPtr != NULL) // (inferência: verificação de segurança comum)
        {
            g_OriginalFuncPtr(param_1, param_2, param_3, param_4);
        }
    }
    // Se o hook ESTÁ ativo (flag != 0), desvia para lógica customizada
    else
    {
        CustomGraphicsHandler(param_1, param_2, param_3, param_4);
    }
}
```

---

## 7. Observações Finais & Inferências

*   **Padrão de Hook (Detour/Trampoline):** Esta é a estrutura clássica de um **hook de função** (detour). O código original da engine foi sobrescrito (provavelmente um `JMP 0x1001FCF4` no prólogo da função alvo) para vir para este dispatcher.
*   **`DAT_100d125c` (Trampoline):** Provavelmente aponta para uma *trampoline* (cópia dos bytes originais + jump para o resto da função original) ou para a função original se o hook for feito via IAT/EAT patching (menos provável em BBB3D).
*   **`DAT_100fae08` (Toggle):** Permite ligar/desligar o mod/hack em tempo de execução sem desinstalar o hook (útil para compatibilidade ou menus).
*   **`FUN_1001f8f6`:** Provavelmente implementa a feature específica (ex: *Wallhack, Chams, Custom HUD, Fix de Aspect Ratio*).
*   **Parâmetros:** Sem a assinatura da função original hookada, não é possível nomear `param_1..4` com precisão. Em Blitz3D, funções gráficas comuns usam `float` (passados como `int` nos registradores/pilha x87) ou `int` para handles/colors.