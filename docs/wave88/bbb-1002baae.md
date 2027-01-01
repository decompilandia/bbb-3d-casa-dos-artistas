# Relatório de tradução — `FUN_1002baae`

## Nome provável
`EraseRange` / `ApagarIntervalo` de um container do tipo lista encadeada (inferência).

## Assinatura
```c
void __thiscall ApagarIntervalo(
    void *this,          // param_1
    void **outIterator,  // param_2
    void *first,         // param_3
    void *last           // param_4
);
```

## Parâmetros
- `this` (`param_1`): objeto container/lista.
- `outIterator` (`param_2`): ponteiro de saída para o iterador resultante.
- `first` (`param_3`): início do intervalo a remover.
- `last` (`param_4`): fim do intervalo a remover, provavelmente exclusivo (inferência).

## Comportamento passo a passo
1. Guarda `this` em `local_8`.
2. Verifica se o container está vazio (`this+0xc == 0`) ou se o intervalo não é exatamente `[begin, end)`.
3. Se for remoção parcial ou container vazio:
   - Repete enquanto `first != last`.
   - Chama `FUN_1002c8f1()` antes de cada remoção.
   - Chama `FUN_1002bd04(&local_8, first)` para remover/avançar o elemento atual.
   - Ao final, escreve `first` em `*outIterator`.
4. Se for remoção total (`first == begin` e `last == end` e container não vazio):
   - Percorre os nós a partir de `sentinela+0x4`.
   - Para cada nó:
     - Destrói/libera o payload em `nó+0x8` via `FUN_1002bf99`.
     - Avança para o próximo nó usando `nó+0x0`.
     - Libera o nó via `FUN_10069565`.
   - Reinicializa a sentinela:
     - `sentinela+0x4 = DAT_100faf78`
     - `this+0xc = 0`
     - `sentinela+0x0 = sentinela`
     - `sentinela+0x8 = sentinela`
   - Escreve o novo begin (`*sentinela`) em `*outIterator`.

## Globais e estruturas (offsets)
- `this+0x4`: ponteiro para nó sentinela/cabeça da lista (`S`).
- `this+0xc`: contador/tamanho da lista (inferência).
- `S+0x0`: ponteiro para o primeiro nó / `begin` (inferência).
- `S+0x4`: ponto de partida da liberação total; provável elo auxiliar da estrutura (inferência).
- `S+0x8`: redefinido para `S` no esvaziamento; provável elo reverso/último nó (inferência).
- `nó+0x0`: elo usado na travessia de liberação (inferência).
- `nó+0x8`: payload/objeto destruído por `FUN_1002bf99` (inferência).
- `DAT_100faf78`: sentinela global/fim de lista ou marcador de lista vazia (inferência).

## Chamadas importantes
- `FUN_1002c8f1()`: chamada antes de cada remoção parcial; função sem argumentos, provável preparação/invalidação interna (inferência).
- `FUN_1002bd04(&local_8, first)`: remove ou avança o elemento atual; a atualização explícita de `first` não aparece no decompilado, então assume-se atualização indireta (inferência).
- `FUN_1002bf99(nó+0x8)`: destrói/libera o payload do nó (inferência).
- `FUN_10069565(nó)`: libera a memória do nó (inferência).

## Pseudocódigo limpo
```c
void ApagarIntervalo(Container *self, Iterator *outIt, Iterator first, Iterator last)
{
    if (self->size == 0 ||
        first != self->sentinel->first ||
        last != self->sentinel) {

        while (first != last) {
            PrepararRemocao();                 // FUN_1002c8f1
            RemoverOuAvancar(self, first);     // FUN_1002bd04
        }

        *outIt = first;
        return;
    }

    // Remoção total
    Node *node = self->sentinel->aux;          // S+0x4
    while (node != DAT_100faf78) {
        DestruirPayload(node->payload);         // FUN_1002bf99(node+0x8)
        Node *next = node->link;               // node+0x0
        LiberarNo(node);                       // FUN_10069565
        node = next;
    }

    self->sentinel->aux = DAT_100faf78;        // S+0x4
    self->size = 0;                            // this+0xc
    self->sentinel->first = self->sentinel;    // S+0x0
    self->sentinel->reverse = self->sentinel;  // S+0x8

    *outIt = self->sentinel->first;            // begin vazio
}
```