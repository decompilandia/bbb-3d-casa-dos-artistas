# Relatório de Análise — `FUN_1001c4ad`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1001C4AD` |
| Convenção | `__thiscall` (`this` em ECX, `param_2` na pilha) |
| Nome provável | `Tree_FindNode` / `BST_FindAnchor` / `Map_GetParentNode` **(inferência)** |
| Categoria | Percorrência de Árvore Binária de Busca (ABB) |
| Chamadas externas | **Nenhuma** — função folha, apenas desreferência de ponteiros |
| Complexidade | O(h), onde h = altura da árvore |

A função **não chama nenhuma subroutine**: é um laço puro de comparação e salto de ponteiro, típico de rotina "quente" (hot path) de contêiner ordenado.

---

## 2. Assinatura reconstruída

```c
// this  : ECX  -> ponteiro para o objeto contêiner (árvore)
// chave : pilha -> chave de busca (inteiro sem sinal, lido de *(uint*)param_2)
No *Tree_FindNode(int this, uint chave);
```

> Observação: `param_2` é tratado como ponteiro (`*param_2`), ou seja, a chave é **endereçada**, não passada por valor. Isso sugere que `param_2` aponta para um registro/struct cujo primeiro campo (offset `+0`) é a chave. **(inferência)**

---

## 3. Estruturas e offsets

### 3.1 Objeto contêiner (`this`)

| Offset | Tipo | Descrição |
|---|---|---|
| `+0x00` | — | não usado nesta função |
| `+0x04` | `No*` | Ponteiro para o **nó-cabeçalho** (header) da árvore **(inferência)** |

> Em Ghidra, `param_1` está tipado como `int`, portanto `param_1 + 4` é aritmética **em bytes** → offset real `+0x04`.

### 3.2 Nó-cabeçalho (`pHeader`)

| Offset | Tipo | Descrição |
|---|---|---|
| `+0x00` | `No*` | não usado aqui (possivelmente "nó mais à esquerda") **(inferência)** |
| `+0x04` | `No*` | **Raiz** da árvore — lido como `puVar1[1]` **(inferência)** |
| `+0x08` | `No*` | não usado aqui (possivelmente "nó mais à direita") **(inferência)** |
| `+0x0C` | — | não usado aqui |

Layout idêntico ao `_Rb_tree_node_base` do libstdc++ (`_M_parent` em `+4` guardando a raiz), mas **sem indício de campo de cor/balanceamento** nesta função. **(inferência)**

### 3.3 Nó da árvore (`No`)

| Offset | Tipo | Acesso no código | Descrição |
|---|---|---|---|
| `+0x00` | `No*` | `*puVar2` | Filho **esquerdo** |
| `+0x04` | `No*` | *(não lido)* | Provável **pai** — não usado aqui **(inferência)** |
| `+0x08` | `No*` | `puVar2[2]` | Filho **direito** |
| `+0x0C` | `uint` | `puVar2[3]` | **Chave** do nó |

### 3.4 Globais

| Símbolo | Papel |
|---|---|
| `DAT_100FACDC` | **Sentinela "NIL"** — nó fictício que marca folha vazia / fim de caminho. Nunca é desreferenciado, apenas comparado por identidade. **(inferência)** |

---

## 4. Passo a passo

1. **Carrega o cabeçalho**: `puVar1 = *(this + 0x04)`.
2. **Inicializa o "âncora"**: `puVar1` (o cabeçalho) é o valor de retorno padrão.
3. **Teste de árvore vazia**: lê `raiz = puVar1[1]` (offset `+0x04` do cabeçalho). Se `raiz == DAT_100FACDC`, a árvore está vazia e a função **retorna o cabeçalho imediatamente**, sem entrar no laço.
4. **Entrada do laço** (`do/while`, executa no mínimo 1 vez): `puVar2 = raiz`.
5. **Comparação**: `if (chave < puVar2->chave)`:
   - **Verdadeira** → o caminho desce à **esquerda** (`puVar3 = puVar2[0]`) **e o nó atual é registrado como âncora** (`puVar1 = puVar2`).
   - **Falsa** → o caminho desce à **direita** (`puVar3 = puVar2[2]`); **a âncora não é atualizada**.
6. **Avanço**: `puVar2 = puVar3`.
7. **Condição de parada**: repete enquanto `puVar3 != DAT_100FACDC` (ou seja, para ao tocar a sentinela NIL).
8. **Retorno**: `puVar1` — o **último nó por onde o caminho desceu à esquerda**, ou o **cabeçalho** se tal nó não existiu.

---

## 5. Semântica do valor de retorno

O valor devolvido **não é** o nó que contém a chave. Ele é o **nó de ancoragem (pai) do ponto onde a chave se encaixaria pela subárvore esquerda**:

| Situação | Retorno |
|---|---|
| Árvore vazia | O cabeçalho (`*(this+4)`) |
| `chave` menor que **todas** as chaves do caminho | O nó mais à esquerda (mínimo) visitado |
| `chave` maior ou igual a tudo no caminho | O cabeçalho (`*(this+4)`) |
| Caso geral | O último nó `p` com `chave < p->chave` encontrado no caminho |

Isso equivale semanticamente a um **`lower_bound`/ponto-de-inserção** de `std::map`, e **não** a um `find` clássico (não há ramo de igualdade). **(inferência)**

> **Aviso ao reescrever/patch:** o retorno **nunca é `NULL`**. O chamador deve distinguir "árvore vazia / sem ancoragem" comparando o resultado com `*(this+4)`, e nunca desreferenciar `DAT_100FACDC`.

---

## 6. Pseudocódigo limpo

```c
/* -------------------------------------------------------------
 * Tree_FindNode — percorre a ABB e devolve o nó-âncora.
 * this   : ECX  -> contêiner/árvore
 * chave  : pilha -> ponteiro para a chave (uint em offset +0)
 * Retorna: nó-âncora (pai do ponto de inserção) ou o cabeçalho.
 * ------------------------------------------------------------- */
No *Tree_FindNode(int this, uint *chave)
{
    No *header = *(No **)((char *)this + 0x04);  /* cabeçalho da árvore   */
    No *anchor = header;                         /* retorno padrão        */
    No *no     = header->root;                   /* header->root @ +0x04  */

    if (no != NIL_SENTINEL)                      /* DAT_100FACDC          */
    {
        do
        {
            if (*chave < no->key)                /* no->key @ +0x0C       */
            {
                anchor = no;                     /* desce à esquerda      */
                no     = no->left;               /* no->left @ +0x00      */
            }
            else
            {
                no = no->right;                  /* no->right @ +0x08     */
            }
        } while (no != NIL_SENTINEL);
    }

    return anchor;
}
```

### Versão equivalente em C# / PSeInt (para documentação de engenharia reversa)

```
função TreeFindNode(arvore, chave):
    cabecalho <- arvore[+4]
    ancora    <- cabecalho
    no        <- cabecalho[+4]          // raiz

    se no <> NIL:
        repetir:
            se chave < no[+12]:          // chave do nó
                ancora <- no
                no     <- no[+0]         // filho esquerdo
            senão:
                no <- no[+8]             // filho direito
        até que no = NIL

    retornar ancora
```

---

## 7. Inferências registradas

- **(inferência)** `DAT_100FACDC` é um sentinela NIL global compartilhado, não um nó alocado dinamicamente.
- **(inferência)** O layout `{esq@0, pai@4, dir@8, chave@12}` foi deduzido exclusivamente pelos índices usados (`[0]`, `[2]`, `[3]`); o campo `+0x04` não é tocado nesta função e seu papel de "pai" é presumido por eliminação.
- **(inferência)** `header->root` em `+0x04` segue o padrão do libstdc++ `_Rb_tree`; não há evidência de balanceamento (vermelho-preto) nesta rotina — pode ser uma ABB simples ou um `std::map` cujo balanceamento só aparece em `insert`/`erase`.
- **(inferência)** A comparação é **sem sinal** (`uint`), logo chaves são inteiros não-negativos; não há tratamento de `<=`, portanto chaves **duplicadas** iriam para a subárvore direita.
- **(inferência)** Ausência de verificação de igualdade ⇒ a função serve a **inserção** ou a **consulta com revalidação pelo chamador** (`if (no && no->key == chave)`), e não a busca direta.
- **(inferência)** Nome funcional sugerido: `Tree_FindAnchor` / `Map_LowerBoundNode`.