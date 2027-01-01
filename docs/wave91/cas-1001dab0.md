# Relatório de tradução — `FUN_1001dab0`

## Nome provável (inferência)
`EqualRange` / busca de intervalo igual em árvore binária ordenada: retorna o par de nós `[lower_bound, upper_bound]` para a chave informada.

## Assinatura observada
```c
void __thiscall FUN_1001dab0(int param_1, int *param_2, uint *param_3)
```

- `param_1` (`this`): objeto que contém a estrutura ordenada; em `param_1 + 4` há um ponteiro para a cabeça/raiz usada na travessia.
- `param_2`: ponteiro de saída para um par de nós (`int[2]`), onde:
  - `param_2[0]` = limite inferior (primeiro nó com chave `>= *param_3`);
  - `param_2[1]` = limite superior (primeiro nó com chave `> *param_3`).
- `param_3`: ponteiro para a chave de busca (`uint`).

## Estruturas e offsets inferidos
Nó da árvore, acessado como `undefined4 *`:

- offset `+0`: filho esquerdo (`*node`)
- offset `+4`: campo usado como raiz/pai/cabeça, conforme o nó inicial (`node[1]`)
- offset `+8`: filho direito (`node[2]`)
- offset `+12`: chave do nó (`node[3]`)

Global:

- `DAT_1012b634`: sentinela/`nil` da árvore, usado como terminador das travessias.

## Passo a passo
1. Lê `puVar4 = *(param_1 + 4)`, interpretado como cabeça/raiz da estrutura.
2. Lê `puVar2 = puVar4[1]`, interpretado como raiz efetiva da árvore.
3. Inicializa `puVar5 = puVar4`, candidato ao limite superior.
4. Se a árvore não estiver vazia (`puVar2 != sentinela`):
   - percorre a árvore procurando o primeiro nó cuja chave seja estritamente maior que `*param_3`;
   - quando `*param_3 < nó[3]`, desce à esquerda e marca o nó atual como candidato superior;
   - caso contrário, desce à direita.
5. Reinicia a travessia a partir da raiz para encontrar o limite inferior:
   - quando `nó[3] < *param_3`, desce à direita;
   - caso contrário, desce à esquerda e marca o nó atual como candidato inferior.
6. Escreve:
   - `*param_2 = puVar4` (limite inferior);
   - `param_2[1] = puVar5` (limite superior).

## Chamadas importantes
- Nenhuma chamada de função explícita no corpo.
- Uso direto de comparações e acessos a campos da árvore.
- Uso da sentinela global `DAT_1012b634`.

## Pseudocódigo limpo
```c
void EqualRange(void *thisObj, NodePair *outPair, const uint *keyPtr)
{
    Node *head = *(Node **)((char *)thisObj + 4);   // inferência
    Node *root = head->field_1;                    // inferência
    Node *upper = head;                            // inferência

    if (root != NIL) {
        Node *cur = root;
        do {
            if (*keyPtr < cur->key) {              // offset +12
                cur = cur->left;                   // offset +0
                upper = cur;                       // candidato superior
            } else {
                cur = cur->right;                  // offset +8
            }
        } while (cur != NIL);
    }

    Node *lower = head;                            // inferência
    if (root != NIL) {
        Node *cur = root;
        do {
            if (cur->key < *keyPtr) {              // offset +12
                cur = cur->right;                  // offset +8
            } else {
                cur = cur->left;                   // offset +0
                lower = cur;                       // candidato inferior
            }
        } while (cur != NIL);
    }

    outPair->lower = lower;
    outPair->upper = upper;
}
```