# Relatório de decompilação

## Nome provável (inferência)
`erase_range` / apagar intervalo de um container (possivelmente lista ligada), com otimização para apagar o container inteiro.

## Assinatura observada
```c
void __thiscall FUN_1001afab(
    int *this,              // param_1
    undefined4 *out_it,     // param_2
    int *first,             // param_3
    int *last               // param_4
);
```

## Parâmetros
- `this` (`param_1`): ponteiro para o container.
- `param_2`: ponteiro de saída para o iterador resultante.
- `param_3`: iterador de início do intervalo a apagar.
- `param_4`: iterador de fim do intervalo a apagar.

## Passo a passo
1. Guarda `this` em `local_8`.
2. Verifica se o intervalo corresponde ao container inteiro:
   - tamanho em `this+0xc` é zero; ou
   - `param_3` não é o primeiro elemento (`*(this+4)` no offset `0`); ou
   - `param_4` não é o marcador de fim (`*(this+4)`).
3. Se não for o caso completo:
   - repete enquanto `param_3 != param_4`;
   - chama `FUN_1001c5fa()` (inferência: preparação/limpeza auxiliar);
   - chama `FUN_1001bbb9(&local_8, param_3)` (inferência: apaga o elemento atual);
   - ao final, escreve `param_3` em `*param_2`.
4. Se for o caso completo:
   - percorre os nós a partir de `(*(this+4))[1]`;
   - para cada nó, chama `FUN_1001be4e(no[2])` (inferência: destrói o valor armazenado);
   - obtém o próximo nó via `*no`;
   - chama `FUN_10069565(no)` (inferência: libera o nó);
   - repete até atingir `DAT_100facec`;
   - reinicializa o container como vazio;
   - escreve o iterador de fim em `*param_2`.

## Globais e estruturas observadas
- `DAT_100facec`: marcador global de fim/terminador usado na travessia e reinicialização (inferência).
- `this + 0x04`: ponteiro para nó/cabeçalho principal do container (inferência).
- `this + 0x0c`: contador/tamanho do container (inferência).
- Nó/cabeçalho:
  - offset `+0x00`: ponteiro usado como início/primeiro nó (inferência).
  - offset `+0x04`: ponteiro usado na travessia de limpeza (inferência).
  - offset `+0x08`: campo usado como valor/dado do nó ou campo auxiliar (inferência).
- `local_8`: cópia local de `this`.

## Chamadas importantes
- `FUN_1001c5fa()`: chamada auxiliar sem argumentos visíveis (inferência).
- `FUN_1001bbb9(&local_8, param_3)`: apaga um elemento/avança o intervalo (inferência).
- `FUN_1001be4e(piVar2[2])`: destrói o valor do nó (inferência).
- `FUN_10069565(piVar2)`: libera o nó (inferência).

## Pseudocódigo limpo
```c
void Container_eraseRange(Container *self, Iter *out, Iter first, Iter last) {
    Iter *pSelf = &self; // local_8 = self

    int *header = self->header; // *(self + 4)

    int isWholeContainer =
        (self->size == 0) ||          // *(self + 0xc)
        (first != (Iter)header[0]) || // *(header + 0)
        (last != (Iter)header);       // header itself as end

    if (!isWholeContainer) {
        while (first != last) {
            aux_prepare();            // FUN_1001c5fa
            erase_one(pSelf, first);  // FUN_1001bbb9
        }
        *out = first;
    } else {
        Iter node = (Iter)header[1]; // *(header + 4)

        if (node != GLOBAL_END) {     // DAT_100facec
            do {
                destroy_value(node[2]); // FUN_1001be4e
                Iter next = (Iter)(*node); // node[0]
                free_node(node);           // FUN_10069565
                node = next;
            } while (node != GLOBAL_END);
        }

        header[1] = GLOBAL_END;       // *(header + 4)
        self->size = 0;               // *(self + 0xc)
        header[0] = header;           // *(header + 0)
        header[2] = header;           // *(header + 8)

        *out = (Iter)header[0];       // end iterator
    }
}
```