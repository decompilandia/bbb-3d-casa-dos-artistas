# Relatório de Análise: `FUN_100cd9f9`

## 1. Informações Gerais
*   **Endereço:** `0x100cd9f9`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, sem valor de retorno)
*   **Nome Provável:** `ResetGameStateAndCleanup` / `HandleGameModeCleanup` (inferência)
*   **Contexto:** Provavelmente chamado durante transição de tela, fim de partida ou reinicialização do estado principal do jogo.

---

## 2. Parâmetros
*   **Nenhum.** A função não recebe argumentos via pilha ou registradores.

---

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Nome no Decompilador | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10138ba0` | `DAT_10138ba0` | `int` / `enum GameState` | **Variável de estado global.** Controla o fluxo principal do jogo (ex: Menu, Jogando, Pausado, Game Over). |

**Valores Observados para `DAT_10138ba0`:**
*   `3`: Estado que dispara `FUN_100e7ea3`.
*   `2`: Estado que dispara `FUN_100e77c3`.
*   `0`: Valor de reset atribuído ao final (provavelmente `STATE_MENU` ou `STATE_INIT`).

---

## 4. Chamadas Importantes (Callees)

| Endereço | Nome no Decompilador | Descrição Provável |
| :--- | :--- | :--- |
| `0x100e7ea3` | `FUN_100e7ea3` | Rotina de limpeza/descarregamento específica para o **Estado 3** (ex: Fim de Jogo, Créditos, ou Fase Específica). |
| `0x100e77c3` | `FUN_100e77c3` | Rotina de limpeza/descarregamento específica para o **Estado 2** (ex: Gameplay Ativo, Fase Principal). |

---

## 5. Passo a Passo (Lógica da Função)

1.  **Verifica Estado Atual:** Lê a variável global `DAT_10138ba0`.
2.  **Branch Estado 3:** Se o valor for **3**:
    *   Chama `FUN_100e7ea3()` para executar limpeza específica desse estado.
3.  **Branch Estado 2:** Senão, se o valor for **2**:
    *   Chama `FUN_100e77c3()` para executar limpeza específica desse estado.
4.  **Reset Global:** Independentemente do branch executado (ou se nenhum foi), define `DAT_10138ba0 = 0`.
5.  **Retorno:** Encerra a função.

---

## 6. Pseudocódigo Limpo

```c
// Variável Global (Offset 0x10138ba0)
// Estados conhecidos: 0=Reset/Menu, 2=Gameplay, 3=FimDeJogo/Especial (inferência)
extern int g_GameState; // DAT_10138ba0

// Protótipos das rotinas de limpeza (inferência de nomes)
void Cleanup_State_3_Specific(void); // FUN_100e7ea3
void Cleanup_State_2_Gameplay(void); // FUN_100e77c3

void ResetGameStateAndCleanup(void)
{
    // Executa limpeza condicional baseada no estado anterior
    if (g_GameState == 3) 
    {
        Cleanup_State_3_Specific();
    }
    else if (g_GameState == 2) 
    {
        Cleanup_State_2_Gameplay();
    }

    // Força retorno ao estado inicial (Menu/Inicialização)
    g_GameState = 0;
}
```

---

## 7. Observações e Inferências
*   **(inferência)** A função atua como um "State Machine Exit Handler": garante que recursos do estado anterior (2 ou 3) sejam liberados antes de zerar a máquina de estados.
*   **(inferência)** Estados `2` e `3` são mutuamente exclusivos neste contexto (provavelmente Gameplay vs Cutscene/GameOver).
*   **(inferência)** Não há `default`/`else` para outros valores (ex: 1), sugerindo que a função é chamada apenas de contextos onde o estado é garantidamente 2 ou 3, ou que estados outros não requerem limpeza especial.
*   **(inferência)** `FUN_100e7ea3` e `FUN_100e77c3` provavelmente liberam malhas, texturas, sons, entidades ou timers alocados durante aqueles estados.