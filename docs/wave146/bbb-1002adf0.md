# Relatório de análise — `FUN_1002adf0`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1002ADF0` |
| Símbolo atual | `FUN_1002adf0` (sem nome — binário sem símbolos) |
| Convenção | `__fastcall` (x86 32‑bit): primeiro argumento em `ECX` |
| Retorno | `void` — o efeito colateral é **reescrever o ponteiro apontado por `param_1`** |
| Tipo de função | **Folha (leaf)**: não emite nenhuma chamada de função; é 100 % manipulação de ponteiros |

**Nome provável (inferência):** `Lista_AvancarCursor` / `TLista_ReposicionarCursor` — rotina auxiliar de percorrerimento/realinhamento de cursor em lista encadeada duplamente ligada.
> ⚠️ *(inferência)* — o nome é deduzido exclusivamente do padrão estrutural (sentinela global + laços de encadeamento + escrita no cursor). Não há string, símbolo ou chamador visível no snippet que confirme a semântica de domínio (Blitz3D/BBB3D).

---

## 2. Assinatura provável

```c
/* A tipagem do descompilador está imprecisa: param_1 é tratado como int*
   mas é dereferenciado, logo é na verdade int** (ponteiro para ponteiro). */
void FUN_1002adf0(int **ppCursor);
```

| Parâmetro | Tipo real | Papel |
|---|---|---|
| `param_1` | `int **` | **Out‑parameter / cursor**: endereço de um campo que guarda o ponteiro do nó corrente. A função o **sobrescreve**. |

Não há segundo parâmetro visível (nem `EDX`), o que reforça a leitura de "método de lista/cursor" em vez de "operação binária sobre dois nós". *(inferência)*

---

## 3. Global e estruturas / offsets

### 3.1 Global

| Símbolo | Papel observado |
|---|---|
| `DAT_100faf1c` | **Sentinela / cabeçalho de lista global.** Usado como valor‑sentinela de "fim de cadeia" (ramo B) e como marcador de "vazio/ausente" (ramo A). Nunca é desreferenciado para escrita — só comparado. *(inferência)* |

Em Blitz3D é comum que o `TList` possua um nó‑cabeça sentinelado; `DAT_100faf1c` tem exatamente o perfil desse nó‑cabeça (comparado, nunca modificado, único na função). *(inferência)*

### 3.2 Layout do nó (inferido a partir dos usos)

| Offset | Como é usado no código | Interpretação |
|---|---|---|
| `+0` | `piVar1 = *piVar2;` — percorrido repetidamente até encontrar a sentinela | Ligação **encadeada principal** (`next` ou `prev`) *(inferência)* |
| `+4` | `piVar2 = *(int**)(*param_1 + 4);` e `piVar2 = piVar2[1];` — percorrido no ramo A | Ligação **secundária** (a outra direção, ou cadeia irmã) *(inferência)* |
| `+8` | `piVar1 = *(int**)(*param_1 + 8);` e `piVar2[2]` — lido e **comparado** com o cursor | Ponto de **entrada de uma sub‑cadeia** ou ponteiro de **retorno/donO** *(inferência)* |

> ⚠️ Os nomes `next`/`prev`/`child` **não** podem ser confirmados só com este trecho. O que é certo é apenas: existem três campos de ponteiro (`+0`, `+4`, `+8`), dois deles são percorridos em laços e o terceiro é usado como âncora/comparação.

---

## 4. Passo a passo

### 4.1 Pré‑comum

```
1. no = *param_1                       ; lê o cursor atual
2. p  = no->campo_08                   ; lê