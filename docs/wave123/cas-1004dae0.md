# Relatório de tradução — `FUN_1004dae0` (0x1004dae0)

## Nome provável
**Navegação em árvore de nós / deslocamento para último filho ou ascensão de nó** (inferência).  
A função não retorna valor; ela atualiza in-place o nó apontado por `param_1`.

## Parâmetros
- `int *param_1` — ponteiro para a variável/ponteiro do nó atual; entrada e saída (`*param_1` é lido e reescrito).

## Globais / estruturas observadas
- `DAT_1012bbb4` — sentinela global de fim de lista/árvore (inferência), comparado com cabeças de lista de filhos.
- Estrutura de nó inferida pelos offsets usados:
  - `+0`: próximo irmão / próximo nó na cadeia de filhos (usado em `*puVar1`, `*puVar2`).
  - `+4`: pai / nó contêiner (usado para ascensão).
  - `+8`: cabeça da lista de filhos (comparada com a sentinela).

## Passo a passo
1. Lê o nó atual: `n = *param_1`.
2. Lê a cabeça de filhos: `c = n->+8`.
3. Se `c == DAT_1012bbb4` (nó sem filhos, inferência):
   1. Lê o pai: `p = n->+4`.
   2. Se `n == p->+8` (nó atual é o primeiro filho do pai, inferência), sobe na árvore:
      - `*param_1 = p`;
      - `p = p->+4`;
      - repete enquanto o nó atual for o primeiro filho do novo pai.
   3. Ao final, se `(*param_1)->+8 != p`, define `*param_1 = p` (ascensão para o pai/ancestral, inferência).
4. Caso contrário (nó tem filhos, inferência):
   1. Percorre a cadeia de filhos a partir de `*(n->+8)`.
   2. Avança por `*puVar2` até encontrar a sentinela.
   3. Guarda o último nó antes da sentinela.
   4. Define `*param_1 = último filho`.

## Chamadas importantes
- Nenhuma chamada de função observada.
- Apenas acesso à sentinela global `DAT_1012bbb4` e manipulação de ponteiros da estrutura de nó.

## Pseudocódigo limpo

```c
void __fastcall FUN_1004dae0(int *param_1)
{
    Node *cur = (Node *)*param_1;
    Node *children = cur->firstChild;   // offset +8, inferência

    if (children == SENTINEL) {        // sem filhos, inferência
        Node *parent = cur->parent;     // offset +4, inferência

        if (cur == parent->firstChild) { // primeiro filho, inferência
            do {
                cur = parent;
                *param_1 = (int)cur;
                parent = cur->parent;   // offset +4, inferência
            } while (cur == parent->firstChild); // inferência
        }

        if (cur->firstChild != parent) { // offset +8, inferência
            *param_1 = (int)parent;
        }
        return;
    }

    // Tem filhos: vai até o último filho da cadeia, inferência
    Node *it = (Node *)children->next; // offset +0, inferência
    Node *last = children;             // offset +8, inferência

    for (; it != SENTINEL; it = (Node *)it->next) { // offset +0, inferência
        last = it;
    }

    *param_1 = (int)last;
}
```

> Observação: os papéis exatos dos campos (`+0`, `+4`, `+8`) e o nome da função são inferências baseadas no fluxo do código decompilado; os offsets listados são os efetivamente usados.