# Relatório de Análise — `FUN_1008ccc1`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1008CCC1` |
| Nome atual (Ghidra) | `FUN_1008ccc1` |
| Nome provável | `CriarObjeto` / `ConstrutorObjeto` **(inferência)** |
| Convenção | `__thiscall`/`__fastcall` implícito (objeto retornado em `ECX`) com frame `EBP` **(inferência)** |
| Retorno | Ponteiro para o objeto/registro criado (em `ECX`) |
| Presença de SEH | Sim — há restauração de `ExceptionList` ao final (bloco `__try/__finally`) |

> **Nota sobre a assinatura:** o Ghidra declarou `void`, mas a função lê `[EBP+8]`, que no prologue padrão (`push ebp; mov ebp,esp; sub esp,N`) corresponde ao **primeiro argumento da pilha**. Portanto a função **não é** sem parâmetros.

---

## 2. Parâmetros

| Offset | Tipo lido | Nome sugerido | Observação |
|---|---|---|---|
| `[EBP+08]` | `undefined1 *` | `pOrigem` | Ponteiro para 1 byte / caractere. Usado duas vezes: copiado para o objeto e repassado a `FUN_10001e54`. **(inferência)** |

---

## 3. Passo a passo

1. **`FUN_10099a6c()`** — chamada sem argumentos visíveis; o resultado volta em `ECX` (`extraout_ECX`). Provavelmente **aloca ou obtém o objeto/registro** que será construído. **(inferência)**
2. **`[EBP-0x14] = ECX`** — grava o ponteiro do objeto no primeiro campo de uma estrutura local de 2 palavras (offsets `-0x14` e `-0x10`).
3. **`[EBP-0x10] = &DAT_1012aca8`** — grava o endereço de um dado global no segundo campo da mesma estrutura local.
4. **`FUN_1009b5b7(&[EBP-0x14])`** — passa o endereço da estrutura local `{objeto, &DAT_1012aca8}`. Provável **inicialização / registro / vinculação** do objeto ao descritor global. **(inferência)**
5. **`[EBP-0x04] = 0`** — zera um local adjacente (possivelmente saída de função, contador ou flag). **(inferência)**
6. **`pOrigem = [EBP+08]`** — carrega o argumento.
7. **`obj[0x03] = *pOrigem`** — copia **1 byte** do argumento para o offset `3` do objeto. Os bytes `0..2` formam um cabeçalho de 3 bytes antes do primeiro dado. **(inferência)**
8. **`FUN_10001fd0(0)`** — chamada com argumento imediato `0`. Natureza incerta: limpeza, liberação, reset de estado ou "modo". **(inferência)**
9. **`FUN_10001e54(pOrigem, 0, DAT_10100440)`** — repassa o argumento original, `0` e um ponteiro global. Assinatura de 3 argumentos; o terceiro sugere **descritor de tipo / vtable / tabela de conversão**. **(inferência)**
10. **`ExceptionList = [EBP-0x0C]`** — restaura a lista de exceções SEH salva no frame: encerra o bloco protegido `__try/__finally`.
11. **`*obj = &PTR_FUN_10100E18`** — grava o ponteiro de **vtable** (tabela de pontuadores de função) em offset `0` do objeto. O fato de ser feito **depois** das chamadas indica padrão "constrói primeiro, publica a vtable por último". **(inferência)**
12. **Retorna `obj`** (em `ECX`).

---

## 4. Globais e estruturas

### 4.1 Globais referenciados

| Símbolo | Uso | Leitura provável |
|---|---|---|
| `DAT_1012ACA8` | Gravado em `[EBP-0x10]` e passado a `FUN_1009B5B7` | Dado/descritor global (tipado como `undefined1*` pelo Ghidra → pode ser string ou registro pequeno). **(inferência)** |
| `DAT_10100440` | 3º argumento de `FUN_10001E54` | Ponteiro global — descritor de tipo, vtable auxiliar ou tabela. **(inferência)** |
| `PTR_FUN_10100E18` | Gravado em `obj[0x00]` | **Vtable** — tabela de ponteiros de função do objeto. **(inferência)** |

### 4.2 Frame local (`EBP`)

| Offset | Tamanho | Conteúdo |
|---|---|---|
| `-0x14` | 4 | Ponteiro do objeto (campo A da estrutura passada a `FUN_1009B5B7`) |
| `-0x10` | 4 | `&DAT_1012ACA8` (campo B da mesma estrutura) |
| `-0x0C` | 4 | `ExceptionList` (elo SEH) |
| `-0x04` | 4 | Local zerado (`0`) |
| `+0x08` | 4 | **Argumento 1** (`pOrigem`) |

### 4.3 Estrutura do objeto criado (inferida)

| Offset | Tamanho | Conteúdo |
|---|---|---|
| `0x00` | 4 | Vtable (`&PTR_FUN_10100E18`) |
| `0x01..0x02` | 2 | Cabeçalho/padding — não escrito nesta função |
| `0x03` | 1 | Byte copiado de `*pOrigem` |

---

## 5. Chamadas importantes

| Alvo | Argumentos | Papel provável |
|---|---|---|
| `FUN_10099A6C` | — | Alocador / fábrica do objeto (retorna em `ECX`) **(inferência)** |
| `FUN_1009B5B7` | `&{obj, &DAT_1012ACA8}` | Inicialização, registro ou vinculação a descritor global **(inferência)** |
| `FUN_10001FD0` | `0` | Limpeza / reset / liberação de estado **(inferência)** |
| `FUN_10001E54` | `pOrigem, 0, DAT_10100440` | Operação sobre o dado de origem com descritor de tipo **(inferência)** |

---

## 6. Ressalvas de descompilação

- **`extraout_ECX`** é um artefato do Ghidra: o ponteiro do objeto é mantido vivo através das chamadas `FUN_1009B5B7`, `FUN_10001FD0` e `FUN_10001E54`. Na prática ele deve estar salvo em registrador callee-saved (`EBX`/`ESI`/`EDI`) ou em slot de pilha — o descompilador não recuperou isso.
- Os offsets `0x01` e `0x02` do objeto **não são escritos** nesta função; podem ser inicializados dentro de `FUN_10099A6C` ou `FUN_1009B5B7`.
- Não há offsets inventados: todos os listados acima constam literalmente do código-fonte descompilado.

---

## 7. Pseudocódigo limpo

```c
/* Estrutura local usada como par de saída/entrada */
typedef struct {
    void *pObjeto;        /* [EBP-0x14] */
    void *pDescritor;     /* [EBP-0x10] -> &DAT_1012ACA8 */
} TParRegistro;

/* Objeto criado (layout inferido) */
typedef struct {
    void *vtable;         /* +0x00 : &PTR_FUN_10100E18 */
    byte  cabecalho[2];   /* +0x01 : não tocado aqui   */
    byte  dado;           /* +0x03 : 1o byte de pOrigem */
} TObjeto;

/* Assinatura inferida: recebe ao menos 1 argumento em [EBP+08] */
TObjeto *CriarObjeto(byte *pOrigem)
{
    TObjeto *obj;
    TParRegistro par;
    DWORD zero;

    /* 1. Aloca/obtém o objeto (resultado em ECX) */
    obj = FUN_10099A6C();

    /* 2-4. Monta o par {obj, &DAT_1012ACA8} e o processa */
    par.pObjeto    = obj;
    par.pDescritor = &DAT_1012ACA8;
    FUN_1009B5B7(&par);

    /* 5. Zera local auxiliar */
    zero = 0;

    /* 7. Copia 1 byte do argumento para o campo +0x03 */
    obj->dado = *pOrigem;

    /* 8-9. Etapas auxiliares */
    FUN_10001FD0(0);
    FUN_10001E54(pOrigem, 0, DAT_10100440);

    /* 10. Fim do bloco SEH (__finally): restaura ExceptionList */
    /* ExceptionList = par.ExceptionList;  (elo salvo em [EBP-0x0C]) */

    /* 11. Publica a vtable por último */
    obj->vtable = &PTR_FUN_10100E18;

    /* 12. Retorna o objeto */
    return obj;
}
```