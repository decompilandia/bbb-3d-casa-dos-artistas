# Relatório de Análise: `FUN_1009fc3e`

## 1. Informações Gerais
*   **Endereço:** `0x1009FC3E`
*   **Nome Provável:** `ProcessarEventoSistemaOuCallback` (inferência)
*   **Convenção de Chamada:** `__cdecl` (sem parâmetros, sem valor de retorno)
*   **Contexto:** Jogo Blitz3D (BBB3D/Casa dos Artistas). A função verifica flags de estado global (`DAT_10133300`, `DAT_10133304`) e executa uma sequência de "setup/execução/cleanup" envolvendo `FUN_1009fc77` e um callback armazenado em `DAT_10133528`.

---

## 2. Parâmetros
*   **Nenhum.** A função opera exclusivamente sobre variáveis globais.

---

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Nome Simbólico (Ghidra) | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x10133300` | `DAT_10133300` | `int` / `enum` | **Flag de Estado Principal**. Controla o fluxo principal (valores observados: `0`, `1`). |
| `0x10133304` | `DAT_10133304` | `int` / `bool` | **Flag de Estado Secundário/Condição Extra**. Verificado apenas se `DAT_10133300 == 0`. |
| `0x10133528` | `DAT_10133528` | `void (*)()` (function pointer) | **Ponteiro para Callback/Handler**. Aponta para uma função sem argumentos/retorno a ser executada no meio do processo. |

---

## 4. Chamadas Importantes

| Endereço | Função | Descrição |
| :--- | :--- | :--- |
| `0x1009FC77` | `FUN_1009fc77` | Função de gerenciamento de estado/recurso. Chamada com `0xFC` (início/bloco) e `0xFF` (fim/desbloqueio). |
| `DAT_10133528` | `(Callback Dinâmico)` | Executa lógica customizada injetada (ex: script de evento, IA, transição de cena). |

---

## 5. Passo a Passo (Lógica de Alto Nível)

1.  **Verificação de Condição de Entrada:**
    *   A função prossegue **SE**:
        *   `DAT_10133300 == 1` (Estado Ativo Primário) **OU**
        *   `DAT_10133300 == 0` **E** `DAT_10133304 == 1` (Estado Inativo Primário + Condição Secundária Ativa).
    *   Caso contrário, retorna imediatamente sem fazer nada.

2.  **Fase de Inicialização / Bloqueio (`0xFC`):**
    *   Chama `FUN_1009fc77(0xFC)`. Provavelmente prepara o sistema (trava input, inicia modo de corte, aloca buffer, etc.).

3.  **Execução do Callback Dinâmico:**
    *   Verifica se `DAT_10133528` não é nulo.
    *   Se válido, chama o ponteiro de função `(*DAT_10133528)()`.

4.  **Fase de Finalização / Liberação (`0xFF`):**
    *   Chama `FUN_1009fc77(0xFF)`. Provavelmente restaura o estado anterior (destrava input, finaliza modo de corte, libera buffer).

5.  **Retorno.**

---

## 6. Pseudocódigo Limpo

```c
// Variáveis Globais (Mapeamento de Memória)
extern int g_GameStateMain;        // 0x10133300
extern int g_GameStateSecondary;   // 0x10133304
extern void (*g_pCurrentCallback)(); // 0x10133528

// Protótipo da função auxiliar (offset 0x1009FC77)
void SystemManager_SetMode(unsigned char mode); // Inferência: mode 0xFC=Enter, 0xFF=Leave

void ProcessarEventoSistemaOuCallback(void)
{
    // 1. Guarda de entrada: Estado Principal Ativo OU (Principal Inativo E Secundário Ativo)
    if (g_GameStateMain == 1 || (g_GameStateMain == 0 && g_GameStateSecondary == 1))
    {
        // 2. Entra no modo especial / Trava sistema (0xFC)
        SystemManager_SetMode(0xFC);

        // 3. Executa lógica customizada registrada (Callback)
        if (g_pCurrentCallback != NULL)
        {
            g_pCurrentCallback();
        }

        // 4. Sai do modo especial / Libera sistema (0xFF)
        SystemManager_SetMode(0xFF);
    }
}
```

---

## 7. Observações e Inferências
*   **(inferência)** Os valores `0xFC` e `0xFF` passados para `FUN_1009fc77` sugerem pares de **Enter/Leave**, **Push/Pop**, **Lock/Unlock** ou **Begin/End** de um contexto específico (ex: Cutscene, Menu Modal, Loading Screen).
*   **(inferência)** `DAT_10133300` age como um "Master Switch". `DAT_10133304` permite uma execução "one-shot" ou condicional mesmo com o master desligado (`0`).
*   **(inferência)** O ponteiro `DAT_10133528` é típico de sistemas de **eventos scriptados** ou **estados de IA** em engines Blitz3D, onde a engine chama um hook de lógica de jogo.
*   A função não modifica os globais `DAT_10133300`, `DAT_10133304` ou `DAT_10133528`; apenas os lê. A limpeza do callback (setar para NULL) provavelmente ocorre dentro do próprio callback ou em `FUN_1009fc77(0xFF)`.