# Relatório de Análise: `FUN_1001feb9`

## 1. Informações Gerais
*   **Endereço:** `0x1001feb9`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe 1 argumento na stack/registrador.
*   **Nome Provável:** `ProcessarEntidadePrincipal` ou `AtualizarObjetoJogoComCallback` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
| Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `int` ou ponteiro) | Contexto/Parâmetro passado para o callback final (ex: delta time, ID de evento, ponteiro para estrutura de estado). |

## 3. Globais e Estruturas Acessadas

| Endereço / Símbolo | Tipo Inferido | Descrição / Uso |
| :--- | :--- | :--- |
| `DAT_100fad60` | `int *` (Ponteiro para **vtable** / Interface) | Ponteiro global para um objeto principal (provavelmente a instância do "Game", "EntityManager" ou "Player"). Offset `0x0`. |
| `DAT_100fae05` | `char` / `bool` | Flag global de estado (ex: `g_bPausado`, `g_bMenuAtivo`, `g_bInicializado`). Offset `0x0` relativo à base de dados. |
| `*piVar1 + 0x18` | `void (*)(undefined4, int)` | **Função virtual** no índice 3 (offset `0x18` / 24 bytes) da vtable apontada por `DAT_100fad60`. |

## 4. Chamadas Importantes (Sub-rotinas)

| Endereço | Nome Provável (inferência) | Descrição |
| :--- | :--- | :--- |
| `FUN_1001fd42` | `VerificarEstadoGlobal` / `AtualizarSistemasGlobais` | Executada se o objeto principal existe. Pode checar flags, input, ou tempo. |
| `FUN_1001f629` | `ProcessarLogicaEspecifica` / `AtualizarFisicaIA` | Executada **apenas se** `DAT_100fae05 == 0` (falso). Lógica condicional sensível ao estado da flag. |
| `*(code **)(*piVar1 + 0x18)` | `VirtualMethod_Update` / `OnFrame` | Callback polimórfico no objeto principal (`piVar1`). Recebe `param_1` e `0` como argumentos. |

## 5. Passo a Passo (Análise Lógica)

1.  **Obtenção do Objeto Principal:** Carrega o ponteiro global `DAT_100fad60` para `piVar1`.
2.  **Verificação de Validade (Null Check):** Se `piVar1` for `NULL` (0x0), a função retorna imediatamente sem fazer nada.
3.  **Execução de Rotina Global (`FUN_1001fd42`):** Chama uma função de manutenção/verificação global.
4.  **Checagem de Flag de Controle (`DAT_100fae05`):**
    *   Se a flag for **falsa (0 / '\0')**: Chama `FUN_1001f629` (lógica adicional de update).
    *   Se a flag for **verdadeira (!= 0)**: Pula a chamada de `FUN_1001f629`.
5.  **Dispatch Polimórfico (Virtual Call):** Chama o método virtual no offset `0x18` (3º método da vtable) do objeto `piVar1`, passando `param_1` e `0` (constante).
6.  **Retorno:** Fim da função.

## 6. Pseudocódigo Limpo (C Style)

```c
// Globais (Definições inferidas para contexto)
extern void* g_pObjetoPrincipal;        // DAT_100fad60
extern char  g_flagControleUpdate;      // DAT_100fae05

// Protótipos das chamadas internas
void VerificarSistemasGlobais(void);    // FUN_1001fd42
void ProcessarLogicaCondicional(void);  // FUN_1001f629

// Definição da VTable inferida para o objeto principal
typedef struct {
    void*   destructor;      // +0x00
    void*   metodo_1;        // +0x04
    void*   metodo_2;        // +0x08
    void    (*UpdateCallback)(void* contexto, int arg2); // +0x18 (Índice 3)
    // ... outros métodos
} PrincipalVTable;

typedef struct {
    PrincipalVTable* vptr;
    // ... dados do objeto
} ObjetoPrincipal;

void ProcessarEntidadePrincipal(void* param_1) // FUN_1001feb9
{
    ObjetoPrincipal* pObj = (ObjetoPrincipal*)g_pObjetoPrincipal;

    // 1. Null Check
    if (pObj == NULL) {
        return;
    }

    // 2. Rotina global obrigatória
    VerificarSistemasGlobais();

    // 3. Lógica condicional baseada em flag global
    // (inferência: flag == 0 significa "estado normal/jogo rodando")
    if (g_flagControleUpdate == 0) {
        ProcessarLogicaCondicional();
    }

    // 4. Chamada Virtual (Offset 0x18 -> Índice 3)
    // Passa param_1 (contexto original) e 0 (hardcoded)
    pObj->vptr->UpdateCallback(param_1, 0);
}
```

## 7. Observações Finais
*   **Padrão Blitz3D/BBB3D:** O uso de vtables manuais (estilo COM/C++) e globais para o estado do jogo é característico do runtime BBB3D.
*   **Offset `0x18`:** Corresponde ao 4º ponteiro na vtable (índice 3). Em engines 3D, índices baixos costumam ser `Update`, `Render`, `HandleEvent`, `Collide`. `Update` é a inferência mais forte.
*   **Flag `DAT_100fae05`:** Controla se `FUN_1001f629` roda. Pode ser uma flag de "Pausa", "Menu Aberto" ou "Cena Carregando". O fato de pular a lógica quando **verdadeira** sugere que `0` = "Jogo Ativo".
*   **Argumento `0` na Virtual Call:** Geralmente indica um parâmetro opcional não usado (ex: `flags`, `recursion_depth`, `player_index`) ou um valor padrão hardcoded para este caminho de código específico.