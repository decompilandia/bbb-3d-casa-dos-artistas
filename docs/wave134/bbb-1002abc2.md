# FUN_1002abc2 — Descida em árvore binária de busca (localizar nó/pai para chave)

## 1. Identificação provável

| Item | Valor |
|---|---|
| Endereço | `0x1002ABC2` |
| Nome sugerido | `Tree_FindSlot` / `bst_find_parent` (localizar nó de apoio em árvore binária) |
| Convenção | `__thiscall` — `this` em **ECX**, `param_2` na pilha |
| Tipo de função | **Folha**: não realiza nenhuma chamada externa, apenas percorre ponteiros e compara |
| Retorno | Ponteiro para `undefined4` (tratado aqui como `TNode*`) |

Trata-se, com alta confiança, de um laço de **descida em árvore binária de busca (BST)** que caminha comparando uma chave de 32 bits sem sinal até encontrar um *slot* nulo marcado por um sentinela global.

---

## 2. Parâmetros

| Parâmetro | Registro/Local | Tipo real | Descrição |
|---|---|---|---|
| `param_1` | ECX (`this`) | `void*` | Ponteiro para o objeto/contêiner dono da árvore |
| `param_2` | pilha | `uint*` | **Ponteiro** para a chave a procurar (o valor é lido via `*param_2`) |

> Observação: `param_2` é passado como ponteiro, não como valor. Isso indica que o chamador referencia um campo já existente (ex.: primeiro dword de uma estrutura/registro cujo campo 0 é o ID/chave) — **(inferência)**.

---

## 3. Estruturas e offsets (inferidos)

### 3.1 Contêiner (`this`)

| Offset | Tipo | Descrição |
|---|---|---|
| `+0x00` | — | não usado nesta função |
| `+0x04` | `TNode*` | **Raiz (ou cabeçalho/sentinela interno) da árvore** (inferência) |

### 3.2 Nó da árvore (`TNode`)

| Offset | Campo sugerido | Uso observado |
|---|---|---|
| `+0x00` | `filho_maior` (direita) | Descido quando `chave_atual >= chave_alvo` |
| `+0x04` | `raiz` / `campo_04` | **Lido apenas uma vez**, antes do laço, para o teste inicial |
| `+0x08` | `filho_menor` (esquerda) | Descido quando `chave_atual < chave_alvo` |
| `+0x0C` | `chave` (`uint`) | Chave comparada (comparação **sem sinal**) |

> A ordem `+0x00` = maiores / `+0x08` = menores é **inferida** diretamente da direção do desvio condicional; pode ser o inverso caso a árvore seja construída "espelhada" (inferência).

### 3.3 Hipergaranteia sobre `+0x04`

O campo `+0x04` só é lido no teste inicial; dentro do laço apenas `+0x00`, `+0x08` e `+0x0C` são tocados. Duas leituras plausíveis:

1. **Cabeçalho/sentinela**: `this+0x04` aponta para um nó-cabeçalho cujo campo `+0x04` guarda a raiz real; árvore vazia ⇒ `+0x04 == SENTINELA` (padrão comum em árvores com nó sentinela único). **(inferência)**
2. **Nó raiz comum**: a raiz é verificada pelo filho antes de ser comparada, o que só faz sentido se a raiz for um nó-dummy. **(inferência)**

---

## 4. Globais utilizados

| Símbolo | Endereço | Papel |
|---|---|---|
| `DAT_100faefc` | `0x100FAEFC` | **Sentinela / nó NIL global**. Marca slots vazios; o laço termina quando um filho é igual a ele. |

Não há outras leituras/escritas em globais. A função é **somente leitura** em relação à árvore (não insere nem remove).

---

## 5. Passo a passo

1. **Carrega a raiz**: `puVar2 = *(this + 0x04)`.
2. **Teste de árvore vazia**: compara `raiz->campo_04` com `DAT_100faefc`.
   - Se **igual** ⇒ árvore/vínculo vazio; o laço nem executa e a função devolve a própria raiz/cabeçalho.
3. **Inicializa cursores**: `puVar1 = raiz` (cursor "pai/âncora"), `puVar3 = raiz->campo_04` (filho corrente).
4. **Laço `do…while`** (garantidamente executa ao menos uma vez):
   1. `puVar2 = puVar3` — o nó corrente passa a ser o filho.
   2. Compara **sem sinal**: `no_corrente->chave (+0x0C) < *param_2 ?`
      - **Verdadeira** (alvo é maior): desce por `+0x08` (`puVar3 = no->campo_08`) e, na descompilação, `puVar2` é sobrescrito com `puVar1` — **ver seção 7**.
      - **F