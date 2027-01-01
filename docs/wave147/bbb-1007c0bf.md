# Relatório de Análise: `FUN_1007c0bf`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1007C0BF`
*   **Nome Provável:** `ProcessarEntidadeOuCallback` (inferência) / `ExecutarSeValido`
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra x86, stack cleanup pelo caller)
*   **Parâmetros:**
    *   `param_1` (`int` / `void*`): Ponteiro para uma estrutura de objeto/entidade (inferência: `Entity*` ou `Object*`).

## 2. Estruturas e Offsets (Inferidos do Uso)
| Offset | Tipo | Descrição (Inferência) |
| :--- | :--- | :--- |
| `+0x18` | `void*` / `int` | Ponteiro para dados de contexto, callback ou sub-objeto principal. Passado como 1º arg para `FUN_10075e6e`. |
| `+0x1C` | `int*` | Ponteiro para uma estrutura secundária (vtable? sub-sistema?). Desreferenciado para ler offset `+4`. |
| `+0x04` (via `param_1+0x1C`) | `int` | Valor/ID/Flags necessário para execução. Passado como 2º arg para `FUN_10075e6e`. Se zero, a execução é abortada. |

## 3. Variáveis Locais
| Variável | Tipo | Descrição |
| :--- | :--- | :--- |
| `local_14` | `void*` | Backup do ponteiro `ExceptionList` (FS:[0]) para restauração. |
| `puStack_10` | `undefined1*` | Endereço do handler de exceção (`LAB_10080c24`). |
| `puStack_c` | `undefined*` | Endereço do escopo/registro de exceção (`DAT_100d26e0`). |
| `local_8` | `undefined4` | Flag de estado da exceção (definido como 0 antes da chamada de risco). |

## 4. Chamadas Importantes
1.  **`FUN_10075e6e(void* arg1, int arg2)`** @ `0x10075E6E`
    *   Função principal de processamento. Recebe o ponteiro do offset `+0x18` e o valor do offset `+0x1C+4`.
    *   Executada dentro de um bloco `__try`/`__except` (SEH) manual.

## 5. Passo a Passo (Lógica de Alto Nível)
1.  **Prólogo SEH Manual:** Configura um frame de exceção (Structured Exception Handling) na pilha, salvando o `ExceptionList` anterior (`local_14`) e instalando o handler `LAB_10080c24` com escopo `DAT_100d26e0`.
2.  **Validação de Parâmetro:** Verifica se `param_1` não é nulo.
3.  **Validação de Estrutura Interna:**
    *   Acessa `ptr_secundario = *(int*)(param_1 + 0x1C)`.
    *   Lê `valor_chave = *(int*)(ptr_secundario + 4)`.
    *   Se `valor_chave == 0`, pula a execução principal.
4.  **Execução Protegida:**
    *   Zera `local_8` (flag de estado "try ativo").
    *   Chama `FUN_10075e6e(*(void**)(param_1 + 0x18), valor_chave)`.
5.  **Epílogo SEH:** Restaura `ExceptionList` original (`local_14`) removendo o frame da lista encadeada do FS:[0].
6.  **Retorno.**

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estruturas inferidas para clareza
typedef struct {
    int campo_04; // Offset +4 lido em param_1+0x1C
    // ... outros campos
} EstruturaSecundaria;

typedef struct {
    char padding_00[0x18];
    void*        ptr_contexto_ou_callback; // Offset +0x18
    EstruturaSecundaria* ptr_secundaria;   // Offset +0x1C
    // ... outros campos
} EntidadeJogo;

// Handler de exceção instalado (endereço fixo no binário)
// __except_handler3 ou similar em LAB_10080c24
// Escopo de exceção em DAT_100d26e0

void ProcessarEntidadeOuCallback(EntidadeJogo* entidade) // FUN_1007c0bf
{
    // Variáveis de frame SEH (x86 FS:[0] chain)
    EXCEPTION_REGISTRATION_RECORD frame_seh;
    EXCEPTION_REGISTRATION_RECORD* prev_exception_list;
    DWORD exception_flags = 0; // local_8

    // 1. Validação rápida de ponteiro nulo
    if (entidade == NULL) {
        return;
    }

    // 2. Acesso à estrutura secundária (offset 0x1C)
    EstruturaSecundaria* sec = entidade->ptr_secundaria;
    if (sec == NULL) {
        return;
    }

    // 3. Leitura do valor condicional (offset +4 da secundária)
    int valor_chave = sec->campo_04;
    if (valor_chave == 0) {
        return;
    }

    // 4. Configuração Manual do Bloco __try (SEH Frame Registration)
    // Equivalente a: __try { ... } __except(Handler) { ... }
    prev_exception_list = (EXCEPTION_REGISTRATION_RECORD*)NtCurrentTeb()->NtTib.ExceptionList;
    
    frame_seh.Next = prev_exception_list;
    frame_seh.Handler = (PEXCEPTION_ROUTINE)0x10080C24; // LAB_10080c24
    // frame_seh.ScopeTable = (PSCOPE_TABLE)0x100D26E0; // DAT_100d26e0 (implícito no handler)
    
    NtCurrentTeb()->NtTib.ExceptionList = &frame_seh;

    // 5. Flag indicando entrada no bloco try (para o handler saber o estado)
    exception_flags = 0; 

    // 6. Chamada Principal Protegida
    // Passa contexto (offset 0x18) e valor lido (offset 0x1C+4)
    FUN_10075e6e(entidade->ptr_contexto_ou_callback, valor_chave);

    // 7. Desmontagem do Frame SEH (Finally / Fim do __try)
    NtCurrentTeb()->NtTib.ExceptionList = prev_exception_list;
    
    return;
}
```

## 7. Observações Finais
*   **Padrão Blitz3D/BBB3D:** O uso de SEH manual (`FS:[0]` chain) é característico do compilador **BlitzBasic/Blitz3D** (backend C/C++ gerado), usado para implementar `Try`/`Catch`/`Finally` da linguagem Blitz dentro do código nativo x86.
*   **Segurança:** A função garante que `FUN_10075e6e` só seja chamada se a cadeia de ponteiros (`entidade -> ptr_secundaria -> campo_04`) for válida e não nula, evitando *Access Viations* previsíveis, enquanto o SEH captura falhas inesperadas dentro de `FUN_10075e6e`.
*   **Offset `0x18` e `0x1C`:** Comuns em objetos de entidade Blitz para armazenar ponteiros para dados de renderização, lógica ou scripts.