# Relatório de `FUN_1005cbd0`

## Nome provável
`EraseRange` — remoção de intervalo `[first, last)` de um container ordenado (inferência).

## Assinatura provável
```c
void __thiscall EraseRange(Container* this,
                          Iterator* out_result,
                          Node* first,
                          Node* last);
```

## Parâmetros
- `param_1` (`this`): objeto container.
- `param_2`: ponteiro de saída onde será gravado o iterador resultante.
- `param_3`: iterador inicial do intervalo (`first`).
- `param_4`: iterador final exclusivo do intervalo (`last`).

## Passo a passo
1. Se o container não estiver vazio, `first` for o início (`*header`) e `last` for o fim (`header`), executa limpeza total:
   - percorre a partir da raiz seguindo o filho esquerdo;
   - para cada nó, libera a subárvore direita com `FUN_10059160`;
   - executa `FUN_10064520`;
   - libera o nó com `FUN_1008cc5c`;
   - zera o contador em `this+0xc`;
   - reconfigura o header como container vazio;
   - grava `*header` em `*param_2` e retorna.
2. Caso geral, enquanto `current != last`:
   - calcula o sucessor de `current`:
     - se `current->right != sentinel`, usa `FUN_1005e380(current->right)` para obter o mínimo da subárvore direita;
     - caso contrário, sobe pelos pais enquanto `current` for filho direito, com a checagem final mostrada no código;
   - apaga `current` com `FUN_10058d30(&last, current)`, atualizando `last` se necessário;
   - avança `current` para o sucessor calculado.
3. Ao terminar, grava `current` (equivalente a `last`) em `*param_2`.

## Globais e estruturas
- `DAT_1012bde8`: nó sentinela/global de fim (inferência).
- `this + 0x04`: ponteiro para o header do container.
- `this + 0x0c`: contador/quantidade de elementos.
- Estrutura de nó (inferência):
  - `+0x00`: filho esquerdo (`left`)
  - `+0x04`: pai (`parent`)
  - `+0x08`: filho direito (`right`)

## Chamadas importantes
- `FUN_10059160`: provável liberação/destruição de subárvore, chamada com o filho direito (inferência).
- `FUN_10064520`: rotina auxiliar sem argumentos visíveis no decompilado; provável limpeza/liberação associada ao nó atual (inferência).
- `FUN_1008cc5c`: provável liberação do nó (inferência).
- `FUN_1005e380`: provável busca do nó mínimo em uma subárvore, usada para calcular sucessor (inferência).
- `FUN_10058d30`: provável remoção de um nó individual e atualização de iteradores/fim (inferência).

## Pseudocódigo limpo
```c
void EraseRange(Container* self, Iterator* out, Node* first, Node* last)
{
    Node* header = self->header; // self + 0x04
    Node* sentinel = DAT_1012bde8;

    // Caso especial: apaga tudo
    if (self->count != 0 && first == header->left && last == header) {
        Node* cur = header->parent; // header + 0x04
        if (cur != sentinel) {
            do {
                DestroySubtree(cur->right); // FUN_10059160
                Node* next = cur->left;     // cur + 0x00
                CleanupNodeAux();           // FUN_10064520
                FreeNode(cur);             // FUN_1008cc5c
                cur = next;
            } while (cur != sentinel);
        }

        header->parent = sentinel; // header + 0x04
        self->count = 0;           // self + 0x0c
        header->left = header;     // header + 0x00
        header->right = header;    // header + 0x08

        *out = header->left;
        return;
    }

    Node* cur = first;
    Node* original_last = last;

    if (cur != last) {
        do {
            Node* succ;

            if (cur->right != sentinel) {
                succ = Minimum(cur->right); // FUN_1005e380
            } else {
                Node* p = cur->parent; // cur + 0x04
                Node* tmp = cur;

                if (tmp == p->right) { // p + 0x08
                    do {
                        tmp = p;
                        p = tmp->parent; // tmp + 0x04
                    } while (tmp == p->right); // p + 0x08
                }

                if (tmp->right != p) { // tmp + 0x08
                    // caminho equivalente ao label LAB_1005cc81
                }

                succ = p;
            }

            EraseOne(&last, cur); // FUN_10058d30
            cur = succ;
        } while (cur != original_last);
    }

    *out = cur;
}
```