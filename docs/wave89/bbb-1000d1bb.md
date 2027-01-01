# FUN_1000d1bb — provável remoção de intervalo (`erase(first, last)`) de container encadeado

## Assinatura provável

```c
void __thiscall FUN_1000d1bb(
    void *this,            // param_1
    iterator *out_it,      // param_2
    iterator first,         // param_3
    iterator last          // param_4
);
```

- `this` (`param_1`): objeto container.
- `param_2`: ponteiro de saída para o iterador resultante.
- `param_3`: início do intervalo a remover.
- `param_4`: fim do intervalo a remover.

## Comportamento passo a passo

1. Lê o estado do container em `this + 0x0C` e o ponteiro de cabeça/sentinela em `this + 0x04`.
2. Se o container não estiver no caso especial de remoção total (`this + 0x0C == 0`, ou `param_3` não é o primeiro elemento, ou `param_4` não é o sentinela/fim), entra no caminho genérico:
   - Enquanto `param_3 != param_4`:
     - chama `FUN_1000f4b0()` (auxiliar não identificada; provável preparação/avanço de iteração);
     - chama `FUN_1000e0ec(&local_this, param_3)` (auxiliar não identificada; provável remoção do nó atual e avanço do iterador).
   - Escreve `param_3` em `*param_2` como iterador resultante.
3. Caso contrário, trata como remoção de todos os elementos:
   - Obtém o primeiro nó via `sentinela[1]` (inferência de layout).
   - Enquanto esse nó não for o terminador global `DAT_100fa980`:
     - destrói o valor do nó com `FUN_1000e381(no[2])`;
     - avança para o próximo nó via `no[0]`;
     - libera o nó com `FUN_10069565(no)`.
   - Reinicializa o container como vazio:
     - `sentinela[1] = DAT_100fa980`;
     - `this + 0x0C = 0`;
     - `sentinela[0] = sentinela`;
     - `sentinela[2] = sentinela`.
   - Escreve `sentinela[0]` (após limpeza, equivalente ao sentinela) em `*param_2`.

## Globais e estruturas (offsets)

- `this + 0x04`: ponteiro para cabeça/sentinela do container (inferência).
- `this + 0x0C`: contador, tamanho ou flag de estado; zerado na limpeza total (inferência).
- Nó/estrutura apontada por `this + 0x04`:
  - offset `+0x00`: elo de travessia usado para avançar entre nós (inferência).
  - offset `+0x04`: campo usado para obter o primeiro nó na limpeza total (inferência).
  - offset `+0x08`: valor/elemento destruído por `FUN_1000e381` (inferência).
- `DAT_100fa980`: terminador global/sentinela compartilhado usado como fim da travessia (inferência).

## Chamadas importantes

- `FUN_1000f4b0()`: auxiliar não identificada; chamada antes de cada remoção no caminho genérico.
- `FUN_1000e0ec(&local_this, param_3)`: auxiliar não identificada; provável remoção do nó indicado por `param_3` e atualização do iterador.
- `FUN_1000e381(no[2])`: destrutor/liberação do valor armazenado no nó.
- `FUN_10069565(no)`: liberação do nó.

## Pseudocódigo limpo

```c
void Container::erase_range(iterator *out_it, iterator first, iterator last)
{
    Node *head = this->head; // this + 0x04, inferência

    // Caso genérico: não é remoção total do intervalo [begin, end)
    if (this->state_or_size == 0 ||   // this + 0x0C, inferência
        first != (iterator)head[0] ||  // inferência de layout
        last != head)                  // inferência
    {
        while (first != last)
        {
            aux_prepare_or_advance();   // FUN_1000f4b0
            aux_erase_one(this, first); // FUN_1000e0ec
        }
        *out_it = first;
        return;
    }

    // Caso especial: limpar todos os nós
    Node *node = head[1]; // inferência de layout
    while (node != GLOBAL_SENTINEL) // DAT_100fa980, inferência
    {
        destroy_value(node->value); // FUN_1000e381(node[2])
        Node *next = node->next;   // inferência: node[0]
        free_node(node);           // FUN_10069565
        node = next;
    }

    head[1] = GLOBAL_SENTINEL;     // inferência
    this->state_or_size = 0;       // this + 0x0C
    head[0] = head;                // inferência
    head[2] = head;                // inferência

    *out_it = head[0];
}
```