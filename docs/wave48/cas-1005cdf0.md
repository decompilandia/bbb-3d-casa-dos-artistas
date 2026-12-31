# Relatório de tradução — `FUN_1005cdf0`

## Nome provável
`TreeEraseRange` / remoção de intervalo em árvore balanceada (inferência).  
Comportamento compatível com `erase(first, last)` de contêiner estilo árvore (ex.: `_Tree`/map/set), retornando iterador para `last`.

## Assinatura inferida
```c
void TreeEraseRange(
    Container* this,        // param_1
    Node**     outIterator, // param_2
    Node*      first,       // param_3
    Node*      last         // param_4
);
```

## Parâmetros
- `param_1` (`this`): ponteiro para o contêiner/árvore.  
  - `+0x04`: ponteiro para nó-cabeçalho (`header`).  
  - `+0x0C`: quantidade de elementos (`size`).
- `param_2`: ponteiro de saída para o iterador resultante.
- `param_3`: iterador inicial do intervalo a remover, inclusivo.
- `param_4`: iterador final do intervalo a remover, exclusivo.

## Estruturas e globais
- `DAT_1012bef4`: nó sentinela/fim (`nil`/end) (inferência).
- Nó da árvore, acessado como `int*`:
  - offset `0`: filho esquerdo (`left`).
  - offset `1`: pai (`parent`).
  - offset `2`: filho direito (`right`).
- Cabeçalho (`header = *(param_1 + 4)`):
  - `header[0]` (`*header`): nó mais à esquerda / `begin`.
  - `header[1]`: raiz da árvore (`root`).
  - `header[2]`: nó mais à direita / `rbegin` (não usado diretamente aqui, exceto estrutura).

## Passo a passo
1. Guarda `last` original em `piVar2`.
2. Se o contêiner não está vazio, `first == header->left` e `last == header`:
   - Caso especial: apagar todos os elementos.
   - Percorre a árvore pelo filho esquerdo, chamando `FUN_1005df70` no filho direito de cada nó (inferência: liberação recursiva de subárvore direita).
   - Libera cada nó com `FUN_1008cc5c`.
   - Atualiza cabeçalho: pai = sentinela, `size = 0`, esquerda = cabeçalho, direita = cabeçalho.
   - Retorna `*param_2 = header->left` (fim).
3. Caso geral: enquanto `first != last`:
   - Se o nó atual não tem filho direito (`right == sentinela`):
     - Sobe pelos pais enquanto o nó atual for filho direito.
     - O sucessor é o pai resultante (ou sentinela/cabeçalho, se chegou à raiz).
   - Caso contrário:
     - Calcula o sucessor como o menor nó da subárvore direita via `FUN_1005e670`.
   - Remove o nó atual com `FUN_1005db70(&param_4, nóAtual)`.
   - Avança `first` para o sucessor calculado.
4. Ao terminar, `*param_2 = first` (iterador para `last`).

## Chamadas importantes
- `FUN_1005df70(ptr)`: provável liberação recursiva de subárvore (inferência).
- `FUN_1008cc5c(ptr)`: provável liberação/desalocação de nó (inferência).
- `FUN_1005e670(ptr)`: provável busca do nó mínimo em subárvore (inferência).
- `FUN_1005db70(&param_4, ptr)`: provável remoção de um único nó, com atualização da estrutura/iterador limite (inferência).

## Pseudocódigo limpo
```c
void TreeEraseRange(Container* self, Node** outIt, Node* first, Node* last)
{
    Node* header = self->header;          // self + 0x04
    Node* sentinel = DAT_1012bef4;
    Node* originalLast = last;

    // Caso especial: apagar todos os elementos
    if (self->size != 0 && first == header->left && last == header) {
        Node* node = header->parent;      // raiz
        if (node != sentinel) {
            do {
                DeleteSubtree(node->right); // inferência
                Node* left = node->left;
                FreeNode(node);             // inferência
                node = left;
            } while (node != sentinel);
        }
        header->parent = sentinel;
        self->size = 0;
        header->left = header;
        header->right = header;
        *outIt = header->left;            // end()
        return;
    }

    Node* it = first;
    while (it != originalLast) {
        Node* succ;

        if (it->right == sentinel) {
            Node* parent = it->parent;
            Node* x = it;

            if (x == parent->right) {
                do {
                    x = parent;
                    parent = x->parent;
                } while (x == parent->right);
            }
            succ = parent;                // pode ser header/sentinela (end)
        } else {
            succ = Minimum(it->right);    // inferência
        }

        EraseNode(&last, it);             // inferência
        it = succ;
    }

    *outIt = it;
}
```