# Relatório de Análise — `FUN_100b34cf`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x100B34CF` |
| Assinatura Ghidra | `undefined4 __thiscall FUN_100b34cf(int param_1, char *param_2)` |
| Convenção | `__thiscall` (`param_1` = `this` em ECX, `param_2` na pilha) |
| Nome provável | `Lista_ProcurarPorNome` / `Colecao_FindByName` (inferência) |
| Alternativas | `BuscarPorNome`, `TLista_Find`, `FindByName` (inferência) |

**Natureza:** rotina de **busca linear em lista encadeada circular**, comparando o *nome* de cada elemento com uma string de entrada e devolvendo o ponteiro para o **elemento** (não para o nó) quando encontrado, ou `NULL` caso contrário.

---

## 2. Parâmetros e retorno

| Parâmetro | Tipo real provável | Descrição |
|---|---|---|
| `param_1` | `void* this` | Objeto contêiner/dono da lista. Em `+0x04` guarda o ponteiro para a **cabeça/sentinela** da lista. |
| `param_2` | `const char*` | Nome a ser procurado (comparação exata, sensível a maiúsculas/minúsculas). |
| Retorno | `void*` | Ponteiro para os **dados** do nó encontrado (`nó+0x10`), ou `0` se a lista foi percorrida sem sucesso. |

---

## 3. Estruturas e offsets observados

### 3.1 Contêiner (`param_1`)
| Offset | Tipo | Descrição |
|---|---|---|
| `0x00` | — | Não acessado nesta função (possivelmente vtable ou contador — inferência) |
| `0x04` | `TLista*` | Ponteiro para a **cabeça sentinela** da lista circular (inferência) |

### 3.2 Nó da lista (`piVar2`)
| Offset | Tipo | Descrição |
|---|---|---|
| `0x00` | `TNo*` | `next` — próximo nó (confirmado pelo laço) |
| `0x04` | `TNo*` | `prev` — anterior (inferência; não lido aqui) |
| `0x10` | `void*` | **Dados/payload** do nó — é o que a função retorna |

> Layout típico de `TList` do Blitz3D (nó circular com sentinela), porém com payload em `0x10` em vez de `0x08` — indica nó estendido ou wrapper (inferência).

### 3.3 Objeto armazenado nos dados (`piVar2[4]`)
| Offset | Tipo | Descrição |
|---|---|---|
| `0x08` | `void**` | Ponteiro para **vtable** (tabela de ponteiros de função) |
| `0x14` | `char*` | **Nome em cache**. Se `NULL`, é recalculado via chamada virtual |

---

## 4. Passo a passo

1. **Carrega a cabeça da lista:** `piVar1 = *(param_1 + 0x04)`.
2. **Posiciona no primeiro elemento real:** `piVar2 = *piVar1` (ou seja, `cabeca->next`).
3. **Entrada do laço:**
   - **a.** Se `piVar2 == piVar1` → voltou à sentinela, lista vazia/percorrida → **retorna `0`**.
   - **b.** Lê o payload: `obj = piVar2[4]` (offset `0x10` do nó).
   - **c.** Lê o nome em cache: `s = *(char**)(obj + 0x14)`.
   - **d.** Se `s == NULL`, resolve o nome dinamicamente:
     - `vtable = *(void**)(obj + 0x08)`
     - `fn = *(void**)vtable` (slot **índice 0**)
     - `s = fn()` — método virtual que **retorna `char*`** (nome). *(Argumentos não visíveis no descompilador; provavelmente `this = obj` em ECX/EAX — inferência.)*
   - **e.** `iVar3 = strcmp(s, param_2)`.
   - **f.** Se `iVar3 == 0` → **sai do laço** e retorna `obj`.
   - **g.** Caso contrário chama `FUN_100b3c5f()` (avanço do iterador — inferência) e **recarrega** `piVar1 = *(param_1 + 0x04)`.
4. **Saída:** `return piVar2[4]` — devolve o payload do nó correspondente.

---

## 5. Chamadas importantes

| Alvo | Papel | Observações |
|---|---|---|
| `_strcmp` | Comparação de nomes | Comparação **exata e case-sensitive**; retorna 0 em igualdade |
| `vtable[0]` via `obj+0x08` | Getter de nome virtual | Só é invocado quando o cache em `+0x14` é `NULL`; resultado **não** é gravado de volta no cache |
| `FUN_100b3c5f` | Avanço do iterador / próximo nó (inferência) | Ver §6 |

---

## 6. Pontos dúbios e ressalvas

- **`FUN_100b3c5f()` (inferência):** o valor de retorno **não é atribuído** a `piVar2` no descompilador, o que é anômalo para um "next". Hipóteses:
  1. É um helper `Lista_Proximo(no)` e o descompilador perdeu a atribuição (artefato comum quando a função é externa/não resolvida);
  2. Ele atualiza um **iterador global** e `piVar2` é re-lido em código não capturado;
  3. É uma rotina colateral (ex.: liberação/commit) e o avanço ocorre internamente.
  
  Sem o assembly em `0x100B3C5F` não é possível confirmar. **Não inventei nome nem offset.**
- **Recarga de `piVar1` após a chamada:** indica que `FUN_100b3c5f` **pode alterar a cabeça da lista** (remoção preguiçosa, rehash, realocação) — ou é redundância defensiva do compilador Blitz3D (inferência).
- **Ausência de verificação de `NULL`:** o retorno do método virtual não é checado antes do `strcmp`; se o getter devolver `NULL`, há risco de estouro (observação de robustez).
- **Ausência de verificação de `obj`:** o payload em `nó+0x10` também não é validado.
- **Retorno é o payload, não o nó:** quem chama recebe o objeto, não o `TList*` — importante para não tratar o resultado como nó removível diretamente.

---

## 7. Pseudocódigo limpo

```c
/*
 * this  = param_1  (ECX)  -> contêiner dono da lista
 * nome  = param_2         -> string procurada (comparação exata)
 *
 * Retorna o ponteiro para os DADOS do nó encontrado, ou NULL.
 */
void *Lista_ProcurarPorNome(void *this, const char *nome)
{
    TNo *cabeca;   /* sentinela da lista circular */
    TNo *no;
    void *obj;
    char *s;

    cabeca = *(TNo **)((char *)this + 0x04);   /* cabeça/sentinela */
    no     = *(TNo **)((char *)cabeca + 0x00); /* cabeca->next     */

    while (no != cabeca) {

        obj = *(void **)((char *)no + 0x10);   /* payload do nó    */

        s = *(char **)((char *)obj + 0x14);    /* nome em cache    */
        if (s == NULL) {
            /* vtable em obj+0x08, slot 0 -> getter de nome */
            s = ((char *(*)(void *))
                 *(void **)*(void **)((char *)obj + 0x08))(obj);
        }

        if (strcmp(s, nome) == 0)
            return obj;                        /* achou */

        Lista_Proximo(no);                     /* FUN_100b3c5f (inferência) */
        cabeca = *(TNo **)((char *)this + 0x04); /* recarrega: lista pode ter mudado */
    }

    return NULL;                               /* não encontrado */
}
```

### Versão "BlitzBasic" equivalente (inferência)

```basic
Function Objecto.PorNome(lista, nome$)
    For o.Objecto In lista
        If o$Nome() = nome Return o
    Next
    Return Null
End Function
```