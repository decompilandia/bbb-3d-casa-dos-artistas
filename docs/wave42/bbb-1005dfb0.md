# Relatório de tradução — `FUN_1005dfb0`

## Nome provável (inferência)
`Map/Tree::insert` ou `InsertUniqueOrAlways` — inserção/busca em árvore binária de busca (provavelmente rubro-negra) indexada por chave de 4 bytes, retornando par `{nó, inserido}`.

## Assinatura observada
```c
void __thiscall FUN_1005dfb0(
    int this,               // param_1
    undefined4 *out_pair,   // param_2
    byte *key               // param_3, chave de 4 bytes
);
```

## Parâmetros
- `this` (`param_1`): objeto contêiner/árvore.
- `param_2` (`out_pair`): saída com dois campos (inferência): ponteiro para nó + flag booleana de inserção.
- `param_3` (`key`): ponteiro para chave de 4 bytes a inserir/buscar.

## Passo a passo
1. Obtém a raiz/cabeçalho da árvore em `this + 4`.
2. Percorre a árvore comparando a chave informada (`param_3`) com a chave do nó (`nó + 12`), 4 bytes por vez.
3. Mantém `piVar2` como último nó visitado (candidato a pai) e `piVar3` como filho atual; para quando chega ao sentinela `DAT_100fdd40`.
4. Se `this + 8` for diferente de zero (inferência: modo que permite duplicatas), sempre insere novo nó via `FUN_1005e760` e retorna `inserido = true`.
5. Caso contrário (inferência: inserção única):
   - Se a última comparação indicou chave menor e o candidato for o nó mais à esquerda (`*header`), insere novo nó.
   - Se a última comparação indicou chave menor em outro caso, chama auxiliar `FUN_1005e9f0()` (inferência: ajuste/predecessor) e então compara a chave do candidato com a chave informada.
   - Se a chave do candidato for maior ou igual à chave informada, retorna o nó existente com `inserido = false`.
   - Caso contrário, insere novo nó e retorna `inserido = true`.

## Globais / estruturas (offsets observados)
- `DAT_100fdd40`: sentinela `nil` da árvore.
- `this + 4`: ponteiro para cabeçalho/raiz da árvore (inferência).
- `this + 8`: flag `char` (inferência: permite duplicatas / modo de inserção).
- Nó da árvore:
  - `+0`: filho esquerdo (`int *`)
  - `+4`: pai (`int *`)
  - `+8`: filho direito (`int *`)
  - `+12`: chave de 4 bytes
- `param_2` (inferência): estrutura de saída `{ nó*, bool inserido }`.
- `param_3`: buffer de chave de 4 bytes.

## Chamadas importantes
- `FUN_1005e760(&param_3, piVar3, piVar2, param_3)`: aloca/insere nó na árvore e retorna ponteiro para o novo nó (inferência).
- `FUN_1005e9f0()`: chamada auxiliar sem argumentos visíveis; provavelmente ajuste de predecessor/rebalanceamento/iterador (inferência).

## Pseudocódigo limpo
```c
void TreeInsert(void *self, Pair *out, byte *key) {
    Node *header = *(Node **)((char *)self + 4);
    Node *parent = header;
    Node *cur = header->parent; // raiz, inferência
    bool wentLeft = true;

    while (cur != NIL) {
        int cmp = Compare4Bytes(key, (byte *)(cur + 12)); // <0, 0, >0
        wentLeft = (cmp < 0);
        parent = cur;
        if (wentLeft)
            cur = cur->left;
        else
            cur = cur->right;
    }

    if (*((char *)self + 8) != 0) {
        // modo que sempre insere
        Node *inserted = InsertNode(self, &key, cur, parent, key); // inferência
        out->node = inserted;
        out->inserted = true;
        return;
    }

    if (wentLeft) {
        if (parent == header->left) { // nó mais à esquerda
            Node *inserted = InsertNode(self, &key, cur, parent, key);
            out->node = inserted;
            out->inserted = true;
            return;
        }
        AuxAdjust(self); // inferência
    }

    int cmpParent = Compare4Bytes((byte *)(parent + 12), key);
    if (cmpParent >= 0) {
        // chave já existe ou candidato não é menor
        out->node = parent;
        out->inserted = false;
        return;
    }

    Node *inserted = InsertNode(self, &key, cur, parent, key);
    out->node = inserted;
    out->inserted = true;
}
```