# Relatório de `FUN_1001ac2b`

## Nome provável
Método de apagar um intervalo de lista ligada (`erase(first, last)`) — inferência.

## Assinatura (conforme decompilação)
`void __thiscall FUN_1001ac2b(int this, undefined4 *out, int *first, int *last)`

## Parâmetros
- `param_1` (`this`): objeto lista/container.
- `param_2` (`out`): ponteiro onde será escrito o iterador resultante.
- `param_3` (`first`): início do intervalo a apagar.
- `param_4` (`last`): fim do intervalo a apagar.

## Passo a passo
1. `local_8 = param_1`.
2. Se a lista estiver vazia (`this+0xc == 0`), ou `first` não for o primeiro elemento, ou `last` não for o sentinela/cabeça:
   - enquanto `first != last`:
     - chama `FUN_1001c4da()` (sem argumentos visíveis);
     - chama `FUN_1001b26f(&local_8, first)`;
   - escreve `*out = first` (valor final de `last`).
3. Caso contrário, o intervalo cobre toda a lista:
   - percorre a partir do último nó (`sentinela+0x4`);
   - para cada nó, chama `FUN_1001b504(nó+0x8)` para destruir/liberar o payload;
   - libera o próprio nó com `FUN_10069565`;
   - avança pelo campo `+0x0` até atingir `DAT_100facdc`;
   - zera o contador (`this+0xc = 0`);
   - ajusta os ponteiros do sentinela;
   - escreve `*out = sentinela->next` (lista vazia).

## Globais / estruturas (offsets)
- `this+0x4`: ponteiro para nó sentinela/cabeça — inferência.
- `this+0xc`: contador de elementos — inferência.
- sentinela `+0x0`: próximo / primeiro elemento — inferência.
- sentinela `+0x4`: anterior / último elemento — inferência.
- sentinela `+0x8`: campo ajustado para o próprio sentinela; em nós de elemento, `+0x8` é payload passado a `FUN_1001b504` — inferência.
- Nó: `[+0x0]` próximo, `[+0x4]` anterior, `[+0x8]` payload — inferência.
- `DAT_100facdc`: terminador/marcador global usado na limpeza total — inferência.

## Chamadas importantes
- `FUN_1001c4da()`: auxiliar sem argumentos visíveis; provável preparação/destruição do elemento corrente — inferência.
- `FUN_1001b26f(&local_8, first)`: apaga um nó e avança o iterador — inferência.
- `FUN_1001b504(ptr)`: destrói/libera o payload do nó.
- `FUN_10069565(ptr)`: libera o nó.

## Pseudocódigo limpo
```c
void erase_range(List *self, Iter *out, Node *first, Node *last)
{
    Node *head = self->head; // +0x4

    if (self->size == 0 || first != head->next || last != head) {
        while (first != last) {
            FUN_1001c4da();
            first = erase_one(self, first); // inferência: a decompilação não mostra a atribuição
        }
        *out = first;
    } else {
        Node *cur = head->prev; // +0x4

        if (cur != DAT_100facdc) {
            do {
                FUN_1001b504(cur->payload); // +0x8
                Node *nxt = cur->next;      // +0x0
                free_node(cur);
                cur = nxt;
            } while (nxt != DAT_100facdc);
        }

        head->prev = DAT_100facdc; // +0x4
        self->size = 0;            // +0xc
        head->next = head;         // +0x0
        head->field8 = head;       // +0x8
        *out = head->next;         // lista vazia
    }
}
```