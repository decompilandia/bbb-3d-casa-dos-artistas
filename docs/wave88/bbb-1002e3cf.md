# Relatório de tradução — `FUN_1002e3cf`

## Nome provável (inferência)
`List_EraseRange` / rotina de remoção de intervalo de uma lista/container customizado.  
A função remove elementos no intervalo `[param_3, param_4)` e, se o intervalo cobrir toda a lista do início ao fim, usa um caminho otimizado de limpeza total.

## Assinatura observada
```c
void __thiscall FUN_1002e3cf(
    int *this,            // param_1
    undefined4 *param_2,  // saída: iterador resultante
    int *param_3,         // primeiro iterador a remover
    int *param_4          // iterador final/exclusivo
);
```

## Parâmetros
- `this` (`param_1`): objeto/container.
- `param_2`: ponteiro onde será escrito o iterador resultante.
- `param_3`: iterador inicial do intervalo a remover.
- `param_4`: iterador final/exclusivo do intervalo a remover.

## Estruturas e offsets observados
- `this + 0x04`: ponteiro para nó-cabeçalho/sentinel da lista (`header`).
- `this + 0x0c`: contador/tamanho da lista; comparado com `0`.
- `header + 0x00`: campo usado como próximo/primeiro nó em alguns pontos; após limpeza recebe `header`.
- `header + 0x04`: campo usado como primeiro nó no caminho de limpeza total; após limpeza recebe `DAT_100fb0b0`.
- `header + 0x08`: campo usado como terceiro ponteiro do cabeçalho; após limpeza recebe `header`.
- Nó da lista:
  - `node + 0x00`: próximo nó (`*node`), usado na travessia.
  - `node + 0x08`: payload/elemento do nó, passado para `FUN_1002e79a`.
- `DAT_100fb0b0`: sentinela global de lista vazia/fim (inferência).

## Passo a passo
1. Carrega `header = *(this + 4)`.
2. Verifica se é caso genérico:
   - `*(this + 0x0c) == 0`, ou
   - `param_3 != (int *)*header`, ou
   - `param_4 != header`.
3. Se for caso genérico:
   - Enquanto `param_3 != param_4`:
     - chama `FUN_1002eaca()` (função auxiliar desconhecida; pode ser validação/preparação, inferência);
     - chama `FUN_1002e505(&this, param_3)` (provável remoção de um elemento e avanço do iterador, inferência).
   - Escreve `*param_2 = param_3`.
4. Se for caso de limpeza total do intervalo inicial até o fim:
   - `node = header[1]` (primeiro nó real, inferência).
   - Se `node != DAT_100fb0b0`:
     - para cada nó:
       - chama `FUN_1002e79a(node[2])` (provável liberação/destruição do payload, inferência);
       - `next = *node`;
       - chama `FUN_10069565(node)` (provável liberação de memória do nó, inferência);
       - avança para `next`;
     - repete até `next == DAT_100fb0b0`.
   - Atualiza cabeçalho para estado vazio:
     - `header[1] = DAT_100fb0b0`;
     - `*(this + 0x0c) = 0`;
     - `*header = header`;
     - `header[2] = header`.
   - Escreve `*param_2 = *header` (que, após a atualização, vale `header`).

## Chamadas importantes
- `FUN_1002eaca()`: chamada auxiliar sem argumentos visíveis; função exata desconhecida (inferência: preparação/validação).
- `FUN_1002e505(&local_8, param_3)`: provável remoção de um elemento individual e atualização do iterador (inferência).
- `FUN_1002e79a(piVar2[2])`: provável destruição/liberação do payload do nó (inferência).
- `FUN_10069565(piVar2)`: provável liberação da memória do nó (inferência).

## Pseudocódigo limpo
```c
void List_EraseRange(List *self, Iterator *out, Iterator first, Iterator last)
{
    Node *header = self->header; // *(self + 4)

    // Caso genérico: não é remoção de toda a lista do início ao fim
    if (self->count == 0 ||
        first != (Iterator)header->firstNode ||   // *(header + 0)
        last != header)
    {
        while (first != last) {
            FUN_1002eaca();                 // auxiliar desconhecida
            FUN_1002e505(self, first);      // remove *first e avança first (inferência)
        }
        *out = first;
        return;
    }

    // Caso otimizado: limpa toda a lista
    Node *node = header->firstRealNode; // *(header + 4)
    if (node != GLOBAL_EMPTY_SENTINEL) { // DAT_100fb0b0
        do {
            FUN_1002e79a(node->payload);    // libera/destrói elemento
            Node *next = node->next;        // *(node + 0)
            FUN_10069565(node);             // libera nó
            node = next;
        } while (next != GLOBAL_EMPTY_SENTINEL);
    }

    header->firstRealNode = GLOBAL_EMPTY_SENTINEL; // *(header + 4)
    self->count = 0;                               // *(self + 0x0c)
    header->next = header;                          // *(header + 0)
    header->third = header;                        // *(header + 8)

    *out = header->next; // após atualização, equivale a header
}
```