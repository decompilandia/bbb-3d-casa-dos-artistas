# Relatório de Análise — `FUN_1001c5fa`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1001C5FA` |
| Nome atual (Ghidra) | `FUN_1001c5fa` |
| Nome provável | `Lista_AvancarCursor` / `List_NavigateNode` **(inferência)** |
| Alternativas plausíveis | `List_GetNeighbor`, `List_UpdateCurrent`, `Tree_NextInOrder` **(inferência)** |
| Tipo | Folha (leaf) — sem chamadas externas |
| Retorno | `void` (efeito colateral: sobrescreve `*param_1`) |

> **Nota:** o nome acima é uma **inferência** baseada exclusivamente na forma do grafo de controle (percurso de ponteiros + sentinela global). Não há strings, símbolos ou chamadas que confirmem a semântica.

---

## 2. Assinatura e parâmetros

```c
void __fastcall FUN_1001c5fa(int *param_1);
```

| Parâmetro | Tipo real | Descrição |
|---|---|---|
| `param_1` | `int **` (o Ghidra tipou como `int *`, mas há dupla dereferência) | **Ponteiro para um slot** que contém o endereço de um nó. A função **lê** esse slot e o **reescreve**. **(inferência)** |

Não há outros parâmetros visíveis (registro/stack não usados além de `param_1`).

---

## 3. Estruturas e offsets observados

Todos os offsets são **observados literalmente** no descompilado (nada foi inventado). Os *nomes* de campo são **inferidos**.

### 3.1 Slot de entrada (`param_1`)

| Offset | Uso observado |
|---|---|
| `+0x00` | Contém o ponteiro do **nó atual** (`N = *param_1`). É lido e **escrito** pela função. |

### 3.2 Nó (`N = *param_1`)

| Offset | Ghidra | Uso observado | Nome inferido |
|---|---|---|---|
| `+0x00` | `*piVar2` | alvo do laço do **Caminho B** (encadeamento linear) | `next` / `link_a` **(inferência)** |
| `+0x04` | `*(int**)(N+4)` | semente do laço do **Caminho A** | `next_b` / `parent` **(inferência)** |
| `+0x08` | `*(int**)(N+8)` | testado contra a sentinela; também lido como **link de retorno** (`piVar2[2]`) | `prev` / `back_link` **(inferência)** |

> **Observação importante:** o campo `+0x08` aparece com **dois papéis distintos**:
> 1. No teste inicial, é comparado diretamente com a sentinela (`N->+0x08 == S`).
> 2. No laço do Caminho A, é usado como **ponteiro de volta** (`piVar2[2]` comparado com o nó anterior).
>
> Isso é consistente com um **encadeamento duplo** (forward em `+0x04`, backward em `+0x08`) **ou** com uma estrutura tipo árvore/árvore-tesoura com ponteiro de pai. **(inferência)**

---

## 4. Globais

| Símbolo | Endereço | Papel |
|---|---|---|
| `DAT_100facec` | `0x100FACEC` | **Sentinela / nó vigia** (guard node). Atua como marcador de "fim de cadeia" ou "lista vazia". **(inferência)** |

Uso:
- Comparado com `N->+0x08` para **ramificar** (A vs. B).
- Usado como **condição de parada** do laço do Caminho B (`while (p != S)`).

> A sentinela é um padrão clássico em runtimes Blitz3D/BlitzBasic para listas encadeadas circulares/duplamente encadeadas, evitando testes de nulo. **(inferência)**

---

## 5. Passo a passo

### 5.1 Pré-lógica
1. `N ← *param_1` (nó atual).
2. `piVar1 ← N->+0x08`.
3. Compara `piVar1` com `DAT_100facec`.

---

### 5.2 Caminho A — `N->+0x08 == DAT_100facec`

4. `piVar2 ← N->+0x04`.
5. **Laço:** enquanto `*param_1 == piVar2->+0x08`:
   - `*param_1 ← piVar2` (atualiza o slot de entrada);
   - `piVar2 ← piVar2->+0x04`.

   > Reescrevendo em termos de "anterior/atual": o laço avança pela cadeia `+0x04` enquanto o **link de retorno** (`+0x08`) do próximo nó apontar de volta para o nó anterior. Ou seja, percorre uma cadeia **consistente/duplamente verificada**. **(inferência)**

6. Após sair do laço, testa `(*param_1)->+0x08 == piVar2`.
   - **Verdadeiro →** `return` imediato (**nenhuma escrita adicional**).
   - **Falso →** cai para o passo 8.

---

### 5.3 Caminho B — `N->+0x08 != DAT_100facec`

7. **Laço do-while:**
   - `piVar2 ← piVar1`;
   - `piVar1 ← piVar2->+0x00`;
   - repete enquanto `piVar1 != DAT_100facec`.

   > Encerra com `piVar2` apontando para o **último nó antes da sentinela** na cadeia iniciada em `N->+0x08`. **(inferência)**

---

### 5.4 Pós-lógica (comum aos dois caminhos, exceto o `return` do passo 6)

8. `*param_1 ← piVar2`.
9. `return`.

---

## 6. Chamadas importantes

**Nenhuma.** A função é uma **folha**: não há `call`, não há acesso a I/O, alocação ou vtables. É pura manipulação de ponteiros — típica de rotina interna de lista/árvore do runtime.

---

## 7. Observações e riscos

| # | Observação |
|---|---|
| 1 | **Ausência de guarda contra laço infinito:** nenhum dos dois laços testa `piVar2 == NULL` nem há contador. Se a cadeia não contiver `DAT_100facec` (CorA. B) ou se os links de retorno estiverem inconsistentes (Caminho A), há risco de travamento. **(inferência)** |
| 2 | **Escrita em memória do chamador:** a função muta o slot apontado por `param_1`. Não é uma função "pura de consulta". |
| 3 | **Saída antecipada silenciosa:** o `return` do passo 6 deixa `*param_1` no valor escrito pela **última iteração do laço**, não em `piVar2`. Isso sugere que o teste final é uma **verificação de integridade/consistência** do encadeamento. **(inferência)** |
| 4 | **Tipagem do Ghidra enganosa:** `int *param_1` na verdade é `int **`. Tratar como `int*` levaria a leitura errada. |
| 5 | O duplo papel do offset `+0x08` (sentinela-test e back-link) indica que a estrutura provavelmente é **genérica** (o mesmo campo serve como "próximo" em um nível e como "anterior" em outro). **(inferência)** |

---

## 8. Pseudocódigo limpo

```c
/*
 * FUN_1001c5fa  (0x1001C5FA)
 * Nome provável: Lista_AvancarCursor  (inferência)
 *
 * param_1 : int**  -> slot que guarda o ponteiro do nó atual.
 *             A função lê o slot e o REESCREVE.
 *
 * DAT_100facec : sentinela global (nó vigia / marcador de fim). (inferência)
 *
 * Offsets do nó (observados):
 *   +0x00 : link de encadeamento (usado no Caminho B)
 *   +0x04 : link de encadeamento (usado no Caminho A)
 *   +0x08 : testado contra a sentinela; usado como link de retorno
 */

void Lista_AvancarCursor(int **ppNode)
{
    int *sentinela = DAT_100facec;
    int *no        = *ppNode;   /* nó atual                     */
    int *atual;                  /* cursor de percurso           */
    int *anterior;               /* último nó válido             */

    atual = no[0x08 / 4];        /* no->+0x08                    */

    if (atual == sentinela) {

        /* ---------- CAMINHO A : +0x08 já é a sentinela -------- */

        anterior = no[0x04 / 4];                 /* no->+0x04     */

        /* Avança pela cadeia +0x04 enquanto o link de retorno
           (+0x08) do próximo nó apontar para o nó anterior.     */
        while (*ppNode == anterior[0x08 / 4]) {
            *ppNode  = anterior;                 /* publica o passo */
            anterior = anterior[0x04 / 4];
        }

        /* Verificação de consistência do encadeamento.
           Se confere, abandona sem escrever mais nada. (inferência) */
        if ((*ppNode)[0x08 / 4] == anterior)
            return;

    } else {

        /* ---------- CAMINHO B : percorre +0x00 até a sentinela -- */

        do {
            anterior = atual;
            atual    = anterior[0x00 / 4];
        } while (atual != sentinela);
        /* Ao sair, 'anterior' é o último nó antes da sentinela. */
    }

    *ppNode = anterior;           /* publica o novo nó no slot */
}
```

### Versão ultra-resumida (intenção provável) **(inferência)**

```c
if (no->+0x08 == SENTINELA)
    no = caminhar_pelo_campo_0x04_enquanto_links_de_retorno_conferirem(no->+0x04);
else
    no = ultimo_no_da_cadeia_0x00_partindo_de(no->+0x08);

*ppNode = no;
```

---

## 9. Resumo executivo

Rotina **interna de estrutura encadeada** do runtime Blitz3D. Recebe um **ponteiro para o slot do nó atual**, decide entre dois percursos com base em `nó->+0x08 == DAT_100facec` (sentinela), percorre a cadeia correspondente e **grava de volta** o nó resultante no slot. Não realiza chamadas, não aloca, não libera. Os laços **não possuem proteção contra listas corrompidas**, o que os torna sensíveis a memória danificada.