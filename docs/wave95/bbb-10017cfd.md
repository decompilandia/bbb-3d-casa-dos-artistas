# Relatório de `FUN_10017cfd`

## Nome provável
Inserção/busca em árvore binária (provável `Tree::Insert` / equivalente a `std::_Tree::insert`), com retorno de nó e flag de inserção — **inferência**.

## Assinatura
```c
void __thiscall FUN_10017cfd(
    void *this,            // param_1
    undefined4 *param_2,   // saída: par (nó*, bool)
    uint *param_3          // ponteiro para chave uint
);
```

## Parâmetros
- `this` (`param_1`): objeto contêiner/árvore.
- `param_2`: ponteiro de saída para resultado; `param_2[0]` recebe ponteiro de nó e `*(unsigned char *)(param_2 + 1)` recebe flag de inserção/encontrado.
- `param_3`: ponteiro para a chave `uint` a inserir/buscar.

## Estruturas e offsets observados
- `this + 4`: ponteiro para nó-cabeçalho da árvore (`header`).
- `this + 8`: `char` de modo; `0` indica modo único (não permite duplicatas) — **inferência**.
- Nó-cabeçalho (`piVar1`):
  - `[0]`: ponteiro possivelmente para o nó mais à esquerda / início — **inferência**.
  - `[1]`: raiz da árvore (`_Parent` no padrão MSVC `_Tree`) — **inferência**.
- Nó da árvore (`piVar3`/`piVar4`):
  - `[0]`: filho esquerdo.
  - `[1]`: pai.
  - `[2]`: filho direito.
  - `[3]`: chave (`uint`).
- `DAT_100faad0`: nó sentinela/nil global usado como fim da travessia — **inferência**.

## Passo a passo
1. Carrega o cabeçalho da árvore em `this + 4`.
2. Inicia a travessia pela raiz, em `header[1]`.
3. Percorre a árvore comparando `*param_3` com a chave do nó atual:
   - se a chave procurada for menor, vai para o filho esquerdo;
   - caso contrário, vai para o filho direito.
4. Guarda o último nó visitado em `piVar3` e a direção da última comparação em `bVar5`.
5. Se `this + 8 == 0` (modo único):
   - se a última direção foi “esquerda” e o nó pai não é o nó inicial, ajusta para o predecessor via `FUN_100183ec()` — **inferência**;
   - se `*param_3 <= chave(piVar3)`, o elemento já existe:
     - escreve `piVar3` em `param_2[0]`;
     - escreve `0` na flag;
     - retorna.
6. Caso não exista ou não esteja em modo único, insere novo nó chamando `FUN_10018211(&param_3, nil, piVar3, param_3)`.
7. Escreve o nó retornado em `param_2[0]` e `1` na flag.

## Chamadas importantes
- `FUN_100183ec()`: provável ajuste de iterador/predecessor antes da verificação de duplicata — **inferência**.
- `FUN_10018211(...)`: provável inserção física do nó na árvore; retorna ponteiro para o nó/iterador inserido — **inferência**.

## Pseudocódigo limpo
```c
void TreeInsert(void *self, Node **outNode, unsigned char *outInserted, uint *keyPtr)
{
    Header *header = *(Header **)((char *)self + 4);
    Node *parent = header;
    Node *cur = header->root;          // header[1]
    bool wentLeft = true;

    while (cur != NIL_SENTINEL) {
        parent = cur;
        wentLeft = (*keyPtr < cur->key);
        if (wentLeft)
            cur = cur->left;
        else
            cur = cur->right;
    }

    if (*(char *)((char *)self + 8) == 0) { // modo único
        if (wentLeft) {
            if (parent != header->leftmost) { // inferência
                DecrementIteratorOrAdjust(parent); // FUN_100183ec
            }
        }
        if (*keyPtr <= parent->key) {
            *(unsigned char *)(outNode + 1) = 0; // flag no segundo dword
            *outNode = parent;
            return;
        }
    }

    Node **inserted = InsertNode(&keyPtr, NIL_SENTINEL, parent, keyPtr); // FUN_10018211
    *outNode = *inserted;
    *(unsigned char *)(outNode + 1) = 1;
}
```