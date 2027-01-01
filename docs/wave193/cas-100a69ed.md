# Relatório de Análise: `FUN_100a69ed`

## 1. Informações Gerais
*   **Endereço:** `0x100a69ed`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, sem valor de retorno explícito).
*   **Nome Provável:** `VerificaCodigoAcesso_InicializaCallback` (inferência)
*   **Contexto:** Provavelmente executado durante a inicialização ou verificação de um código de acesso/registro (chave de 3 caracteres) para registrar um callback de renderização/atualização.

---

## 2. Parâmetros
*   **Nenhum.** A função opera exclusivamente sobre variáveis globais.

---

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Nome Original | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x10133678` | `DAT_10133678` | `char *` | Ponteiro para string contendo o código de acesso/chave digitada ou lida do registro. |
| `0x10133668` | `DAT_10133668` | `uint32_t` / `bool` | **Flag de Validação:** Recebe `1` (true) se o comprimento da string em `0x10133678` for exatamente 3; `0` (false) caso contrário. |
| `0x1013367c` | `DAT_1013367c` | `uint32_t` | **Flags de Estado do Jogo/Engine:** Bitmask. Verifica bit 2 (`0x4`). Se não setado, zera a variável inteira (reset de estado). |
| `0x101001fc` | `DAT_101001fc` | `void (*)(void *, int)` | **Ponteiro de Função (Callback Register):** Função do engine Blitz3D para registrar callbacks (ex: `SetGraphicsCallback`, `SetUpdateCallback` ou similar). Recebe ponteiro para função e inteiro (ordem/prioridade). |

---

## 4. Chamadas Importantes

1.  **`_strlen` (CRT):** Calcula o comprimento da string em `DAT_10133678`.
2.  **`(*DAT_101001fc)(FUN_100a6a24, 1)`:** Registra a função `FUN_100a6a24` como callback no engine, com prioridade/ordem `1`.
    *   *Nota:* `FUN_100a6a24` está logo após esta função no binário (offset `+0x37`), sugerindo ser a rotina de callback principal (renderização ou lógica de frame).

---

## 5. Passo a Passo (Análise Lógica)

1.  **Obtenção do Tamanho da Chave:** Chama `_strlen` no buffer global `DAT_10133678` (string do código de acesso).
2.  **Validação de Comprimento:** Compara o tamanho retornado com `3`.
    *   Se **igual a 3**: Define `DAT_10133668 = 1` (Válido).
    *   Se **diferente de 3**: Define `DAT_10133668 = 0` (Inválido).
3.  **Registro de Callback:** Chama a função apontada por `DAT_101001fc` passando `FUN_100a6a24` (endereço da próxima função) e `1` (provavelmente prioridade ou tipo de evento).
4.  **Verificação/Reset de Flags Globais:** Testa o bit `0x4` (bit 2) em `DAT_1013367c`.
    *   Se o bit **NÃO** estiver setado (`== 0`): Zera `DAT_1013367c` completamente (limpa todas as flags de estado).
    *   Se o bit **ESTIVER** setado: Mantém o valor atual de `DAT_1013367c` inalterado.
5.  **Retorno:** Fim da função.

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Offsets reais mantidos)
extern char *g_szAccessCode;        // 0x10133678
extern uint32_t g_bIsCodeValid;     // 0x10133668
extern uint32_t g_dwEngineFlags;    // 0x1013367c
extern void (*g_pfnRegisterCallback)(void *callbackFunc, int priority); // 0x101001fc

// Forward declaration da callback registrada
void Callback_LoopPrincipal(void); // FUN_100a6a24

void VerificaCodigoAcesso_InicializaCallback(void)
{
    size_t len;

    // 1. Valida se o código de acesso tem exatamente 3 caracteres
    len = strlen(g_szAccessCode);
    g_bIsCodeValid = (len == 3); // Define flag global: 1=Válido, 0=Inválido

    // 2. Registra a função principal de loop/render no engine (Blitz3D)
    // Prioridade 1 (geralmente "First" ou "Normal")
    g_pfnRegisterCallback(Callback_LoopPrincipal, 1);

    // 3. Gerenciamento de flags de estado global
    // Se a flag 0x4 (bit 2) NÃO estiver ativa, reseta todo o estado (zera a variável)
    if ((g_dwEngineFlags & 0x4) == 0) {
        g_dwEngineFlags = 0;
    }

    return;
}
```

---

## 7. Observações e Inferências Finais

*   **Mecânica de "Chave de 3 Letras":** A validação `len == 3` sugere fortemente um sistema de "Access Code" ou "Cheat Code" curto (ex: "BBB", "CDA", "VIP") digitado em um menu de entrada de texto. (inferência)
*   **Callback `FUN_100a6a24`:** Por estar adjacente no código (`0x100a6a24`), é quase certamente a função de *Main Loop* / *Render Frame* / *AppTick*. O registro aqui implica que o jogo só "começa de verdade" (entra no loop) após esta verificação. (inferência)
*   **Flag `0x4` em `g_dwEngineFlags`:** Funciona como uma "Guard Flag". Se o jogo já foi inicializado corretamente uma vez (bit 4 setado), ele preserva as outras flags. Se não, faz um *hard reset* das flags globais. (inferência)
*   **Ausência de Branch por Validade:** Note que **não há `if (g_bIsCodeValid)`** bloqueando o registro do callback. O callback é registrado **independentemente** da validade do código. A flag `g_bIsCodeValid` provavelmente é consultada *dentro* de `Callback_LoopPrincipal` para decidir se renderiza o jogo ou uma tela de "Código Inválido". (inferência baseada no fluxo de controle)