# Relatório de tradução — `FUN_1001adeb`

## Nome provável (inferência)
`erase_range` / `apagar_intervalo` de um contêiner/lista: remove elementos no intervalo `[param_3, param_4)` e devolve o iterador resultante em `*param_2`.

## Assinatura observada
```c
void __thiscall FUN_1001adeb(
    int param_1,            // this: contêiner/lista
    undefined4 *param_2,    // saída: iterador resultante
    int *param_3,           // início do intervalo
    int *param_4            // fim do intervalo
);
```

## Parâmetros
- `param_1` (`this`): objeto contêiner/lista.
- `param_2`: ponteiro de saída onde será escrito o iterador resultante.
- `param_3`: iterador de início do intervalo a apagar.
- `param_4`: iterador de fim do intervalo a apagar.

## Passo a passo
1. Guarda `param_1` em `local_8`.
2. Verifica se o intervalo é o intervalo completo do contêiner:
   - `*(param_1 + 0xc) == 0`, ou
   - `param_3 != *( *(param_1 + 4) + 0 )`, ou
   - `param_4 != *(param_1 + 4)`.
3. Se alguma dessas condições for verdadeira, apaga elemento por elemento:
   - enquanto `param_3 != param_4`:
     - chama `FUN_1001c56a()`;
     - chama `FUN_1001b714(&local_8, param_3)`;
   - escreve `param_3` em `*param_2`.
4. Caso contrário, o intervalo cobre todos os elementos:
   - obtém o cabeçalho/sentinela em `piVar1 = *(param_1 + 4)`;
   - inicia em `piVar2 = piVar1[1]`;
   - se `piVar2 != DAT_100face4`, percorre a cadeia:
     - chama `FUN_1001b9a9(piVar2[2])` para limpar/processar o dado do nó;
     - obtém o próximo nó via `piVar1 = *piVar2`;
     - chama `FUN_10069565(piVar2)` para liberar o nó;
     - avança `piVar2 = piVar1`;
     - repete até `piVar1 == DAT_100face4`;
   - zera o contador: `*(param_1 + 0xc) = 0`;
   - reconfigura o sentinela:
     - `*(param_1 + 4) + 4 = DAT_100face4`;
     - `*(param_1 + 4) + 0 = *(param_1 + 4)`;
     - `*(param_1 + 4) + 8 = *(param_1 + 4)`;
   - escreve `*(*(param_1 + 4))` em `*param_2`.
5. Retorna.

## Globais e estruturas (offsets observados)
- `this + 0x04`: ponteiro para cabeçalho/sentinela do contêiner.
- `this + 0x0c`: contador/tamanho ou indicador de não-vazio (inferência).
- `header + 0x00`: primeiro nó / iterador de início (observado).
- `header + 0x04`: ponteiro usado como início da cadeia de liberação (inferência: pode ser último nó ou elo auxiliar).
- `header + 0x08`: campo reconfigurado para o próprio sentinela após limpeza (inferência).
- `nó + 0x00`: próximo/anterior elo na cadeia de liberação, usado por `*piVar2` (observado).
- `nó + 0x08`: dado do nó, passado a `FUN_1001b9a9` (observado).
- `DAT_100face4`: marcador sentinela global/fim de cadeia (inferência).

## Chamadas importantes
- `FUN_1001c56a()`: rotina auxiliar sem argumentos visíveis; provável limpeza/destruição associada ao elemento (inferência).
- `FUN_1001b714(&local_8, param_3)`: provável remoção de um único elemento e avanço do iterador (inferência).
- `FUN_1001b9a9(piVar2[2])`: provável destruição/limpeza do dado armazenado no nó (inferência).
- `FUN_10069565(piVar2)`: provável liberação/deleção do nó (inferência).

## Pseudocódigo limpo
```c
void Container::erase_range(Container* this, Iterator* out, Iterator first, Iterator last)
{
    Container* self = this;

    if (this->count == 0 ||
        first != this->header->first ||
        last != this->header) {
        while (first != last) {
            FUN_1001c56a();
            FUN_1001b714(&self, first);
        }
        *out = first;
        return;
    }

    Node* header = this->header;
    Node* node = header->release_chain;

    if (node != GLOBAL_SENTINEL_100face4) {
        do {
            FUN_1001b9a9(node->data);
            Node* next = *node;
            FUN_10069565(node);
            node = next;
        } while (next != GLOBAL_SENTINEL_100face4);
    }

    this->count = 0;
    header->release_chain = GLOBAL_SENTINEL_100face4;
    header->first = header;
    header->field_8 = header;

    *out = header->first;
}
```