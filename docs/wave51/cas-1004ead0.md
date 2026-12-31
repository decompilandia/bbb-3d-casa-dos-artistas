# Relatório de função decompilada

## Nome provável
`RBTree_ContainsUint` / `Tree_FindKeyUint` (inferência): verifica se uma chave `uint` existe em uma árvore binária balanceada (provavelmente red-black) global.

## Assinatura provável
```c
uint FUN_1004ead0(uint param_1);
```

- `param_1`: chave procurada.
- Retorno: `param_1` se a chave existir na árvore; caso contrário `0`.

## Globais e estruturas (offsets)

- `DAT_1012bc14`: ponteiro para nó-cabeçalho da árvore (inferência). O código usa `DAT_1012bc14[1]` como raiz.
- `DAT_1012bc24`: sentinela/`nil` da árvore (inferência).

Layout inferido de nó (offsets em bytes):

| Offset | Campo |
|---:|---|
| `+0` | filho esquerdo (`left`) |
| `+4` | pai (`parent`) |
| `+8` | filho direito (`right`) |
| `+12` | chave (`key`, `uint`) |

## Passo a passo

1. **Busca do limite superior (`upper bound`)**  
   Percorre a árvore a partir da raiz. Se `param_1 < nó->key`, desce à esquerda e marca o nó atual como candidato superior; caso contrário desce à direita. Ao final, `puVar1` aponta para o primeiro nó com chave maior que `param_1`, ou para o cabeçalho se não houver.

2. **Busca do limite inferior (`lower bound`)**  
   Percorre novamente a partir da raiz. Se `nó->key < param_1`, desce à direita; caso contrário desce à esquerda e marca o nó atual como candidato inferior. Ao final, `puVar4` aponta para o primeiro nó com chave maior ou igual a `param_1`, ou para o sentinela se não houver.

3. **Contagem de nós no intervalo**  
   Percorre sucessores in-order de `puVar4` até alcançar `puVar1`, incrementando `iVar3`. Isso conta nós cuja chave está no intervalo `[param_1, próximo maior que param_1)`, ou seja, nós com chave igual a `param_1`.

4. **Retorno**  
   Se `iVar3 != 0`, retorna `param_1`; caso contrário retorna `0`.

## Chamadas importantes
Nenhuma chamada de função externa. A função manipula apenas ponteiros da árvore.

## Pseudocódigo limpo

```c
uint FUN_1004ead0(uint key)
{
    Node *header = (Node *)DAT_1012bc14;
    Node *nil     = (Node *)DAT_1012bc24;

    Node *upper = header;          // primeiro nó com key > key
    Node *cur   = header->root;    // puVar4 inicial

    // Upper bound
    while (cur != nil) {
        if (key < cur->key) {
            cur = cur->left;
            upper = cur; // candidato anterior, ajustado na lógica original
        } else {
            cur = cur->right;
        }
    }

    // Lower bound
    cur = header->root;
    Node *lower = nil;             // primeiro nó com key >= key
    while (cur != nil) {
        if (cur->key < key) {
            cur = cur->right;
        } else {
            lower = cur;
            cur = cur->left;
        }
    }

    // Conta sucessores in-order de lower até upper
    int count = 0;
    Node *node = lower;

    while (node != upper) {
        Node *right = node->right;
        count++;

        if (right == nil) {
            Node *parent = node->parent;

            if (node == parent->right) {
                do {
                    node = parent;
                    parent = node->parent;
                } while (node == parent->right);
            }

            if (node->right != parent) {
                node = parent;
            }
        } else {
            Node *leftmost = right;
            while (leftmost->left != nil) {
                leftmost = leftmost->left;
            }
            node = leftmost;
        }
    }

    return (count != 0) ? key : 0;
}
```