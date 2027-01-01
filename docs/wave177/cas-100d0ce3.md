## Relatório de Análise: `FUN_100d0ce3`

### 1. Nome Provável
`CarregarRecursoComIndice` / `LoadResourceWithIndex` (inferência)
*Baseado no padrão de chamar uma função de carregamento/criação (`FUN_100dc710`), atualizar um índice de saída (`param_5`) e retornar sucesso/falha booleano.*

---

### 2. Parâmetros
| Reg/Stack | Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `contexto` / `handleGerenciador` | `undefined4` | Provavelmente ponteiro para gerenciador de recursos, device gráfico ou contexto do jogo. |
| `param_2` | `arg2` | `undefined4` | Passado para `FUN_100dc710` (não utilizado diretamente aqui). |
| `param_3` | `arg3` | `undefined4` | Passado para `FUN_100dc710` (não utilizado diretamente aqui). |
| `param_4` | `tipoRecurso` / `flagsCriacao` | `undefined4` | Passado como 2º argumento para `FUN_100dc710`. |
| `param_5` | `pIndiceSaida` | `int *` | **Entrada/Saída**: Ponteiro para inteiro. Na entrada contém índice/ID base (`*param_5`). Na saída recebe o handle/índice do recurso criado. |

---

### 3. Passo a Passo
1.  **Chamada de Criação/Carregamento**: Invoca `FUN_100dc710` passando `param_1`, `param_4`, o valor atual apontado por `param_5` (`*param_5`), e constantes `0, 2, 1, 0`.
2.  **Armazenamento do Resultado**: O retorno de `FUN_100dc710` (handle/índice do recurso) é salvo em `iVar1` e escrito de volta no ponteiro de saída `*param_5`.
3.  **Verificação de Falha**: Testa se `iVar1 < 0` (valor negativo indica erro na API Blitz3D).
4.  **Tratamento de Erro**: Se falhou, zera o índice de saída (`*param_5 = 0`) e retorna `0` (FALSO).
5.  **Sucesso**: Se `iVar1 >= 0`, retorna `1` (VERDADEIRO) mantendo o novo índice em `*param_5`.

---

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso a globais ou estruturas com offset direto identificado neste trecho.*  
A função opera apenas nos parâmetros de pilha/registradores.

---

### 5. Chamadas Importantes
| Endereço | Função | Convenção | Argumentos Relevantes | Retorno |
| :--- | :--- | :--- | :--- | :--- |
| `0x100dc710` | `FUN_100dc710` | `cdecl` (inferência) | `param_1`, `param_4`, `*param_5` (idx base), `0`, `2`, `1`, `0` | `int` (Handle/Índice do recurso ou `< 0` se erro) |

*Observação: A assinatura de `FUN_100dc710` sugere uma função genérica de criação de recurso Blitz3D (ex: `CreateTexture`, `CreateMesh`, `LoadAnimImage` etc.) onde os argumentos `0, 2, 1, 0` correspondem a flags, formato, flags de memória, etc.*

---

### 6. Pseudocódigo Limpo

```c
// Inferência: Função wrapper para criar/carregar recurso e validar handle.
// Atualiza o índice de saída (param_5) com o handle retornado.
bool CarregarRecursoComIndice(
    void* contexto,        // param_1
    void* arg2,            // param_2 (não usado localmente)
    void* arg3,            // param_3 (não usado localmente)
    int tipoOuFlags,       // param_4
    int* pIndiceRecurso    // param_5 (In/Out: índice base -> handle final)
) {
    // Chama rotina interna de criação (ex: CreateTexture, LoadMesh, etc.)
    // Args: contexto, tipoOuFlags, indiceBase, 0, 2, 1, 0
    int handle = FUN_100dc710(contexto, tipoOuFlags, *pIndiceRecurso, 0, 2, 1, 0);
    
    *pIndiceRecurso = handle; // Atualiza saída

    // Blitz3D retorna handle negativo em caso de erro (ex: Out of Memory, Arquivo não encontrado)
    if (handle < 0) {
        *pIndiceRecurso = 0;  // Zera índice inválido
        return false;         // 0 = Falha
    }

    return true;              // 1 = Sucesso
}
```