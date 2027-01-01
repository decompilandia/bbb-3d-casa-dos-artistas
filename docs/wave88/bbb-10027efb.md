# Relatório de tradução da função `FUN_10027efb`

## Nome provável (inferência)

Método de apagar um intervalo de elementos de um container customizado, equivalente a algo como `erase(first, last)` / `remove_range`.

## Assinatura observada

```c
void __thiscall FUN_10027efb(
    int param_1,              // this / container
    undefined4 *param_2,      // saída: iterator/posição resultante
    int *param_3,             // início do intervalo
    int *param_4              // fim do intervalo
);
```

## Parâmetros

- `param_1` (`this`): ponteiro para o container.
- `param_2`: ponteiro para receber o resultado da operação (inferência: iterator de fim/posição após remoção).
- `param_3`: início do intervalo a remover.
- `param_4`: fim do intervalo a remover.

## Estruturas e offsets observados

### Container (`this`)

- `this + 0x04`: ponteiro para o nó/cabeçalho principal do container (`header`).
- `this + 0x0c`: contador/tamanho do container (inferência: `size`).

### Nó/cabeçalho (`header`, apontado por `this + 0x04`)

- `header + 0x00`: campo 0 do cabeçalho; usado como comparação com `param_3` para detectar início (`begin`) (inferência).
- `header + 0x04`: campo 1 do cabeçalho; usado como ponto de partida para liberação rápida de todos os nós.
- `header + 0x08`: campo 2 do cabeçalho; resetado para o próprio cabeçalho no caminho rápido.

### Nós liberados no caminho rápido

- `node + 0x00`: próximo nó no percurso de liberação (inferência).
- `node + 0x08`: valor/elemento passado para `FUN_10028b67` (inferência: destrutor/liberação do elemento).

### Global

- `DAT_100faefc`: sentinela global/nil usado como terminador do percurso de liberação (inferência).

## Lógica passo a passo

1. Guarda `this` em `local_8`.
2. Verifica se deve usar o caminho lento:
   - se `this->size == 0`;
   - ou se `param_3` não é igual ao campo 0 do cabeçalho (`begin`);
   - ou se `param_4` não é igual ao próprio cabeçalho (`end`).
3. Se alguma dessas condições for verdadeira, usa caminho lento:
   - enquanto `param_3 != param_4`:
     - chama `FUN_1002ac1c()` (inferência: validação/cheque auxiliar);
     - chama `FUN_100288d2(&local_8, param_3)` (inferência: remove/avança o elemento atual);
   - escreve `param_3` em `*param_2` como resultado.
4. Caso contrário, o intervalo cobre todo o container e usa caminho rápido:
   - obtém `node = header->campo1`;
   - se `node != DAT_100faefc`:
     - repete:
       - chama `FUN_10028b67(node->campo2)` (inferência: destrói/libera o valor do nó);
       - obtém `next = node->campo0`;
       - chama `FUN_10069565(node)` (inferência: libera o nó);
       - avança `node = next`;
     - até `next == DAT_100faefc`;
   - redefine `header->campo1 = DAT_100faefc`;
   - redefine `this->size = 0`;
   - redefine `header->campo0 = header`;
   - redefine `header->campo2 = header`;
   - escreve `*header` em `*param_2` como resultado (inferência: iterator de fim).

## Chamadas importantes

- `FUN_1002ac1c()`: chamada auxiliar sem argumentos no caminho lento (inferência: validação/debug).
- `FUN_100288d2(&local_8, param_3)`: chamada auxiliar no caminho lento (inferência: remoção/avanço de um elemento).
- `FUN_10028b67(piVar2[2])`: chamada sobre o campo 2 do nó (inferência: destrutor/liberação do valor armazenado).
- `FUN_10069565(piVar2)`: chamada sobre o nó (inferência: liberação do nó).

## Pseudocódigo limpo

```c
void Container::erase_range(Container *this, Iterator *out, Iterator first, Iterator last)
{
    Header *header = this->header; // this + 0x04

    // Caminho lento: intervalo parcial, container vazio, ou limites não cobrem tudo
    if (this->size == 0 || first != header->field0 || last != header) {
        while (first != last) {
            FUN_1002ac1c();                 // inferência: validação auxiliar
            FUN_100288d2(this, first);      // inferência: remove/avança elemento
        }
        *out = first;
        return;
    }

    // Caminho rápido: remove todos os elementos
    Node *node = header->field1;
    if (node != GLOBAL_NIL) {
        do {
            FUN_10028b67(node->field2);     // inferência: destrói/libera valor
            Node *next = node->field0;
            FUN_10069565(node);             // inferência: libera nó
            node = next;
        } while (next != GLOBAL_NIL);
    }

    header->field1 = GLOBAL_NIL;
    this->size = 0;
    header->field0 = header;
    header->field2 = header;

    *out = *header; // inferência: iterator de fim
}
```