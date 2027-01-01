# Relatório de Análise — `FUN_1009e8cf`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1009E8CF` |
| Nome no binário | `FUN_1009e8cf` |
| Nome provável | `CriarRegistroSessao` / `InicializarEntradaCache` (inferência) |
| Assinatura sugerida | `int CriarEntrada(void)` |
| Parâmetros | Nenhum (`void`) |
| Retorno | `int` — `1` = sucesso, `0` = falha |

> **Nota:** o nome acima é uma **inferência** baseada no padrão "alocar → consultar handle global → preencher campos → devolver status". Não há símbolos no binário que confirmem.

---

## 2. Dependências externas

### 2.1 Ponteiros de função (tabela de imports/vtable)

Estes são ponteiros armazenados em dados globais e chamados indiretamente — típico de módulos Blitz3D/BBB3D que resolvem APIs do sistema ou de outro módulo em tempo de carregamento.

| Global | Uso nesta função | Hipótese (inferência) |
|---|---|---|
| `DAT_10100194` | `(*DAT_10100194)()` — sem argumentos, devolve valor que vira *handle* | `ObterHandle()` / `AbrirRecurso()` / `GetProcessHandle()` |
| `DAT_10100190` | `(*DAT_10100190)(handle, buf)` — devolve `int` usado como status | `Consultar(handle, buf)` / `Ler(handle, buf)` / `QueryInfo()` |
| `DAT_1010018c` | `(*DAT_1010018c)()` — sem argumentos, devolve valor gravado no offset 0 | `GetTickCount()` / `ObterTempo()` |

Os três ponteiros são contíguos (`0x1010018C`, `0x10100190`, `0x10100194`), o que reforça a hipótese de serem entradas de uma **mesma tabela de funções** (inferência).

### 2.2 Variáveis globais de dados

| Global | Tipo aparente | Papel |
|---|---|---|
| `DAT_10114878` | `int` / `HANDLE` | Cache do *handle* obtido. É **escrito** no início da função e lido logo em seguida. |
| `DAT_1010018C`–`DAT_10100194` | ponteiros de função | Ver tabela acima |

### 2.3 Funções locais chamadas

| Endereço | Papel aqui | Hipótese (inferência) |
|---|---|---|
| `FUN_1009DDCE` | Chamada **antes** de tudo, sem argumentos, retorno ignorado | `RotinaInit()` / `Lock()` / `GarantirSubsistemaAtivo()` |
| `FUN_100A514B` | `FUN_100A514B(1, 0x74)` → ponteiro | **Alocador de bloco**: argumento 1 = tipo/classe/índice de pool, argumento 2 = tamanho em bytes (`0x74` = 116) |
| `FUN_1009E941` | Recebe o bloco recém-alocado | `ConstrutorBloco()` / `LimparEInicializar()` (chamada **após** o sucesso da consulta, antes de preencher os campos) |

---

## 3. Estrutura manipulada (bloco de `0x74` bytes)

Alocação de **116 bytes**. Apenas os dois primeiros campos são tocados nesta função:

| Offset | Tamanho | Escrita | Significado provável |
|---|---|---|---|
| `0x00` | 4 bytes | `(*DAT_1010018C)()` | *Timestamp* / marca temporal de criação (inferência: `GetTickCount`) |
| `0x04` | 4 bytes | `0xFFFFFFFF` | Identificador/slot inválido, contador ou "sem dono" (inferência) |
| `0x08`–`0x73` | 108 bytes | — | Não tocados aqui; presumivelmente inicializados por `FUN_1009E941` (inferência) |

> O valor `-1` em `0x04` combinado com um *timestamp* em `0x00` é o padrão clássico de **entrada de cache/TTL**: "criada agora, ainda não associada a nada".

---

## 4. Passo a passo

1. **Pré-condição** — chama `FUN_1009DDCE()`. O retorno é descartado; serve provavelmente como inicialização/garantia de que um subsistema está pronto (inferência).
2. **Obter handle** — chama `(*DAT_10100194)()` e guarda o resultado no global `DAT_10114878`.
3. **Validar handle** — se o valor for `-1` (sentinela de "inválido"), a função **aborta e devolve `0`**.
4. **Alocar bloco** — chama `FUN_100A514B(1, 0x74)`, pedindo 116 bytes do tipo/classe `1`.
5. **Validar alocação** — se o ponteiro for `NULL`, **aborta e devolve `0`**.
6. **Consultar o recurso** — chama `(*DAT_10100190)(DAT_10114878, bloco)`, passando o handle global e o bloco como buffer de saída.
7. **Validar resultado da consulta** — se retornar `0`, **aborta e devolve `0`**.
   - ⚠️ **Vazamento potencial:** nesse caminho o bloco de 116 bytes **não é liberado** (nenhuma chamada de `free` visível). Pode haver liberação interna em `FUN_100A514B`/outro caminho, ou se tratar de um vazamento real (inferência).
8. **Inicializar bloco** — chama `FUN_1009E941(bloco)`.
9. **Preencher campos** —
   - `bloco[0x04] = 0xFFFFFFFF`
   - `bloco[0x00] = (*DAT_1010018C)()`
10. **Sucesso** — devolve `1`.

### Fluxo resumido

```
FUN_1009DDCE()
   └─ handle = (*DAT_10100194)()      → DAT_10114878
        └─ handle != -1 ?
             └─ bloco = FUN_100A514B(1, 0x74)
                  └─ bloco != NULL ?
                       └─ (*DAT_10100190)(handle, bloco) != 0 ?
                            ├─ FUN_1009E941(bloco)
                            ├─ bloco[0x04] = -1
                            ├─ bloco[0x00] = (*DAT_1010018C)()
                            └─ return 1
   (qualquer falha) → return 0
```

---

## 5. Observações e pontos de atenção

- **Efeito colateral global:** a função **sobrescreve** `DAT_10114878` a cada invocação. Isso sugere que o valor é um *handle* de recurso único/reutilizável, e não um dado por-instância (inferência).
- **Ausência de desalocação nos caminhos de erro** (passo 7) — candidato a vazamento de memória.
- **Ausência de proteção contra reentrância:** não há lock visível além da possível ação de `FUN_1009DDCE`.
- **Ordem dos campos:** o offset `0x04` é escrito **antes** do offset `0x00`. Isso é irrelevante logicamente, mas indica que o compilador reordenou instruções independentes.
- Os três ponteiros de função formam um bloco contíguo (`0x1010018C`–`0x10100194`), consistente com uma **struct de API** ou tabela de *imports* preenchida em tempo de carregamento.

---

## 6. Pseudocódigo limpo

```c
/*
 * FUN_1009E8CF  ->  "CriarEntrada" (nome inferido)
 *
 * Cria e inicializa um registro de 116 bytes a partir de um handle global.
 * Retorna 1 em caso de sucesso, 0 em caso de falha em qualquer etapa.
 */
int CriarEntrada(void)
{
    int      handle;
    char    *registro;
    int      status;

    /* 1. Garante que o subsistema esteja pronto (função de apoio) */
    FUN_1009DDCE();

    /* 2. Obtém e memoriza o handle do recurso */
    handle = TabelaAPI->ObterHandle();      /* (*DAT_10100194)() */
    g_handleRecurso = handle;               /* DAT_10114878      */

    /* 3. Handle inválido? */
    if (handle == INVALID_HANDLE_VALUE)     /* -1 */
        return 0;

    /* 4. Aloca o registro: tipo/classe 1, tamanho 0x74 (116 bytes) */
    registro = AlocarBloco(1, 0x74);        /* FUN_100A514B */
    if (registro == NULL)
        return 0;

    /* 5. Consulta o recurso preenchendo o registro */
    status = TabelaAPI->Consultar(handle, registro);   /* (*DAT_10100190) */
    if (status == 0)
        return 0;                           /* ATENÇÃO: possível vazamento */

    /* 6. Inicializa os campos internos do registro */
    InicializarRegistro(registro);          /* FUN_1009E941 */

    /* 7. carimba o tempo de criação e marca o campo de ID como inválido */
    registro->id        = -1;               /* offset 0x04 */
    registro->timestamp = TabelaAPI->Tempo(); /* offset 0x00, (*DAT_1010018C)() */

    return 1;
}
```

### Estrutura sugerida (inferida)

```c
typedef struct {
    int  timestamp;   /* 0x00 — obtido de (*DAT_1010018C)()          */
    int  id;          /* 0x04 — inicializado como -1 (inválido)      */
    /* 0x08 .. 0x73 — 108 bytes não manipulados nesta função */
} TRegistro;          /* sizeof = 0x74 = 116 bytes */
```

---

## 7. Resumo das inferências

| Afirmação | Confiança |
|---|---|
| `FUN_100A514B(1, 0x74)` é um alocador (tipo, tamanho) | Alta |
| `DAT_1010018C/90/94` formam uma tabela de ponteiros de função | Alta (contiguidade) |
| `DAT_1010018C` devolve tempo/*tick* | Média |
| `DAT_10100194` devolve um *handle* | Média-alta |
| `DAT_10100190` é uma consulta/leitura que preenche o buffer | Média |
| `FUN_1009E941` inicializa o registro | Média |
| `FUN_1009DDCE` é init/lock | Baixa-média |
| Caminho do passo 7 vaza memória | Média |
| Estrutura é entrada de cache com TTL | Baixa-média |