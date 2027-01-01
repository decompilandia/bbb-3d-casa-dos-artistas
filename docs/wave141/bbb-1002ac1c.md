# Relatório de Análise — `FUN_1002ac1c`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1002AC1C` |
| Nome atual (Ghidra) | `FUN_1002ac1c` |
| Nome provável | `ArvoreProximoNo` / `ArvoreSucessorEmOrdem` **(inferência)** |
| Alternativas plausíveis | `NoProximo`, `IteradorAvancar`, `ArvoreAnterior` **(inferência)** |
| Convenção | `__fastcall` (32 bits) — argumento único provavelmente em `ECX` **(inferência)** |
| Chamadas de função | **Nenhuma.** Rotina 100% feita de acessos a ponteiros e comparações |
| Efeito colateral | Escreve em `*param_1` (modificação in-place de um cursor) |

A função **não chama nada**: é um utilitário interno de percorrer uma estrutura encadeada/arborescente. Isso é típico de código de container gerado/otimizado pelo runtime do Blitz3D.

---

## 2. Assinatura

```c
void FUN_1002ac1c(int **param_1);
```

* `param_1` — **ponteiro para ponteiro** para um nó (`Nó **`). Não é o nó em si: a função **atualiza o cursor** do chamador.
* Não há valor de retorno; o resultado sai pela memória apontada por `param_1`.

Isso indica que `param_1` aponta para um campo dentro de outra estrutura (handle de iterador, campo de um `TLista`/`TArvore`, variável local do chamador, etc.) **(inferência)**.

---

## 3. Estruturas e offsets

### 3.1 O "nó" (layout inferido)

| Offset | Uso inferido | Evidência |
|---|---|---|
| `+0x0` | **Filho A** (esquerda *ou* direita) | Percorrido em laço de descida até atingir o sentinela |
| `+0x4` | **Pai** | Percorrido em laço de subida; testado como "continuação" do laço |
| `+0x8` | **Filho B** (o irmão oposto de `+0x0`) | Testado contra o sentinela; é o ponto de partida da descida |

> **Atenção (inferência):** os papéis de `+0x0` e `+0x8` são **simétricos**. Se `+0x8` = filho direito, a função calcula o **sucessor em ordem**; se `+0x8` = filho esquerdo, calcula o **antecessor em ordem**. O código é idêntico nos dois casos — só a convenção de campo muda. A leitura "sucessor em ordem" foi adotada como padrão por ser a variante mais comum em runtimes de jogo.

### 3.2 Global `DAT_100FAEFC`

* **Nó sentinela / "NULL" enviado** **(inferência forte)**.
* É comparado contra campos de filho (`+0x0` e `+0x8`) para terminar descidas.
* Usar um nó sentinela em vez de `NULL` elimina testes de nulidade em cada passo — padrão clássico de árvores encadeadas com cabeçalho.
* Muito provavelmente é o **cabeçalho/sentinel da árvore** (o "pai" do nó raiz), de modo que `p->pai` do raiz já devolve o sentinela e encerra a subida.

---

## 4. Passo a passo

### Entrada
```
no = *param_1                 // nó corrente do cursor
b  = no[+0x8]                 // filho B
```

### Caso 1 — `b == DAT_100FAEFC` (nó **não tem** filho B)

É o caso em que não há subárvore à direita/esquerda para descer; é preciso **subir** pela cadeia de pais.

1. `p = no[+0x4]` (pai do nó corrente).
2. Laço: **enquanto** `no == p[+0x8]` (ou seja, o nó corrente é **filho B** do pai):
   * `no = p` (sobe um nível);
   * `p  = p[+0x4]` (sobe mais um).
3. Fim do laço ⇒ o nó corrente é **filho A** de `p` (ou `p` é o sentinela, isto é, chegou ao topo).
4. Guarda: **se** `no[+0x8] == p` ⇒ `return` sem alterar `*param_1`.
   * Interpretação: caso-limite em que não existe próximo elemento (nó raiz sem filho B / cadeia esgotada); o cursor é deixado intacto para o chamador tratar. **(inferência)**
5. Caso contrário: `*param_1 = p` — o cursor passa a ser o ancestral encontrado.

### Caso 2 — `b != DAT_100FAEFC` (nó **tem** filho B)

Existe subárvore; o próximo elemento é a **extremidade** dessa subárvore.

1. `q = b`.
2. Laço `do/while`:
   * `r = q`;
   * `q = q[+0x0]` (desce pelo filho A);
   * continua **enquanto** `r[+0x0] != DAT_100FAEFC`.
3. Ao sair, `r` é o nó **mais profundo pelo lado A** (não tem filho A).
4. `*param_1 = r`.

> Observação: o `do/while` é equivalente a `while (q[+0x0] != SENTINEL) q = q[+0x0];` — o laço sempre executa ao menos uma vez, mas o resultado é o mesmo.

---

## 5. Globais / dependências

| Símbolo | Tipo | Papel |
|---|---|---|
| `DAT_100FAEFC` | `int*` (nó) | Sentinela "fim/nulo" da árvore **(inferência)** |

Nenhuma outra global é tocada. Nenhuma função externa é chamada.

---

## 6. Pseudocódigo limpo

```c
/* Layout do nó (inferido):
 *   +0x0 : filhoA   (esquerda, se a rotina for "sucessor")
 *   +0x4 : pai
 *   +0x8 : filhoB   (direita,  se a rotina for "sucessor")
 * Nulo representado pelo nó sentinela DAT_100FAEFC.
 */

void ArvoreProximoNo(No **cursor)          // (inferência de nome)
{
    No no = *cursor;
    No b  = no->filhoB;                    // offset 0x08

    if (b == SENTINELA) {
        /* ---- sem subárvore B: sobe até achar um ancestral do lado A ---- */
        No p = no->pai;                    // offset 0x04

        while (no == p->filhoB) {          // nó corrente é filho B de p?
            no = p;                        //   sobe
            p  = p->pai;                   //   sobe mais um
        }

        if (no->filhoB == p)               // caso-limite: sem próximo elemento
            return;                        //   cursor inalterado

        *cursor = p;
    }
    else {
        /* ---- com subárvore B: desce até a extremidade A ---- */
        No q = b;

        while (q->filhoA != SENTINELA)     // offset 0x00
            q = q->filhoA;

        *cursor = q;
    }
}
```

### Versão equivalente, comentada como algoritmo clássico

```c
/* Sucessor em ordem de uma BST com ponteiro para pai e sentinela-nulo:
 *
 *   se (no->direita)  ->  mínimo da subárvore direita
 *   senão             ->  mais alto ancestral A cujo lado direito contenha 'no'
 */
```

---

## 7. Incertezas e ressalvas

1. **Papéis de `+0x0` e `+0x8` são trocáveis.** Sem ver os demais usuários da estrutura (inserção, rotação, busca), não é possível cravar se a rotina é *sucessor* ou *antecessor* em ordem. **(inferência)**
2. **A guarda `if (no[+0x8] == p) return;` é atípica.** Numa BST bem-formada, ao sair do laço `no` é filho **A** de `p`, logo `no->filhoB == p` seria impossível. As leituras plausíveis:
   * proteção contra o caso "chegou ao sentinela/raiz e não há próximo"; ou
   * a estrutura **não** é uma BST pura (p.ex. árvore com threads, ou campo `+0x4` não sendo pai). **(inferência)**
3. **