# Relatório de função decompilada

## Nome provável
`HeapPop` / extração da raiz de um heap binário (inferência). A função remove o elemento raiz de um heap armazenado em array, reorganiza a estrutura e decrementa o tamanho.

## Assinatura / parâmetros
```c
void __fastcall HeapPop(void *heapControl); // param_1
```
- `param_1`: ponteiro para estrutura de controle do heap (inferência).

## Visão geral
A função trata `param_1 + 4` como ponteiro para o array-base do heap e `param_1 + 8` como ponteiro de fim (um elemento após o último). Ela salva o último elemento, move a raiz para a posição final temporariamente, faz *sift-down* para preencher o buraco na raiz, depois faz *sift-up* para inserir o último elemento na posição correta. Ao final, decrementa o ponteiro de fim em 4 bytes.

## Passo a passo
1. Lê `base = *(param_1 + 4)` (array de ponteiros/elementos).
2. Lê `end = *(param_1 + 8)` (ponteiro de fim).
3. Salva `last = end[-1]`.
4. Escreve `end[-1] = base[0]`, preservando temporariamente a raiz na última posição.
5. Calcula `countMinus1 = ((end - base) / 4) - 1`.
6. Inicializa `hole = 0`, `rightChild = 2`.
7. Enquanto `rightChild < countMinus1`, compara dois filhos por meio de chamadas auxiliares e promove o filho escolhido para `base[hole]`.
8. Se `rightChild == countMinus1`, promove o filho restante `base[rightChild - 1]` para `base[hole]`.
9. Enquanto `hole > 0`, compara o pai `base[(hole - 1) / 2]` com `last` usando `FUN_1003dbc0`.
10. Se o comparador retornar verdadeiro, move o pai para baixo e sobe o buraco.
11. Caso contrário, interrompe o *sift-up*.
12. Escreve `last` na posição final do buraco.
13. Atualiza `*(param_1 + 8) -= 4`.

## Estruturas / offsets
- `param_1 + 0x00`: não usado nesta função (inferência: pode ser cabeçalho/objeto).
- `param_1 + 0x04`: ponteiro para array-base do heap (`undefined4 **`).
- `param_1 + 0x08`: ponteiro de fim do heap, decrementado em 4 ao final.
- Elementos do array: ponteiros/valores de 4 bytes.
- Objetos referenciados: campo em `+0x24` é lido por `FUN_1000b168` (inferência: chave de ordenação do heap).

## Chamadas importantes
- `FUN_10047610()`: chamada sem argumentos; retorna um inteiro usado como base para leitura do campo `+0x24` (inferência: auxiliar/iterador/global).
- `FUN_1000b168(ptr)`: lê/retorna valor float associado ao endereço `ptr`, usado na comparação dos filhos.
- `FUN_1003dbc0(a, b)`: comparador entre elementos do heap; retorna caractere/booleano que define se o pai deve ser movido para baixo durante o *sift-up*.

## Pseudocódigo limpo
```c
void __fastcall HeapPop(void *heapControl)
{
    void **base = *(void ***)(heapControl + 4);
    void **end  = *(void ***)(heapControl + 8);

    void *last = end[-1];
    end[-1] = base[0]; // preserva raiz temporariamente

    int countMinus1 = ((char *)end - (char *)base) / 4 - 1;

    int hole = 0;
    int rightChild = 2;

    if (rightChild < countMinus1) {
        do {
            int a = FUN_10047610();
            float keyA = (float)FUN_1000b168(a + 0x24);

            int b = FUN_10047610();
            float keyB = (float)FUN_1000b168(b + 0x24);

            int chosen = rightChild;
            if (keyA < keyB) {
                chosen = rightChild - 1;
            }

            base[hole] = base[chosen];
            rightChild = chosen * 2 + 2;
            hole = chosen;
        } while (rightChild < countMinus1);
    }

    if (rightChild == countMinus1) {
        base[hole] = base[rightChild - 1];
        hole = rightChild - 1;
    }

    while (hole > 0) {
        int parent = (hole - 1) / 2;

        if (!FUN_1003dbc0(base[parent], last)) {
            break;
        }

        base[hole] = base[parent];
        hole = parent;
    }

    base[hole] = last;
    *(void **)(heapControl + 8) = end - 1;
}
```