# Relatório de tradução — `FUN_100a2bb0`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x100A2BB0` |
| Nome atual (Ghidra) | `FUN_100a2bb0` |
| Nome provável (inferência) | `b3d_StubCmd8` — *stub/wrapper de comando Blitz3D com 8 argumentos* |
| Alternativas de nome (inferência) | `b3d_InvokeWithParamBlock`, `Blitz3D_CmdThunk_8Arg` |
| Convenção | `__fastcall` (x86-32) |
| Retorno | `float10` (valor x87 de 80 bits) — ver §6 |
| Natureza | **Thunk / encapsulador**: não contém lógica própria, apenas monta um bloco de parâmetros na pilha e repassa a um despachante genérico |

> **Observação geral:** esta função não implementa comportamento de jogo. Ela é infraestrutura de runtime do Blitz3D (BBB3D): converte a lista de argumentos recebida na pilha em uma **estrutura de parâmetros** e a entrega a `FUN_100A87D5`, que é o verdadeiro executor.

---

## 2. Parâmetros

A anotação `__fastcall` em x86-32 normalmente implica `ECX`/`EDX` para os dois primeiros. Como o código toma o endereço de `param_3` (`&param_3`), **a partir de `param_3` os argumentos estão certamente na pilha do chamador**.

| # | Nome Ghidra | Tipo Ghidra | Localização provável | Uso na função | Papel provável (inferência) |
|---|---|---|---|---|---|
| 1 | `param_1` | `undefined4` | `ECX` (ou `[esp+4]`) | **não usado** | `this` / handle / ID de comando descartado aqui (inferência) |
| 2 | `param_2` | `undefined4` | `EDX` (ou `[esp+8]`) | 1º arg de `FUN_100A87D5` | **Contexto**: ponteiro de objeto, tabela de comandos ou ID do comando |
| 3 | `param_3` | `undefined2` | `[esp+...]` (1º arg de pilha) | só tem o endereço tomado (`&param_3`) | Primeiro elemento da lista de argumentos original |
| 4 | `param_4` | `undefined4` | pilha | **não usado** | Argumento intermediário, lido pelo callee via `&param_3` |
| 5 | `param_5` | `undefined4` | pilha | copiado p/ bloco `+0x08` | Argumento 5 |
| 6 | `param_6` | `undefined4` | pilha | copiado p/ bloco `+0x0C` | Argumento 6 |
| 7 | `param_7` | `undefined4` | pilha | copiado p/ bloco `+0x10` | Argumento 7 |
| 8 | `param_8` | `undefined4` | pilha | copiado p/ bloco `+0x14` | Argumento 8 |

**Notas sobre tipos**
- `param_3` aparece como `undefined2` (16 bits). Isso é quase certamente **artefato de propagação de tipos** do Ghidra: o slot real ocupa 4 bytes na pilha, e o tipo foi "vazado" a partir do uso feito pelo callee. Não inventar sem ver o assembly.
- `param_1` e `param_4` são **mortes nesta função**. Isso não significa que sejam irrelevantes: `&param_3` expõe ao callee todo o trecho `param_3 … param_8` da pilha do chamador.

---

## 3. Estrutura do frame (offsets)

O Ghidra nomeou as variáveis pelo offset de pilha (`local_24` ⇒ `-0x24`). Relativizando ao início do bloco passado à chamada (`local_24`):

| Offset (rel. ao bloco) | Nome Ghidra | Offset Ghidra | Tam. | Conteúdo |
|---|---|---|---|---|
| `+0x00` | `local_24` | `-0x24` | 8 | **Não escrito nesta função.** Buffer/slot de saída ou campos preenchidos pelo callee (inferência) |
| `+0x08` | `uStack_1c` | `-0x1C` | 4 | ← `param_5` |
| `+0x0C` | `uStack_18` | `-0x18` | 4 | ← `param_6` |
| `+0x10` | `local_14` | `-0x14` | 4 | ← `param_7` |
| `+0x14` | `local_10` | `-0x10` | 4 | ← `param_8` |
| `+0x18` | `dStack_c` | `-0x0C` | 8 | *Spill* de `ST(0)` como `double` (ver §6) |

Tamanho total do frame: `0x24` bytes nomeados (provavelmente `sub esp, 0x28` com alinhamento — **inferência**).

### Estrutura implícita (inferência)

```c
struct TParamBlock {          /* 0x18 bytes úteis */
    /* +0x00 */ char    nao_inicializado[8];  /* 2 dwords ou 1 qword — preenchidos pelo callee */
    /* +0x08 */ int     arg5;
    /* +0x0C */ int     arg6;
    /* +0x10 */ int     arg7;
    /* +0x14 */ int     arg8;
};
```

---

## 4. Passo a passo

1. **Prólogo** — aloca o frame local (`sub esp, …`); os slots descritos em §3 ficam visíveis.
2. `local_14 = param_7` — grava o 7º argumento em `bloco+0x10`.
3. `local_10 = param_8` — grava o 8º argumento em `bloco+0x14`.
4. `dStack_c = (double)in_ST0` — **`FSTP QWORD [esp+0x18]`**: salva o topo da pilha x87 (`ST(0)`) em um slot de 8 bytes, para protegê-lo do callee (que pode usar a FPU). *(inferência sobre a instrução exata)*
5. `uStack_1c = param_5` — grava o 5º argumento em `bloco+0x08`.
6. `uStack_18 = param_6` — grava o 6º argumento em `bloco+0x0C`.
7. `FUN_100A87D5(param_2, local_24, &param_3)` — chama o despachante genérico com:
   - **arg1** = `param_2` → contexto/objeto/ID;
   - **arg2** = `&bloco` → ponteiro para a estrutura de parâmetros montada;
   - **arg3** = `&param_3` → ponteiro para a **lista original de argumentos na pilha do chamador**, permitindo ao callee percorrer `param_3 … param_8`.
8. **Epílogo** — restaura `ST(0)` a partir de `dStack_c` (`FLD QWORD [esp+0x18]`) e retorna. O Ghidra fundiu o par *salvar/restaurar* em `return (float10)dStack_c`.

> A ordem das gravações (7, 8 → FPU → 5, 6) pode ser reordenada pelo descompilador; a ordem real deve ser confirmada no assembly.

---

## 5. Globais, estruturas e referências

- **Nenhuma variável global** é lida ou escrita diretamente nesta função.
- **Nenhuma** tabela, string ou constante é referenciada.
- A única "estrutura" é o **frame local** (§3), usado como bloco de parâmetros.
- O único estado externo tocado é o **registrador x87 `ST(0)`**.

---

## 6. O valor `float10` / `in_ST0` (ponto crítico)

`float10` no Ghidra = 80 bits = registrador x87. O padrão observado é:

```
FSTP QWORD [esp+0x18]   ; antes da chamada  →  dStack_c = (double)in_ST0
... call ...
FLD  QWORD [esp+0x18]   ; depois da chamada →  return (float10)dStack_c
```

Interpretações possíveis:

1. **(mais provável, inferência)** A função é **transparente** em relação à FPU: ela apenas preserva `ST(0)` através da chamada a `FUN_100A87D5` e o devolve inalterado. O "retorno `float10`" é, na prática, um artefato — não há valor novo sendo produzido.
2. **(alternativa, inferência)** A função realmente devolve um valor de ponto flutuante, e esse valor é o que estava em `ST(0)` na entrada (ou seja, o chamador já calculou o resultado e este é um *trampoline* de cauda mal modelado).

Em ambos os casos: **não há aritmética aqui**. Tratar o retorno como "pass-through do `ST(0)`".

---

## 7. Chamadas importantes

| Endereço | Papel | Assinatura inferida |
|---|---|---|
| `FUN_100A87D5` | **Despachante/invocador genérico** do runtime Blitz3D (inferência). Recebe o contexto, o bloco de parâmetros e a lista bruta de argumentos. É onde está a lógica real. | `void FUN_100A87D5(void *ctx, TParamBlock *bloco, void *args_originais)` |

`FUN_100A87D5` é a função a ser analisada em seguida para descobrir **qual comando/ação** este stub representa — o valor de `param_2` provavelmente a identifica.

---

## 8. Pseudocódigo limpo

```c
/*
 * b3d_StubCmd8  (antes: FUN_100A2BB0)
 *
 * Thunk de comando do runtime Blitz3D (inferência).
 * Monta um bloco de 0x18 bytes com os argumentos 5..8 e repassa,
 * junto com o contexto (param_2) e a lista original de argumentos,
 * ao despachante generico FUN_100A87D5.
 * Preserva ST(0) da FPU atraves da chamada.
 */

typedef struct {
    char  nao_inicializado[8];   /* +0x00 : preenchido pelo callee (inferencia) */
    int   arg5;                  /* +0x08 */
    int   arg6;                  /* +0x0C */
    int   arg7;                  /* +0x10 */
    int   arg8;                  /* +0x14 */
} TParamBlock;                   /* tamanho util: 0x18 */

float10 b3d_StubCmd8(uint ctx,            /* param_2 : contexto / ID (inferencia) */
                     uint a3,             /* param_3 : 1o arg da pilha            */
                     uint a4,             /* param_4 : nao usado aqui             */
                     uint a5, uint a6,
                     uint a7, uint a8)
{
    TParamBlock bloco;            /* em [esp+0x00 .. +0x17] */
    double      st0_salvo;        /* em [esp+0x18]          */

    /* 1) preserva o topo da pilha x87 (FSTP QWORD) */
    st0_salvo = (double)ST0;

    /* 2) monta o bloco de parametros */
    bloco.arg5 = a5;
    bloco.arg6 = a6;
    bloco.arg7 = a7;
    bloco.arg8 = a8;
    /* bloco.nao_inicializado (8 bytes) permanece intocado */

    /* 3) repassa ao despachante generico */
    FUN_100A87D5(ctx, &bloco, &a3);

    /* 4) restaura ST(0) (FLD QWORD) e devolve o mesmo valor */
    return (float10)st0_salvo;
}
```

---

## 9. Inferências e incertezas (resumo)

| Item | Status |
|---|---|
| Nome `b3d_StubCmd8` | **inferência** — puramente descritivo |
| `param_2` = contexto/ID de comando | **inferência** |
| `param_1` descartado | fato do código; o *motivo* é inferência |
| `param_3..param_8` na pilha | **inferência** forte (decorre de `&param_3`) |
| `param_1`/`param_2` em `ECX`/`EDX` | **incerto** — depende da convenção real detectada pelo Ghidra |
| `param_3` como `undefined2` | provável artefato de tipagem; slot real = 4 bytes |
| Os 8 bytes em `+0x00` do bloco | **desconhecido** — não escritos aqui; podem ser saída, padding ou campos do callee |
| Instruções exatas (`FST