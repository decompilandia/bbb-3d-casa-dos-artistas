# Relatório de Análise — `FUN_100a3afd`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100A3AFD` (Thumb, bit 0 ligado) |
| Nome atual | `FUN_100a3afd` |
| Nome provável | `AccessarRegistroSeguro` / `ObterRegistroComValidacao` / `GetRecordSafe` **(inferência)** |
| Tipo de função | Wrapper de acesso com validação de índice + proteção de seção crítica |
| Retorno | `int` (`0xFFFFFFFF` em falha; valor de `FUN_100a3b62` em sucesso) |

**Natureza (inferência):** esta função **não é a implementação principal**. Ela é um *envelope* (wrapper) que valida um índice global, cerca a chamada real (`FUN_100a3b62`) com um par de funções simétricas (`FUN_100a8bbb` / `FUN_100a8c1a`) e, quando a validação falha, grava um código de erro em dois buffers globais e devolve `-1`.

---

## 2. Parâmetros

| Parâmetro | Tipo Ghidra | Interpretação |
|---|---|---|
| `param_1` | `uint` | **Índice global** (índice linear em uma tabela paginada). É o único parâmetro realmente interpretado localmente. |
| `param_2` | `undefined4` | Repassado sem alteração para `FUN_100a3b62` **(inferência: argumento da operação)** |
| `param_3` | `undefined4` | Repassado sem alteração para `FUN_100a3b62` **(inferência: segundo argumento da operação)** |

> Observação: `param_2` e `param_3` **não são tocados** por este wrapper — apenas encaminhados. Toda a lógica local recai sobre `param_1`.

---

## 3. Passo a passo

### Bloco A — Validação (curto-circuito)

**A.1 — Verificação de faixa**
```c
param_1 < DAT_1016a5a0
```
Compara o índice com um limite global. Se `param_1 >= limite`, cai direto no caminho de erro.

**A.2 — Cálculo de página e slot**
```c
pagina = param_1 >> 5;      // param_1 / 32
slot   = param_1 & 0x1F;    // param_1 % 32
```
A tabela é **paginada em blocos de 32 registros**.

**A.3 — Leitura do ponteiro de página**
```c
(&DAT_1016a4a0)[pagina]
```
`DAT_1016a4a0` é tratado por Ghidra como `undefined4*`, portanto `[pagina]` lê um **dword** em `DAT_1016a4a0 + 4*pagina`. Esse dword é usado como **ponteiro-base** da página. Ou seja: `DAT_1016a4a0` é um **vetor de ponteiros** (tabela de páginas), não um vetor de dados. **(inferência)**

**A.4 — Endereçamento do registro**
```c
base + 4 + slot * 0x24
```
- `+4` → a página tem um **cabeçalho de 4 bytes** antes do primeiro registro.
- `* 0x24` (36) → **stride de 36 bytes por registro**.
- Tamanho total da página: `4 + 32*36 = 1156 bytes (0x484)`. **(inferência)**

**A.5 — Teste do bit de validade**
```c
*(byte *)(base + 4 + slot*0x24) & 1
```
Lê o **primeiro byte** do registro e testa o **bit 0**. Esse byte é um campo de *flags*; o bit 0 indica, muito provavelmente, **"registro alocado / válido / em uso"**. **(inferência)**

> ⚠️ **Risco observado:** não há verificação de `NULL` no ponteiro de página antes do desreferenciamento. Se `DAT_1016a4a0[pagina]` for nulo, há leitura em endereço inválido. Isso sugere que páginas são pré-alocadas em lote e nunca parcialmente nulas — ou que a garantia de faixa em A.1 já cobre o caso.

### Bloco B — Caminho de sucesso

```c
FUN_100a8bbb(param_1);              // pré-condição: lock / preparar / marcar acesso
uVar1 = FUN_100a3b62(param_1, param_2, param_3);   // operação real
FUN_100a8c1a(param_1);              // pós-condição: unlock / liberar / desmarcar
return uVar1;
```
Par simétrico: `FUN_100a8bbb` está **0x5F bytes antes** de `FUN_100a8c1a`, e ambas recebem exatamente o mesmo argumento. Padrão clássico de **enter/leave**, **lock/unlock**, **addref/release** ou **begin/end**. **(inferência)**

O valor de retorno é **inteiramente propagado** de `FUN_100a3b62` — o wrapper não o altera.

### Bloco C — Caminho de falha

```c
puVar2 = FUN_1009dd1d();  *puVar2 = 9;   // grava código 9
puVar2 = FUN_1009dd26();  *puVar2 = 0;   // grava 0
return -1;
```
- `FUN_1009dd1d` e `FUN_1009dd26` estão **separadas por apenas 9 bytes** — são *stubs* minúsculos, tipicamente `MOV pc, lr` preceded by um carregamento de endereço de global. Cada uma devolve o **endereço de um slot global**. **(inferência)**
- O valor `9` é gravado como **código de erro/status**. O significado exato (ex.: "índice inválido", "não encontrado", "recurso não alocado") não é determinável aqui. **(inferência)**
- O valor `0` é gravado em um segundo slot, provavelmente um **resultado/handle "ausente"** ou **contador zerado**. **(inferência)**
- Retorna `-1` (`0xFFFFFFFF`) como sentinela de erro.

---

## 4. Globais e estruturas

### `DAT_1016a4a0` — Tabela de páginas (vetor de ponteiros)
| Offset | Conteúdo |
|---|---|
| `+0x00` | Ponteiro da página 0 |
| `+0x04` | Ponteiro da página 1 |
| `+4*n` | Ponteiro da página *n* (n = `índice >> 5`) |

Cada ponteiro aponta para uma página com layout:

| Offset na página | Tamanho | Conteúdo |
|---|---|---|
| `+0x00` | 4 | Cabeçalho da página (não lido aqui) **(inferência)** |
| `+0x04` | 36 | Registro 0 |
| `+0x28` | 36 | Registro 1 |
| `+0x04 + 36*k` | 36 | Registro *k* |
| … | … | … |
| `+0x480` | 36 | Registro 31 |

**Registro (36 bytes / `0x24`):**
| Offset | Tamanho | Conteúdo |
|---|---|---|
| `+0x00` | 1 | **Flags** — bit 0 = válido/em uso **(inferência)** |
| `+0x01` | 35 | Não inspecionado nesta função |

### `DAT_1016a5a0` — Limite de índice
Escalar global (`undefined4`). Interpretado como **contagem máxima de índices válidos** ou **limite superior exclusivo**. **(inferência)**

> Distância entre os dois globais: `0x1016A5A0 - 0x1016A4A0 = 0x100` (256 bytes) = **64 entradas de ponteiro**, cobrindo até `64 × 32 = 2048` registros. Se confirmado, o limite em `DAT_1016a5a0` deveria ser ≤ 2048. **(inferência)**

---

## 5. Chamadas importantes

| Alvo | Papel | Confiança |
|---|---|---|
| `FUN_100a8bbb(uint)` | Pré-operação: lock / preparar / marcar acesso | Alta (par simétrico) |
| `FUN_100a3b62(uint, uint, uint)` | **Operação real** — retorna o valor devolvido | Alta |
| `FUN_100a8c1a(uint)` | Pós-operação: unlock / liberar / desmarcar | Alta (par simétrico) |
| `FUN_1009dd1d()` | Devolve endereço de slot de **código de erro** | Média |
| `FUN_1009dd26()` | Devolve endereço de slot de **resultado/estado** | Média |

---

## 6. Pontos de atenção

1. **Ausência de checagem de `NULL`** no ponteiro de página (A.3 → A.4).
2. **Dois writes em `puVar2`** no caminho de erro: a variável é **reatribuída** entre eles. São dois slots globais distintos, não o mesmo.
3. **Sem `try/finally` visível:** se `FUN_100a3b62` puder sair por exceção/longjmp, `FUN_100a8c1a` não seria executado e o lock vazaria. **(inferência)**
4. O teste de bit usa `& 1` apenas — outros bits de flags do mesmo byte **não são verificados** aqui.

---

## 7. Pseudocódigo limpo

```c
/* ---------- Estruturas inferidas ---------- */

typedef struct {
    byte  flags;        /* +0x00 : bit0 = registro valido/em uso   (inferencia) */
    byte  pad[35];      /* +0x01 : nao inspecionado                */
} REGISTRO;             /* tamanho = 0x24 (36 bytes)               */

typedef struct {
    dword   cabecalho;  /* +0x00 : header da pagina (nao lido aqui) */
    REGISTRO registros[32];
} PAGINA;               /* tamanho = 4 + 32*36 = 0x484              */

/* ---------- Globais ---------- */
extern PAGINA **DAT_1016a4a0;   /* tabela de paginas: 1 ponteiro por pagina */
extern dword    DAT_1016a5a0;   /* limite superior exclusivo de indices     */

/* ---------- Funcao ---------- */

int FUN_100a3afd(uint indice, uint arg2, uint arg3)
{
    PAGINA *pagina;
    REGISTRO *reg;
    int resultado;

    /* --- Validacao: faixa + flag de validade (curto-circuito) --- */
    if (indice < DAT_1016a5a0) {

        pagina = DAT_1016a4a0[indice >> 5];        /* pagina = indice / 32   */
        reg    = &pagina->registros[indice & 31];  /* slot  = indice % 32   */

        if (reg->flags & 0x01) {

            FUN_100a8bbb(indice);                  /* lock / preparar acesso */
            resultado = FUN_100a3b62(indice, arg2, arg3);   /* operacao real */
            FUN_100a8c1a(indice);                  /* unlock / liberar       */

            return resultado;
        }
    }

    /* --- Caminho de falha --- */
    *FUN_1009dd1d() = 9;    /* codigo de erro (significado exato desconhecido) */
    *FUN_1009dd26() = 0;    /* slot de resultado/estado zerado                 */

    return -1;              /* 0xFFFFFFFF : sentinela de erro */
}
```

---

## 8. Resumo executivo

`FUN_100a3afd` é um **acessador seguro paginado**. Ele converte um índice linear em `(página = idx/32, slot = idx%32)`, resolve a página por um vetor de ponteiros em `DAT_1016a4a0`, e verifica o bit 0 das flags do registro de 36 bytes correspondente. Se o registro existir e estiver marcado como válido, ele **cerca a operação real (`FUN_100a3b62`) com um par lock/unlock** (`FUN_100a8bbb` / `FUN_100a8c1a`) e propaga o resultado. Caso contrário, grava o código de erro `9` e um zero em dois slots globais devolvidos por *stubs* minúsculos, e retorna `-1`.

> **Ressalva geral:** nomes, semântica dos campos e o significado do código de erro `9` são **inferências estruturais** derivadas do padrão de código, não de símbolos ou strings presentes no binário. Os offsets (`>>5`, `&0x1F`, `+4`, `*0x24`, `&1`) são **literais extraídos diretamente do descompilado** e, portanto, confiáveis.