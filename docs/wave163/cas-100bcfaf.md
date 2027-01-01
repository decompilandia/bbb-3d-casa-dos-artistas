## Relatório de Análise: `FUN_100bcfaf`

### 1. Nome Provável
`ProcessarEntidadeComCallback` ou `ExecutarRotinaEntidade` (inferência)
*Base: A função recebe dois ponteiros para estruturas (provavelmente `this` e `contexto/sistema`), invoca uma função de preparação (`FUN_100bc6a2`) e depois executa um callback armazenado na segunda estrutura três vezes com argumentos diferentes retirados da primeira estrutura.*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `pEntidade` | Ponteiro para a estrutura da entidade/objeto principal (acessa offsets `0x24`, `0x28`). |
| `param_2` | `int` (ptr) | `pContexto` | Ponteiro para estrutura de contexto/sistema que contém o callback e dados de usuário (acessa offsets `0x24`, `0x28`). |

**Retorno:** `undefined4` (sempre `0`).

---

### 3. Passo a Passo
1.  **Preparação:** Chama `FUN_100bc6a2(pEntidade, pContexto, 0)` — provavelmente inicializa estado ou valida a entidade para o contexto.
2.  **Recupera Callback:** Lê o ponteiro de função em `pContexto + 0x24` (**Callback**).
3.  **Recupera UserData:** Lê o valor em `pContexto + 0x28` (**UserData/ContextoDoCallback**).
4.  **Invocação 1:** Chama `Callback(UserData, *(pEntidade + 0x28))` — passa dado do offset `0x28` da entidade.
5.  **Invocação 2:** Chama `Callback(UserData, *(pEntidade + 0x24))` — passa dado do offset `0x24` da entidade.
6.  **Invocação 3:** Chama `Callback(UserData, pEntidade)` — passa o ponteiro da própria entidade.
7.  **Retorno:** Retorna `0`.

---

### 4. Globais / Estruturas (Offsets)
> **Nota:** Nomes de estruturas e campos são **inferências** baseadas no uso.

#### Estrutura: `ContextoCallback` (apontada por `param_2`)
| Offset | Tipo | Nome Sugerido | Uso |
| :--- | :--- | :--- | :--- |
| `+0x24` | `void (*)(void*, void*)` | `pfnCallback` | Ponteiro para função de callback (convenção: `func(userData, arg)`). |
| `+0x28` | `void*` | `pUserData` | Dado de contexto passado como 1º argumento ao callback. |

#### Estrutura: `Entidade` (apontada por `param_1`)
| Offset | Tipo | Nome Sugerido | Uso |
| :--- | :--- | :--- | :--- |
| `+0x24` | `void*` | `pDadoA` | Passado como 2º argumento na 2ª invocação. |
| `+0x28` | `void*` | `pDadoB` | Passado como 2º argumento na 1ª invocação. |
| `+0x00` | `Entidade*` | `this` | Ponteiro para si mesmo passado na 3ª invocação. |

---

### 5. Chamadas Importantes
| Endereço | Função | Descrição |
| :--- | :--- | :--- |
| `100bc6a2` | `FUN_100bc6a2` | Rotina de preparação/validação (recebe `pEntidade`, `pContexto`, `0`). |
| `*(pContexto+0x24)` | **Callback Dinâmico** | Função definida em runtime (ex: renderização, serialização, enumeração). Chamada **3 vezes**. |

---

### 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef void (*CallbackFunc_t)(void* pUserData, void* pArg);

typedef struct ContextoCallback {
    char _pad_0x00[0x24];
    CallbackFunc_t pfnCallback;  // +0x24
    void*          pUserData;    // +0x28
} ContextoCallback;

typedef struct Entidade {
    char _pad_0x00[0x24];
    void* pDadoA;                // +0x24
    void* pDadoB;                // +0x28
} Entidade;

// ---------------------------------------------------------
// FUN_100bcfaf
// ---------------------------------------------------------
int ProcessarEntidadeComCallback(Entidade* pEntidade, ContextoCallback* pContexto)
{
    // 1. Preparação/Validação
    FUN_100bc6a2(pEntidade, pContexto, 0);

    // 2. Guarda ponteiros para evitar loads repetidos (otimização manual)
    CallbackFunc_t callback = pContexto->pfnCallback;
    void*          userData = pContexto->pUserData;

    // 3. Sequência de 3 notificações via callback
    //    Ordem: DadoB (0x28), DadoA (0x24), Entidade Completa (this)
    
    if (callback != NULL) { // (inferência: verificação de segurança típica)
        callback(userData, pEntidade->pDadoB);  // Arg: offset 0x28
        callback(userData, pEntidade->pDadoA);  // Arg: offset 0x24
        callback(userData, pEntidade);          // Arg: ponteiro base (this)
    }

    return 0;
}
```