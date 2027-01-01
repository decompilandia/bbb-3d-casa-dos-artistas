# Relatório de Análise: `FUN_1007fdb8`

## 1. Nome Provável
`InicializarSistemaOuRecurso_Once` (inferência)  
*Padrão típico de "Initialize Once" / "Lazy Initialization" guardado por flag global.*

## 2. Parâmetros
**Nenhum** (`void`).

## 3. Passo a Passo
1.  **Verificação de Guarda (Guard Clause):** Verifica se a variável global `DAT_100fea28` é zero (falso).
2.  **Bloco de Inicialização (executa apenas se `DAT_100fea28 == 0`):**
    1.  Chama `FUN_1007ac83(0xb)` — *Possível aquisição de lock, início de seção crítica ou setup de contexto para ID 11 (0xB)* (inferência).
    2.  **Re-verificação (Double-Check):** Testa `DAT_100fea28` novamente (proteção contra race condition ou reentrância).
    3.  Se ainda zero:
        1.  Chama `FUN_1007fde6()` — *Lógica real de inicialização do recurso/sistema* (inferência).
        2.  Incrementa `DAT_100fea28` (torna não-zero, marcando como "inicializado").
    4.  Chama `FUN_1007ace4(0xb)` — *Possível liberação de lock, fim de seção crítica ou cleanup de contexto para ID 11* (inferência).
3.  **Retorno:** Encerra a função.

## 4. Globais / Estruturas (Offsets)
| Endereço | Nome (Ghidra) | Tipo Provável | Uso na Função |
| :--- | :--- | :--- | :--- |
| `0x100fea28` | `DAT_100fea28` | `int` / `bool` (flag) | **Flag de estado de inicialização.** `0` = Não inicializado; `!= 0` = Inicializado. Acessado para leitura (2x) e escrita (1x). |

## 5. Chamadas Importantes
| Endereço | Nome (Ghidra) | Convenção | Argumentos | Retorno | Papel Estimado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0x1007ac83` | `FUN_1007ac83` | `cdecl` | `int (0xb)` | `void` | **EnterCriticalSection / Lock / BeginContext** (inferência). ID `0xB` (11 decimal) identifica o recurso. |
| `0x1007fde6` | `FUN_1007fde6` | `cdecl` | `void` | `void` | **Rotina Principal de Inicialização** (inferência). Contém a lógica pesada de setup. |
| `0x1007ace4` | `FUN_1007ace4` | `cdecl` | `int (0xb)` | `void` | **LeaveCriticalSection / Unlock / EndContext** (inferência). Par correspondente à `FUN_1007ac83`. |

## 6. Pseudocódigo Limpo

```c
// Flag global de inicialização (offset 0x100fea28)
// 0 = Não inicializado, 1 = Inicializado
extern int g_InicializacaoConcluida; // DAT_100fea28

// Protótipos das chamadas internas
void EnterContextoRecurso(int recursoID);      // FUN_1007ac83
void ExecutarInicializacaoInterna(void);       // FUN_1007fde6
void LeaveContextoRecurso(int recursoID);      // FUN_1007ace4

// ID do recurso/sistema (constante 0xB = 11)
#define RECURSO_ID_SISTEMA_X 0xB

void InicializarSistemaOuRecurso_Once(void)
{
    // Fast-path: já inicializado
    if (g_InicializacaoConcluida != 0) {
        return;
    }

    // Entra na seção crítica / contexto do recurso 0xB
    EnterContextoRecurso(RECURSO_ID_SISTEMA_X);

    // Double-check locking pattern (segurança extra single-threaded ou reentrância)
    if (g_InicializacaoConcluida == 0)
    {
        // Executa a inicialização real (carrega assets, aloca memória, etc.)
        ExecutarInicializacaoInterna();

        // Marca como inicializado (incremento serve como set-to-1)
        g_InicializacaoConcluida = g_InicializacaoConcluida + 1;
    }

    // Sai da seção crítica / contexto
    LeaveContextoRecurso(RECURSO_ID_SISTEMA_X);
}
```