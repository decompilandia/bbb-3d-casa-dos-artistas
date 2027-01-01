# Relatório de Análise — `FUN_100d0b6c`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x100D0B6C` |
| Nome original | `FUN_100d0b6c` (não recuperado) |
| Nome provável | `InicializarTodosOsElementos` / `RegistrarElementosDaLista` (inferência) |
| Assinatura real | `void FUN_100d0b6c(void)` |
| Assinatura sugerida | `void InicializarElementos(void)` (inferência) |

**Justificativa do nome:** a rotina percorre uma lista global de objetos, inicializa cada um via callback e dispara duas mensagens de registro/configuração em cada um. O padrão é típico de um *setup* de批量 (batch) executado uma única vez, geralmente no carregamento de fase ou na inicialização do subsistema.

---

## 2. Parâmetros

Nenhum. A função não recebe argumentos e não retorna valor. Todo o estado vem de **globais** e de **ponteiros de função** obtidos em tempo de execução.

---

## 3. Globais e ponteiros de função envolvidos

| Símbolo | Tipo aparente | Papel (inferência) |
|---|---|---|
| `DAT_1010039C` | `int (*)(void)` | Ponteiro de função que **retorna a quantidade de elementos** da lista global (ex.: `GetElementCount()`). |
| `DAT_10100398` | `void (*)(void*, int, int, int, int)` | Ponteiro de função que **cria/registra/inicializa** um elemento, recebendo o ponteiro do elemento e seu índice. Os três últimos argumentos são passados como `0`. |
| `DAT_10138BF0` | `DWORD*` | **Base do array global** de elementos. |

> Observação: `DAT_10100398` e `DAT_1010039C` são endereços consecutivos e ambos contêm ponteiros de função — muito provavelmente pertencem a uma **tabela de callbacks / vtable / tabela de imports** do motor (inferência).

---

## 4. Estrutura do elemento (stride = `0x4D` dwords = **308 bytes**)

O ponteiro `puVar3` avança `0x4D` posições de 4 bytes por iteração, ou seja, cada registro ocupa **0x134 bytes**.

| Offset (bytes) | Offset (dwords) | Uso observado |
|---|---|---|
| `0x00` | `0x00` | **Handle / ID do objeto** — primeiro dword, lido como `*puVar3` e repassado a `FUN_100D09DE` (inferência: identificador de entidade). |
| `0x04` | `0x01` | **Buffer de saída** da mensagem `0x1005` (recebe o resultado). |
| `0x98` | `0x26` | **Buffer de saída** da mensagem `0x1004` (recebe o resultado). |
| `0x12C` | `0x4B` | Campo marcado com `-1` (`0xFFFFFFFF`) após a mensagem `0x1005` — provável **sentinel / "não inicializado" / handle inválido** (inferência). |
| `0x130` | `0x4C` | Campo marcado com `-1` (`0xFFFFFFFF`) após a mensagem `0x1004` — idem (inferência). |
| `0x134` | `0x4D` | Início do próximo registro. |

---

## 5. Chamada importante: `FUN_100D09DE`

```c
FUN_100D09DE(handle, codigo, tag, buffer_saida, status_local);
```

| Arg | Registro | Valores observados |
|---|---|---|
| 1º | `*puVar3` | Handle do elemento (offset `0x00`) |
| 2º | constante | `0x1005` (1ª chamada) / `0x1004` (2ª chamada) |
| 3º | constante | `0x50030001` (idêntico nas duas chamadas) |
| 4º | `puVar3 + 1` / `puVar3 + 0x26` | Ponteiro para buffer de saída dentro do registro |
| 5º | `auStack_4` | Buffer local de 4 bytes (provável código de retorno/status) |

**Interpretações prováveis (inferência):**

- `FUN_100D09DE` é um ** despachante de mensagem / evento** do motor (estilo `SendMessage`, `Notify` ou `EmitEvent`).
- `0x1005` e `0x1004` são **códigos de mensagem/opcode** consecutivos — sugerem um par de operações relacionadas (ex.: "criar recurso" / "configurar recurso", ou "obter" / "definir").
- `0x50030001` parece ser um **valor empacotado** (tipo + classe + flags), já que é constante nas duas chamadas e não varia por elemento. Ex.: `0x5003` = tipo/subsistema, `0x0001` = versão/flag.
- `auStack_4` é um *out-param* de 4 bytes cujo conteúdo **não é lido** pela função — o status é descartado (possível verificação de erro omitida ou tratada em outro lugar).

---

## 6. Passo a passo

1. Chama `(*DAT_1010039C)()` para obter `iVar1` = **número de elementos** da lista global.
2. Inicializa o contador `iVar2 = 0`.
3. Se `iVar1 <= 0`, **sai imediatamente** (nenhuma iteração — o `do/while` só é alcançado com contagem positiva).
4. Carrega `puVar3 = &DAT_10138BF0` (base do array).
5. **Loop** (enquanto `iVar2 < iVar1`):
   1. `(*DAT_10100398)(puVar3, iVar2, 0, 0, 0)` — inicializa/registrar o elemento atual, informando seu índice.
   2. `FUN_100D09DE(*puVar3, 0x1005, 0x50030001, puVar3 + 0x01, &auStack_4)` — envia a mensagem `0x1005` ao handle do elemento; resultado gravado no offset `0x04`.
   3. `puVar3[0x4B] = -1` — marca o campo do offset `0x12C` como inválido/não usado.
   4. `FUN_100D09DE(*puVar3, 0x1004, 0x50030001, puVar3 + 0x26, &auStack_4)` — envia a mensagem `0x1004`; resultado gravado no offset `0x98`.
   5. `puVar3[0x4C] = -1` — marca o campo do offset `0x130` como inválido/não usado.
   6. `iVar2++`; `puVar3 += 0x4D` (avança 308 bytes para o próximo registro).
6. Retorna (`void`).

---

## 7. Observações técnicas

- **Ausência de verificação de erro:** o retorno de `FUN_100D09DE` e o conteúdo de `auStack_4` são ignorados. Falhas em elementos individuais não interrompem o loop.
- **Loop `do/while` protegido por `if`:** o compilador gerou um `do { } while (i < n)` envolvido por `if (0 < n)`, evitando uma iteração indevida quando a contagem é zero ou negativa.
- **Ordenação das mensagens:** `0x1005` é enviada antes de `0x1004`, apesar de `0x1004 < 0x1005`. Isso indica que a ordem não é sequencial-numérica, mas definida pela lógica do jogo (inferência: `0x1005` prepara algo que `0x1004` consome, ou vice-versa).
- **Sentinelas `-1`:** os campos `0x12C` e `0x130` são sempre redefinidos para `-1` **depois** de cada par de mensagens, o que sugere que eles são consumidos/invalidados por essas mensagens (padrão "consome e invalida").

---

## 8. Pseudocódigo limpo

```c
// Estrutura de um elemento da lista global (inferida)
typedef struct {
    DWORD handle;          // 0x00 - identificador do objeto
    DWORD saida_1005;      // 0x04 - resultado da mensagem 0x1005
    BYTE  pad_01[0x94];    // 0x08 .. 0x97
    DWORD saida_1004;      // 0x98 - resultado da mensagem 0x1004
    BYTE  pad_9C[0x90];    // 0x9C .. 0x12B
    DWORD sentinel_a;      // 0x12C - definido como -1
    DWORD sentinel_b;      // 0x130 - definido como -1
} TElemento;               // sizeof = 0x134 (308 bytes)

// Ponteiros de função em tabela global (inferência)
typedef int  (*PFN_OBTER_CONTAGEM)(void);
typedef void (*PFN_INICIALIZAR)(TElemento* pElem, int indice, int a, int b, int c);

extern PFN_OBTER_CONTAGEM DAT_1010039C;
extern PFN_INICIALIZAR    DAT_10100398;
extern TElemento          DAT_10138BF0[];

// Despachante de mensagem/evento do motor (inferência)
extern void FUN_100D09DE(DWORD handle, DWORD codigo, DWORD tag,
                         DWORD* buffer_saida, DWORD* status);

void InicializarElementos(void)
{
    int total;
    int i;
    TElemento *p;
    DWORD status;   // out-param não utilizado

    total = DAT_1010039C();          // quantidade de elementos
    if (total <= 0)
        return;

    p = DAT_10138BF0;
    for (i = 0; i < total; i++, p++) {

        // 1) Cria/registra o elemento, informando seu índice
        DAT_10100398(p, i, 0, 0, 0);

        // 2) Mensagem 0x1005 -> resultado em offset 0x04
        FUN_100D09DE(p->handle, 0x1005, 0x50030001,
                     &p->saida_1005, &status);
        p->sentinel_a = 0xFFFFFFFF;  // invalida offset 0x12C

        // 3) Mensagem 0x1004 -> resultado em offset 0x98
        FUN_100D09DE(p->handle, 0x1004, 0x50030001,
                     &p->saida_1004, &status);
        p->sentinel_b = 0xFFFFFFFF;  // invalida offset 0x130
    }
}
```

---

## 9. Resumo executivo

Rotina de **inicialização em lote**: consulta quantos elementos existem na lista global `DAT_10138BF0`, e para cada um dos registros de 308 bytes executa um callback de registro (`DAT_10100398`) seguido de duas mensagens ao motor (`0x1005` e `0x1004`, ambas com a tag constante `0x50030001`), gravando os resultados nos offsets `0x04` e `0x98` e invalidando os campos `0x12C` e `0x130` com `-1`. Não há tratamento de erro nem retorno de status.