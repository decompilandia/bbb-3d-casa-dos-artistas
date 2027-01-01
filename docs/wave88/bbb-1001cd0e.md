# Relatório de função decompilada

## Nome provável
`EraseRange` / `erase` de um contêiner com lista encadeada (inferência).

## Assinatura observada
```c
void __thiscall FUN_1001cd0e(
    int param_1,              // this
    undefined4 *param_2,      // saída: iterador resultante
    int *param_3,             // iterador inicial
    int *param_4              // iterador final
);
```

## Parâmetros
- `param_1` (`this`): objeto contêiner.
- `param_2`: ponteiro para receber o iterador de retorno.
- `param_3`: início do intervalo a remover.
- `param_4`: fim do intervalo a remover.

## Passo a passo
1. `local_8 = param_1`.
2. Verifica se o contêiner está vazio (`*(param_1 + 0xc) == 0`) ou se o intervalo não corresponde exatamente ao intervalo completo do contêiner (`param_3 != primeiro nó` ou `param_4 != nó sentinela`).
3. Se for caso genérico:
   - Enquanto `param_3 != param_4`:
     - chama `FUN_1001d3f5()`;
     - chama `FUN_1001ce30(&local_8, param_3)`;
   - escreve `*param_2 = param_3`.
4. Se for remoção do intervalo completo:
   - obtém `piVar1 = *(param_1 + 4)` (nó sentinela/cabeçalho, inferência);
   - obtém `piVar2 = piVar1[1]`;
   - enquanto `piVar2 != DAT_100fad08`:
     - destrói o elemento em `piVar2[2]` via `FUN_1001d0c5`;
     - obtém próximo nó em `*piVar2`;
     - libera o nó via `FUN_10069565`;
     - avança `piVar2`;
   - redefine os campos do sentinela:
     - `sentinela[1] = DAT_100fad08`;
     - `count = 0`;
     - `sentinela[0] = sentinela`;
     - `sentinela[2] = sentinela`;
   - retorna `*param_2 = *sentinela`.

## Globais / estruturas (offsets)
- `this + 0x04`: ponteiro para nó sentinela/cabeçalho do contêiner (inferência).
- `this + 0x0c`: contador de elementos (inferência).
- Nó, offsets observados:
  - `nó + 0x00`: campo usado como próximo/anterior ou ponteiro de encadeamento (inferência).
  - `nó + 0x04`: campo usado para obter o primeiro nó real na limpeza completa (inferência).
  - `nó + 0x08`: campo associado ao elemento armazenado / metadado (inferência).
- `DAT_100fad08`: marcador global de fim/sentinela (inferência).
- `local_8`: cópia de `this`, usada como argumento auxiliar.

## Chamadas importantes
- `FUN_1001d3f5()`: auxiliar chamado antes de cada remoção no caminho genérico.
- `FUN_1001ce30(&local_8, param_3)`: remoção/avanço de elemento no caminho genérico.
- `FUN_1001d0c5(piVar2[2])`: destruição do valor armazenado no nó.
- `FUN_10069565(piVar2)`: liberação do nó.

## Pseudocódigo limpo
```c
void Container::EraseRange(Iterator* out, Iterator first, Iterator last) {
    Iterator* self = this;

    bool wholeContainer =
        (this->count == 0) ||
        (first != this->sentinel->firstNode) ||
        (last != this->sentinel);

    if (!wholeContainer) {
        while (first != last) {
            FUN_1001d3f5();
            FUN_1001ce30(self, first);
        }
        *out = first;
        return;
    }

    Node* sentinel = this->sentinel;
    Node* node = sentinel->field_04;

    if (node != GLOBAL_SENTINEL) {
        do {
            DestroyElement(node->field_08);
            Node* next = node->field_00;
            DeleteNode(node);
            node = next;
        } while (node != GLOBAL_SENTINEL);
    }

    sentinel->field_04 = GLOBAL_SENTINEL;
    this->count = 0;
    sentinel->field_00 = sentinel;
    sentinel->field_08 = sentinel;

    *out = sentinel->field_00;
}
```