## Relatório de Análise: `FUN_100aa2fc`

### 1. Nome Provável
*   **`CallGlobalFunctionPtr_101003C4`** (inferência)
*   Alternativa: `ExecuteCallback_101003C4` (inferência)

### 2. Parâmetros
*   **Nenhum** (assinatura `void`).

### 3. Passo a Passo
1.  A função inicia no endereço `0x100AA2FC`.
2.  Recupera o valor de 32 bits armazenado no endereço global `0x101003C4` (símbolo `_DAT_101003c4`).
3.  Trata esse valor como um ponteiro para função (endereço de código).
4.  Executa um salto indireto (*indirect jump/call*) para o endereço contido nesse ponteiro.
5.  O fluxo de execução **não retorna** para a instrução seguinte (comportamento de *tail call* ou trampolim).

### 4. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x101003C4` | `_DAT_101003c4` | `void (*)()` (ponteiro para função `cdecl` sem args/retorno) | Variável global contendo o endereço da rotina a ser executada. Provavelmente populada durante inicialização ou troca de estado do jogo (inferência). |

> **Nota:** O aviso *"Globals starting with '_' overlap smaller symbols at the same address"* indica que pode haver outros símbolos (ex: `byte_101003c4`, `word_101003c4`) mapeados sobre este mesmo endereço no banco de dados do Ghidra.

### 5. Chamadas Importantes
*   **`(*_DAT_101003c4)()`**: Chamada indireta para o ponteiro armazenado em `0x101003C4`.
    *   Convenção de chamada: Provavelmente `__cdecl` (padrão Blitz3D/VC++ para callbacks globais), limpeza de pilha pelo chamador (irrelevante aqui pois não há args).
    *   **Risco:** Se o ponteiro for `NULL` (0x0) ou inválido, causará *Access Violation* (Crash).

### 6. Pseudocódigo Limpo

```c
// Endereço: 0x100AA2FC
// Trampolim para execução de ponteiro de função global armazenado em 0x101003C4.

// Protótipo do ponteiro esperado (inferência baseada na assinatura void FUN_100aa2fc(void))
typedef void (__cdecl *GlobalCallback_t)(void);

// Global: 0x101003C4
extern GlobalCallback_t g_pGlobalCallback; // _DAT_101003c4

void CallGlobalFunctionPtr_101003C4(void)
{
    // Salto direto (tail call) para a função apontada pela global.
    // Não há código após esta linha; o 'return' da função alvo retorna para quem chamou CallGlobalFunctionPtr.
    if (g_pGlobalCallback != NULL) // Verificação de segurança implícita necessária (inferência)
    {
        g_pGlobalCallback();
    }
    // Se NULL: comportamento indefinido (crash no hardware real).
}
```