## Relatório de Análise: `FUN_10020bee`

### 1. Nome Provável
`ProcessarEntidadeCondicional` ou `AtualizarEstadoEntidadeComCallback` (inferência)
*Base: A função verifica um flag na estrutura da entidade (`param_1 + 0x60`) e registra um callback (`FUN_10020c12`) com parâmetros variáveis.*

---

### 2. Parâmetros
| Registrador | Nome | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `Entidade*` / `struct Obj*` | Ponteiro para a estrutura da entidade/objeto a ser processada. |

*Convenção: `__fastcall` (Borland/Microsoft), primeiro argumento em `ECX`.*

---

### 3. Passo a Passo
1.  **Inicialização/Reset Global**: Chama `FUN_10020e46()` (provavelmente limpa estado global, lista de renderização ou prepara frame).
2.  **Verificação de Flag**: Lê o byte no offset `0x60` da estrutura da entidade (`param_1`).
3.  **Definição de Modo/Parâmetro**:
    *   Se o flag for **0 (falso)**: Define `uVar1 = 0`.
    *   Se o flag for **não-zero (verdadeiro)**: Define `uVar1 = 5`.
4.  **Registro de Callback**: Chama `FUN_1008715c` passando:
    *   Ponteiro para função: `FUN_10020c12` (handler de atualização/renderização).
    *   Contexto/Objeto: `param_1 + 100` (offset `0x64`, subestrutura ou dados específicos).
    *   Parâmetro extra/Modo: `uVar1` (0 ou 5).
5.  **Retorno**: Fim da função.

---

### 4. Globais, Estruturas e Offsets (Inferidos)

#### Estrutura Principal: `Entidade` (Tamanho mínimo: `0x68` bytes)
| Offset | Tipo | Nome Provável | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x60` | `char` / `bool` | `flagAtivo` / `estadoEspecial` | Testado para definir modo do callback. |
| `+0x64` | `void*` / `SubStruct*` | `dadosCallback` / `contextoEspecifico` | Passado como 2º argumento para `FUN_1008715c`. |

#### Funções Importantes (Endereços Fixos)
| Endereço | Nome Atribuído (Inferido) | Assinatura Provável | Papel |
| :--- | :--- | :--- | :--- |
| `0x10020e46` | `ResetFrameState` / `LimparEstadoGlobal` | `void __fastcall()` | Preparação global (limpa listas, contadores). |
| `0x1008715c` | `RegistrarCallback` / `AgendarTarefa` | `void __cdecl(void* func, void* ctx, int modo)` | Registra `FUN_10020c12` para execução posterior (render/update loop). |
| `0x10020c12` | `HandlerEntidade` / `CallbackAtualizacao` | `void __fastcall(void* ctx, int modo)` | Lógica principal da entidade (processada depois). |

---

### 5. Pseudocódigo Limpo (C Anotado)

```c
// Definições de tipo inferidas
typedef struct Entidade Entidade;

// Protótipos das funções chamadas (inferência de assinatura)
void __fastcall ResetFrameState(void);
void __cdecl RegistrarCallback(void (*handler)(void*, int), void* contexto, int modo);
void __fastcall HandlerEntidade(void* contexto, int modo); // Em 0x10020c12

// Offset 0x60: Flag de controle (booleano)
// Offset 0x64: Ponteiro para dados de contexto do callback
struct Entidade {
    char padding_0[0x60];
    char flagControle;        // +0x60
    char padding_61[3];
    void* contextoCallback;   // +0x64
    // ... resto da estrutura
};

/**
 * Processa uma entidade decidindo qual modo de callback registrar.
 * Chamada provavelmente uma vez por frame por entidade ativa.
 */
void __fastcall ProcessarEntidadeCondicional(Entidade* entidade)
{
    // 1. Prepara estado global do frame/sistema
    ResetFrameState();

    int modoCallback;

    // 2. Decide modo baseado no flag da entidade
    if (entidade->flagControle == 0) {
        modoCallback = 0; // Modo "Desativado" / "Padrão" / "Init"
    } else {
        modoCallback = 5; // Modo "Ativo" / "Especial" / "Update Completo"
    }

    // 3. Agenda o handler principal (FUN_10020c12) com o contexto específico (+0x64)
    //    O sistema de callbacks (FUN_1008715c) provavelmente gerencia uma lista de execução.
    RegistrarCallback(HandlerEntidade, entidade->contextoCallback, modoCallback);
}
```

---

### 6. Observações Finais
*   **Arquitetura de Callbacks**: O jogo usa um sistema de *deferred execution* (execução diferida). `FUN_10020bee` não executa a lógica da entidade, apenas a **agenda** no sistema central (`FUN_1008715c`).
*   **Magic Number `5`**: Valor hardcoded para o estado "ligado". Pode ser um enum (ex: `ENTITY_STATE_ACTIVE = 5`).
*   **`FUN_10020e46`**: Chamado *dentro* do loop de entidade. Se for "Limpar Lista Global", isso implica que a lista é reconstruída a cada frame (típico de *immediate mode* ou *render queues* simples do Blitz3D).
*   **Offset `+100` (`0x64`)**: Aponta para uma subestrutura. Em Blitz3D, entidades complexas frequentemente têm ponteiros para `TMesh`, `TEntity` nativo ou structs de gameplay anexados após a struct base C++.