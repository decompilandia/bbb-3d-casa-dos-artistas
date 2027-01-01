# Relatório de Análise — `FUN_1001c5cd`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1001C5CD` |
| Nome atual (Ghidra) | `FUN_1001c5cd` |
| Convenção | `__thiscall` (`this` em ECX, 2º argumento na pilha) |
| Tipo de função | Folha — **não realiza nenhuma chamada** (apenas aritmética de ponteiros e comparações) |
| Natureza | Descida (traversal) em **árvore binária de busca**, com nó sentinela |

**Nome provável (inferência):** `Arvore_LocalizarNo` / `Tree_FindNode` — ou, se o retorno for usado como ponto de inserção, `Tree_FindParentForInsert`.

---

## 2. Assinatura reconstruída

```c
// this (ECX) = ponteiro para o objeto/container dono da árvore
No *Arvore_LocalizarNo(Objeto *this, uint *chave);
```

| Parâmetro | Registro/Local | Descrição |
|---|---|---|
| `param_1` | ECX (`this`) | Ponteiro para o objeto que contém a árvore. O campo `+0x04` aponta para o cabeçalho/raiz. |
| `param_2` | pilha | Ponteiro para a **chave de busca**. Só o primeiro dword (`*param_2`, offset `+0x00`) é lido — ou seja, `param_2` pode ser tanto um `uint` quanto um objeto cujo 1º campo é a chave (inferência). |
| Retorno | EAX | Ponteiro para um nó da árvore (ou para o cabeçalho, se a árvore estiver vazia). |

---

## 3. Estruturas e offsets (inferidos)

### 3.1 Objeto dono (`this`)

| Offset | Tamanho | Conteúdo |
|---|---|---|
| `+0x00` | 4 | Desconhecido (vtable / tipo / contagem) — não usado aqui |
| `+0x04` | 4 | **Ponteiro para o cabeçalho (sentinela) da árvore** (inferência) |

### 3.2 Nó da árvore / cabeçalho

| Offset | Campo inferido | Observação |
|---|---|---|
| `+0x00` | `esquerda` (ponteiro para nó) | Filho esquerdo |
| `+0x04` | `direita` (ponteiro para nó) | Filho direito. **No cabeçalho, este campo guarda o nó inicial/raiz** (inferência) |
| `+0x08` | desconhecido | Nunca lido nesta função (possivelmente `pai`, cor de nó red-black, ou ponteiro para os dados) |
| `+0x0C` | `chave` (`uint`) | Valor de ordenação comparado com a chave de busca |

> A simetria (`+0x00`/`+0x04` como filhos, `+0x0C` como chave) é consistente com um nó de 16 bytes. O offset `+0x08` é o mais incerto — pode ser `pai` ou um payload.

---

## 4. Globais utilizados

| Símbolo | Endereço | Papel |
|---|---|---|
| `DAT_100facec` | `0x100FACEC` | **Nó sentinela / "NIL" da árvore.** Global dword que contém o endereço do nó que marca fim-de-árvore (folhas vazias). Padrão clássico de implementações de árvore em runtime BASIC (Blitz3D usa nó sentinela em vez de `NULL`). (inferência) |

Todos os testes `!= DAT_100facec` / `== DAT_100facec` são, na prática, testes de "é nulo / é folha".

---

## 5. Passo a passo do algoritmo

1. **Carrega o cabeçalho da árvore:** `puVar1 = *(this + 0x04)`.
2. **Teste de árvore vazia:** compara `cabeçalho->campo_0x04` (nó inicial/raiz) com a sentinela `DAT_100facec`.
   - Se **igual** → a árvore está vazia (ou o nó inicial é a própria sentinela) → **retorna o cabeçalho imediatamente**, sem entrar no laço.
3. **Inicializa o cursor:** `puVar2 = cabeçalho->campo_0x04` (nó corrente).
4. **Laço de descida** (executa ao menos uma vez — `do/while`):
   - Compara a chave de busca com a chave do nó corrente: `*param_2 < puVar2->chave` (`puVar2[3]`, offset `+0x0C`).
   - **Se a chave de busca for MENOR:**
     - próximo nó = `puVar2->esquerda` (`puVar2[0]`);
     - **`puVar1` (retorno) é atualizado para o nó corrente** ← *passo assimétrico, ver §7*.
   - **Caso contrário (maior ou igual):**
     - próximo nó = `puVar2->direita` (`puVar2[2]`);
     - `puVar1` **não** é atualizado.
   - `puVar2 = próximo nó`.
   - Repete enquanto `próximo != DAT_100facec` (ou seja, para quando se chega a uma folha/sentinela).
5. **Retorna `puVar1`** — que será:
   - o **cabeçalho**, se o caminho de busca nunca fez uma curva à esquerda; ou
   - o **último nó do qual se desceu para a esquerda** durante a descida.

Complexidade: **O(log n)** em árvore balanceada, **O(n)** no pior caso (árvore degenerada).

---

## 6. Chamadas importantes

**Nenhuma.** A função não invoca nenhuma subroutine externa — não há chamadas a destrutor, alok, `strcmp`, nem acesso a I/O. Ela é 100% manipulação de ponteiros sobre a estrutura da árvore, o que reforça a hipótese de ser um *helper* interno de um contêiner (`TTree`/`TList` ordenada) do runtime.

---

## 7. Observações e peculiaridades

- **Assimetria do rastreamento do retorno (ponto crítico):** `puVar1` só é sobrescrito no ramo **esquerdo**. Num "busca do pai para inserção" clássico, o pai seria atualizado nos **dois** ramos. Aqui não. Interpretações possíveis (todas inferências):
  1. A função devolve o **último nó com `chave > chave_de_busca`** encontrado no caminho — ou seja, o candidato a "sucessor imediato" / ponto de inserção à esquerda;
  2. Há uma **otimização deliberada** do runtime: o chamador só usa o retorno quando a busca termina à esquerda;
  3. É um **bug/quirk original** do código Blitz3D, tolerado porque o caminho de busca quase sempre termina à esquerda.
- **Não há teste de igualdade:** a função **não confirma** se a chave existe na árvore. Ela apenas desce até uma sentinela. Quem chama é que precisa validar o retorno (comparar `no->chave` com a chave procurada).
- **`param_2` é ponteiro, não valor:** o código derefere uma vez (`*param_2`). Se a chave fosse passada por valor, o compilador teria usado `param_2` diretamente. Isso sugere que `param_2` é um objeto/struct cujo primeiro campo é a chave (ex.: coordenada, ID, tempo de keyframe).
- **Campo `+0x08` intocado:** reforça a ideia de que ele não participa da ordenação (não é chave secundária).
- **Sem verificação de validade de ponteiro:** nenhum teste de `NULL` em `this`, `*(this+4)` ou nos filhos — o código confia no invariante de que toda folha aponta para `DAT_100facec`.

---

## 8. Pseudocódigo limpo

```c
/*
 * FUN_1001c5cd  ->  Arvore_LocalizarNo   (inferência)
 *
 * Descorre uma árvore binária de busca comparando *chave com o campo
 * de ordenação (+0x0C) de cada nó, até atingir a sentinela DAT_100facec.
 *
 * Retorna:
 *   - o cabeçalho da árvore, se ela estiver vazia ou se o caminho nunca
 *     desceu para a esquerda;
 *   - caso contrário, o ÚLTIMO nó do qual o percurso desceu para a esquerda.
 *
 * Não verifica se a chave foi realmente encontrada.
 */

typedef struct No No;

struct No {
    No  *esquerda;   // +0x00
    No  *direita;    // +0x04
    ???  campo_08;   // +0x08  (não usado nesta função)
    uint  chave;     // +0x0C
};

typedef struct {
    ???  campo_00;   // +0x00
    No  *arvore;     // +0x04  -> cabeçalho/sentinela da árvore
} ObjetoArvore;

extern No *DAT_100facec;   // nó sentinela ("NIL") da árvore

No *Arvore_LocalizarNo(ObjetoArvore *this, uint *chave)
{
    No *marca = this->arvore;      // retorno candidato
    No *raiz  = marca->direita;    // nó inicial da busca (+0x04 do cabeçalho)

    if (raiz == DAT_100facec)
        return marca;              // árvore vazia

    No *atual = raiz;

    do {
        No *proximo;

        if (*chave < atual->chave) {
            proximo = atual->esquerda;
            marca   = atual;       // <-- só no ramo ESQUERDO
        } else {
            proximo = atual->direita;
        }

        atual = proximo;
    } while (atual != DAT_100facec);

    return marca;
}
```

### Versão equivalente, comentada em uma linha por ramo

```c
// chave <  nó->chave  ->  vai à esquerda e "marca" o nó atual
// chave >= nó->chave  ->  vai à direita e mantém a marca
// termina quando o próximo nó é a sentinela (folha)
```

---

## 9. Sugestões para confirmação dinâmica

1. **Definir breakpoint em `0x1001C5CD`** e inspecionar ECX → `+0x04` para confirmar o layout do cabeçalho.
2. **Examinar o conteúdo de `0x100FACEC`**: se for um endereço válido dentro do heap/estático do jogo, confirma-se a hipótese de nó sentinela; se for `0x00000000`, é apenas um `NULL` global nomeado.
3. **Rastrear os chamadores** (`xrefs` para `0x1001C5CD`) e verificar como o retorno é usado — isso resolveria a ambiguidade do §7 (busca simples vs. ponto de inserção).
4. **Ler `+0x08` de alguns nós** durante a execução para descobrir se é ponteiro para pai, cor (red-black) ou payload.