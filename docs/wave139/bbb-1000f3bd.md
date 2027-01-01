# Relatório de Tradução — `FUN_1000f3bd`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1000F3BD` |
| Nome atual (binário) | `FUN_1000f3bd` |
| Nome provável | `Arvore_BuscarAncestralDaInsercao` / `BST_FindInsertParent` — alternativa: `BST_FindLowerBound` (sucessor de chave) **(inferência)** |
| Convenção | `__thiscall` (x86): `ECX = this` (`param_1`), `param_2` na pilha |
| Efeito colateral | Nenhum — só leituras. Função **constante** em relação ao heap |

Trata-se de uma **descência em árvore binária de busca (ABB)** com *nó sentinela* global, retornando o **último nó válido encontrado no caminho de busca** (o "pai" do ponto onde a chave cairia).

---

## 2. Assinatura provável

```c
NoArvore * __thiscall FUN_1000f3bd(Arvore *this, uint *pChave);
```

- `param_1` (`this`) — ponteiro para o objeto/estrutura da árvore.
- `param_2` (`uint *`) — **ponteiro** para a chave de busca (não a chave em si); a chave é lida via `*param_2`. Isso sugere que a chave é o primeiro campo de uma estrutura maior (ID, coordenada, par ordenado) **(inferência)**.

---

## 3. Estruturas e offsets observados

> O descompilador tipou os ponteiros como `undefined4 *`; portanto índice `N` = offset `4*N` bytes.

### 3.1 Objeto da árvore (`this`)

| Offset | Leitura | Significado |
|---|---|---|
| `+0x04` | `*(undefined4**)(param_1 + 4)` | Ponteiro para a **raiz** (ou para o cabeçalho/controle da árvore) **(inferência — ver §7.1)** |

### 3.2 Nó da árvore

| Offset | Índice Ghidra | Uso no código | Significado |
|---|---|---|---|
| `+0x00` | `*puVar2` / `puVar2[0]` | ramo quando `chave < nó->chave` | **filho esquerdo** **(inferência)** |
| `+0x04` | `puVar1[1]` | lido **apenas no pré-teste**, nunca no laço | ver §7.1 |
| `+0x08` | `puVar2[2]` | ramo `else` (`chave >= nó->chave`) | **filho direito** **(inferência)** |
| `+0x0C` | `puVar2[3]` | comparado com `*param_2` como `uint` | **chave do nó** (32 bits, sem sinal) **(inferência)** |

> ⚠️ Há uma **inconsistência aparente**: o pré-teste lê o campo `+0x04`, mas o laço desce por `+0x00` e `+0x08`. Isso é coerente apenas se `*(this+4)` for um **cabeçalho** cujo campo `+0x04` guarda a raiz — ver §7.1.

---

## 4. Globais

| Símbolo | Papel |
|---|---|
| `DAT_100fa968` | **Nó sentinela / "nil" global** da árvore. Encerra a descência (`while (proximo != SENTINELA)`). Padrão clássico de ABB *nil-leaf*, em que o sentinela tipicamente tem `esq = dir = &sentinela` e `chave = 0xFFFFFFFF` **(inferência — o conteúdo não é lido nesta função)**. |

Não há outras referências a globais.

---

## 5. Passo a passo

1. **Carrega o ponto de partida**: `puVar1 = *(this + 0x04)` — raiz/cabeçalho da árvore.
2. **Pré-teste de vazio**: compara `puVar1[1]` (campo `+0x04`) com `DAT_100fa968`.
   - Se **igual** → a árvore (ou aquele ramo) está vazia; o laço é **pulado** e a função retorna `puVar1` imediatamente.
   - Se **diferente** → `puVar2 = puVar1[1]` (nó corrente) e entra no `do…while`.
3. **Laço de descência** (repete enquanto o filho escolhido ≠ sentinela):
   - a. Compara a chave de busca `*param_2` com a chave do nó `puVar2[3]` (`+0x0C`), **sem sinal** (`<`).
   - b. **Se `chave < nó->chave`**:
     - `puVar3 = nó->esq` (`+0x00`);
     - **`puVar1 = nó`** → o nó é registrado como *ancestral/pai* (único ponto onde `puVar1` é atualizado dentro do laço).
   - c. **Caso contrário** (`chave >= nó->chave`):
     - `puVar3 = nó->dir` (`+0x08`);
     - `puVar1` **não** é atualizado.
   - d. `puVar2 = puVar3`; testa `puVar3 != DAT_100fa968` e repete.
4. **Retorno**: devolve `puVar1`.

---

## 6. Semântica do retorno

O valor devolvido é **o último nó do qual a busca desceu para a esquerda**, ou, se nenhum desvio à esquerda ocorreu, o valor inicial carregado em `this+0x04`.

Consequências práticas **(inferência)**:

- **Caminho à direita nunca atualiza o retorno** → não é um "pai do ponto de inserção" genérico; é simétrico a uma busca de **sucessor / `lower_bound`** (menor chave ≥ chave procurada) ou a um localizador de ponto de inserção **no ramo esquerdo**.
- **Chave exata presente na árvore**: a igualdade cai no ramo `else` (não atualiza `puVar1`), então o retorno é o ancestral do nó igual, **não** o próprio nó. Esta função **não serve para localizar um nó existente** — serve para achar onde *inserir* ou onde *encadear*.
- **Árvore vazia / ramo sentinela**: retorna o próprio ponteiro carregado de `this+0x04` (cabeçalho/raiz), sem entrar no laço.

Uso típico: helper chamado por rotinas de **inserção**, **remoção** ou **percurso ordenado** de uma ABB **(inferência)**.

---

## 7. Pontos ambíguos / incertezas

### 7.1 `*(this+0x04)` é a raiz ou um cabeçalho?

Duas leituras coerentes com o assembly:

- **(A) Cabeçalho/controle da árvore** — `*(this+0x04)` aponta para um bloco cujo campo `+0x04` é o ponteiro da raiz. O pré-teste seria então "a árvore está vazia?" e o laço desceria a partir da raiz usando `+0x00`/`+0x08` como filhos. **Leitura mais consistente** com o uso dos offsets no laço. **(inferência)**
- **(B) A própria raiz** — `*(this+0x04)` é o nó raiz e `+0x04` seria um de seus filhos; nesse caso o layout do nó seria `{+0x00: esq, +0x04: dir, +0x08: ???, +0x0C: chave}`, e o pré-teste seria uma **rota rápida** ("se este filho é sentinela, o retorno já é a raiz"). Menos coerente, pois o laço usaria `+0x08` como filho direito. **(inferência)**

Não é possível desempatar apenas com este trecho; seria necessário inspecionar o construtor da árvore e as funções de inserção/remoção que a usam.

### 7.2 Tipo da chave
Comparada como `uint` (sem sinal) e sem conversão → a ordenação é **numérica inteira não sinalizada**. Se a chave real fosse com sinal ou ponto flutuante, a comparação estaria "errada"