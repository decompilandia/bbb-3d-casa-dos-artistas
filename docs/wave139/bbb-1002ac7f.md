# Relatório de Análise — `FUN_1002ac7f`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1002AC7F` |
| Nome atual (Ghidra) | `FUN_1002ac7f` |
| Convenção | `__thiscall` (x86: `this` em ECX, `param_2` na pilha; retorno em EAX) |
| Natureza | Função **folha** — sem chamadas externas, sem escrita em memória |
| Nome provável | `Arvore_ObterSucessor` / `Tree_GetInOrderSuccessor` **(inferência)** |
| Alternativas plausíveis | `Arvore_ProximoNo`, `BST_FindNext`, `Ordenada_PesquisarMaior` **(inferência)** |

**Resumo:** descida clássica em árvore binária de busca que retorna o nó **sucessor em-ordem** de uma chave (o menor nó com chave estritamente maior), usando um nó-cabeçalho/sentinela como valor de retorno padrão.

---

## 2. Parâmetros

| Parâmetro | Tipo Ghidra | Registro/Local | Uso real |
|---|---|---|---|
| `param_1` | `int` | ECX (`this`) | Ponteiro para o objeto/container dono da árvore. Só o campo `+0x04` é lido. |
| `param_2` | `uint *` | pilha | Ponteiro para a **chave de busca** (lida como `uint` em `*param_2`). Pode ser o valor direto ou o 1º campo de um objeto/struct cujo primeiro dword é o ID/chave **(inferência)**. |

---

## 3. Estruturas e offsets

### 3.1 Objeto `this` (dono da árvore)

| Offset | Tam | Tipo | Significado | Confiança |
|---|---|---|---|---|
| `+0x00` | 4 | — | Não lido nesta função | — |
| `+0x04` | 4 | `Node*` | **Nó-cabeçalho / contêiner raiz** da árvore. Seu campo `+0x04` guarda a raiz real. | Alta **(inferência)** |

> A leitura é `puVar1 = *(this + 0x04)`, e o laço começa em `puVar1[1]` (ou seja, `+0x04` do nó obtido). Se `this+0x04` fosse a raiz direta, a busca começaria pelo filho direito da raiz — o que não faria sentido. Logo, `this+0x04` aponta para um **nó sentinela/cabeçalho** que embute a raiz **(inferência)**.

### 3.2 Nó da árvore (`Node`)

| Offset | Tam | Tipo Ghidra | Significado | Confiança |
|---|---|---|---|---|
| `+0x00` | 4 | `puVar2[0]` | **Filho "menor"** (esquerda) — percorrido quando `chave < nó->chave` | Alta (deduzido da comparação) |
| `+0x04` | 4 | `puVar2[1]` | **Filho "maior"** (direita) — percorrido no caso contrário | Alta (deduzido) |
| `+0x08` | 4 | `puVar2[2]` | **Não lido** nesta função (candidatos: ponteiro para pai, peso/balanceamento, dados do nó) | Desconhecida |
| `+0x0C` | 4 | `puVar2[3]` | **Chave** (`uint`) comparada com a chave de busca | Alta |

---

## 4. Globais utilizados

| Global | Endereço | Papel |
|---|---|---|
| `DAT_100faf04` | `0x100FAF04` | Marcador de **"filho vazio"**. Usado tanto no teste de árvore vazia quanto como terminador do laço. |

Interpretações possíveis **(inferência)**:
1. **Nó sentinela global fixo** (padrão "nil node"/`endheader`): um nó estático cujo endereço é comparado com os ponteiros filhos. É a leitura mais coerente, já que o mesmo valor é testado contra ponteiros de filho.
2. Um **global contendo `NULL`** (0), usado como filho-nulo comum.

Nos dois casos a semântica é idêntica: *parar quando o filho é "vazio"*.

---

## 5. Passo a passo

1. **Carrega a base:** `puVar1 = *(this + 0x04)` → nó-cabeçalho da árvore.
2. **Teste de árvore vazia:** verifica se `cabecalho->filho_maior` (`+0x04`) é `DAT_100faf04`.
   - **Se sim** → a árvore não tem raiz; a função **retorna o próprio cabeçalho** imediatamente (laço nunca executado).
3. **Inicializa a descida:** `puVar2 = cabecalho->filho_maior` → nó raiz real.
4. **Laço de descida** (repete enquanto o próximo nó não for o sentinela):
   - Compara `*param_2` (chave buscada) com `puVar2[3]` (`+0x0C`, chave do nó atual).
   - **Se `chave < nó->chave`:**
     - `puVar1 = puVar2` → **registra o nó atual como candidato**;
     - `puVar3 = nó->filho_menor` (`+0x00`).
   - **Caso contrário (`chave >= nó->chave`):**
     - nada é registrado;
     - `puVar3 = nó->filho_maior` (`+0x04`).
   - `puVar2 = puVar3` (avança).
5. **Termina** quando o filho escolhido for `DAT_100faf04`.
6. **Retorna `puVar1`** em EAX.

### Semântica do retorno

`puVar1` é o **último nó do qual a descida tomou o ramo "menor"**. Em uma ABB isso corresponde exatamente ao **sucessor em-ordem** da chave procurada: o nó com a menor chave estritamente maior que `*param_2` **(inferência, derivada do algoritmo)**.

Casos-limite:
- **Árvore vazia** → retorna o cabeçalho (`*(this+0x04)`).
- **Chave maior que todas** → nenhum ramo "menor" é tomado → retorna também o cabeçalho (funciona como "sem sucessor") **(inferência)**.
- **Chave presente na árvore** → a igualdade cai no ramo `>=`, ou seja, continua para a direita; o retorno é o sucessor **estrito** (não o próprio nó).

---

## 6. Chamadas importantes

**Nenhuma.** A função não realiza chamadas a imports, a vtables ou a outras sub-rotinas: é apenas aritmética de ponteiros, uma comparação sem sinal (`<` sobre `uint`) e uma comparação de ponteiro contra o global. Toda a leitura de globais se resume a `DAT_100faf04`.

---

## 7. Observações e pontos de atenção

- **Somente leitura:** nenhuma escrita na árvore — é uma consulta, não uma inserção.
- **Sem validação de ponteiros:** `this`, `*(this+0x04)` e `param_2` não são checados contra `NULL`; ponteiros inválidos causam acesso violado.
- **Sem tratamento de igualdade:** não há ramo para `chave == nó->chave`; a busca nunca "acha" o nó, apenas o contorna.
- **Laço `do/while` seguro:** o `if` inicial é exatamente a guarda do laço, garantindo que o corpo execute ao menos uma vez com `atual != sentinela` (laço apenas "rotacionado" pelo compilador).
- **Risco de loop infinito:** não há contador de iterações nem limite de profundidade; um ciclo na estrutura (corrupção de ponteiros) trava a função.
- **Comparação sem sinal:** `*param_2 < (uint)puVar2[3]` — chaves são tratadas como inteiros não-sinalizados (IDs/contadores), não como strings nem com sinal **(inferência)**.
- **Uso típico esperado:** iterar elementos em ordem, obter "o próximo item depois de X", ou servir de base a um iterador/contêiner ordenado do jogo **(inferência)**.

---

## 8. Pseudocódigo limpo

```c
/*
 * Layout assumido:
 *   this + 0x04 : Node*  no_cabecalho   (seu campo +0x04 guarda a raiz real)
 *   Node + 0x00 : Node*  filho_menor    (esquerda)
 *   Node + 0x04 : Node*  filho_maior    (direita)
 *   Node + 0x08 : ???                   (não usado aqui)
 *   Node + 0x0C : uint   chave
 *
 * DAT_100faf04 : sentinela global de "filho vazio" (inferência)
 */
Node *__thiscall Arvore_ObterSucessor(Node *this /*ECX*/, uint *pChave /*pilha*/)
{
    Node *cabecalho = this->no_cabecalho;   /* *(this + 0x04)          */
    Node *sucessor  = cabecalho;            /* retorno padrão          */
    Node *atual;

    /* Árvore vazia: o filho "maior" do cabeçalho já é a sentinela */
    if (cabecalho->filho_maior == SENTINELA)
        return cabecalho;

    atual = cabecalho->filho_maior;         /* raiz real da árvore */

    do {
        if (*pChave < atual->chave) {
            /* desce para a esquerda e registra o nó como candidato */
            sucessor = atual;
            atual    = atual->filho_menor;
        } else {
            /* chave >= nó: desce para a direita, sem registrar */
            atual = atual->filho_maior;
        }
    } while (atual != SENTINELA);

    return sucessor;   /* menor chave estritamente maior que *pChave */
}
```

### Versão equivalente em C#-like / lógica de alto nível

```c
Node* proximo = cabecalho;          // "sem sucessor"
Node* no      = raiz;

while (no != VAZIO) {
    if (chave_buscada < no->chave) {
        proximo = no;               // candidato a sucessor
        no      = no->esquerda;
    } else {
        no = no->direita;
    }
}
return proximo;
```

---

## 9. Resumo das inferências

| # | Inferência | Base |
|---|---|---|
| 1 | `this+0x04` é um nó-cabeçalho/sentinela, não a raiz direta | A descida inicia em `+0x04` do nó obtido |
| 2 | `+0x00` = filho menor, `+0x04` = filho maior | Direção tomada a partir de `chave < nó->chave` |
| 3 | `+0x0C` = chave numérica sem sinal | Comparação `(uint)` direta |
| 4 | `DAT_100faf04` = sentinela global de "vazio" | Usado como termo de parada em dois pontos |
| 5 | A função retorna o sucessor em-ordem (estrito) | Padrão canônico do algoritmo de descida |
| 6 | `param_2` pode ser objeto cujo 1º dword é a chave | Acesso apenas via `*param_2` |
| 7 | Nome sugerido `Arvore_ObterSucessor` | Semântica deduzida; nome real é desconhecido |