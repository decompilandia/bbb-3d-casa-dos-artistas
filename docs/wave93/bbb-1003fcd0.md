# Relatório de tradução — `FUN_1003fcd0`

## Nome provável (inferência)
`PopHeapMaxByField230` / equivalente a `std::pop_heap` para heap máximo, usando o campo `+0x230` dos objetos apontados.

## Assinatura provável
```c
void PopHeapMax(void **heap, void *end);
```
- `heap` (`param_1`): ponteiro para o início de um array de ponteiros para objetos.
- `end` (`param_2`): ponteiro para uma posição após o último elemento do heap; o elemento em `end - 1` é usado como temporário/último elemento.

## O que a função faz
Implementa a remoção do topo de um heap máximo armazenado em um array de ponteiros. O topo antigo é movido para a posição final (`end - 1`), o último elemento é reinserido no heap e a propriedade de heap é restaurada por descida (`sift down`) e subida (`sift up`).

## Passo a passo
1. Salva em `iVar1` o ponteiro do último elemento: `*(param_2 - 4)`.
2. Sobrescreve essa última posição com o ponteiro da raiz: `*(param_2 - 4) = *param_1`.
3. Calcula o tamanho do heap após a remoção:
   - `iVar2 = (param_2 - param_1 - 4) / 4`.
4. Inicia a descida a partir da raiz:
   - índice do nó atual `iVar5 = 0`;
   - índice do filho direito candidato `iVar3 = 2`.
5. Enquanto `iVar3 < iVar2`:
   - escolhe o filho com maior valor no campo `+0x230`;
   - se o filho direito for menor que o esquerdo, escolhe o esquerdo;
   - move o filho escolhido para a posição do pai;
   - avança para esse filho.
6. Se restar apenas o filho esquerdo (`iVar3 == iVar2`):
   - move o filho esquerdo para a posição atual;
   - atualiza a posição de inserção.
7. Sobe o valor salvo (`iVar1`) a partir da posição final da descida:
   - calcula o pai `(iVar4 - 1) / 2`;
   - se o campo `+0x230` de `iVar1` for menor ou igual ao do pai, para;
   - caso contrário, move o pai para baixo e continua.
8. Escreve `iVar1` na posição final.

## Globais / estruturas
- Não há globais explícitas no trecho.
- `param_1` aponta para um array de ponteiros (`undefined4 *`), interpretado como `void **`.
- Os objetos apontados possuem um campo inteiro em offset `0x230` (`560` decimal), usado como chave de ordenação do heap.
- `param_2` é tratado como ponteiro de fim (`end`), não como índice.

## Chamadas importantes
- Nenhuma chamada de função no trecho.
- Apenas acessos de memória e comparações de inteiros.

## Pseudocódigo limpo
```c
void PopHeapMax(void **heap, void *end)
{
    void *saved_last = *(end - 1);   /* iVar1 */
    *(end - 1) = heap[0];            /* move raiz para o fim */

    size_t n = (end - heap) - 1;     /* iVar2 */
    size_t hole = 0;                 /* iVar5 / iVar4 */
    size_t right_child = 2;           /* iVar3 */

    /* sift down */
    while (right_child < n) {
        size_t chosen = right_child;

        /* escolhe o filho maior pelo campo +0x230 */
        if (heap[right_child]->field_230 < heap[right_child - 1]->field_230) {
            chosen = right_child - 1;
        }

        heap[hole] = heap[chosen];
        hole = chosen;
        right_child = chosen * 2 + 2;
    }

    if (right_child == n) {
        heap[hole] = heap[right_child - 1];
        hole = right_child - 1;
    }

    /* sift up do valor salvo */
    while (hole > 0) {
        size_t parent = (hole - 1) / 2;

        if (saved_last->field_230 <= heap[parent]->field_230) {
            break;
        }

        heap[hole] = heap[parent];
        hole = parent;
    }

    heap[hole] = saved_last;
}
```

> Observação: a identificação como heap máximo e o significado exato do campo `+0x230` são inferências baseadas no padrão de comparação e no layout observado.