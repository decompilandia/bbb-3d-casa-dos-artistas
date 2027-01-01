# Relatório de função decompilada

## Nome provável
`InserirOuLocalizarChave` em estrutura de árvore binária de busca (inferência: comportamento de `insert`/`lower_bound` de mapa/multimapa, possivelmente STL `_Tree`).

## Assinatura inferida
```c
void __thiscall InserirOuLocalizarChave(
    Container* this,      // param_1
    PairIterBool* out,    // param_2
    uint* keyPtr          // param_3
);
```

## Parâmetros
- `param_1` (`this`): ponteiro para o contêiner/árvore.
- `param_2`: ponteiro de saída para par `{ iterador, bool inserido }`.
- `param_3`: ponteiro para a chave (`uint`) a inserir/localizar.

## Passo a passo
1. Obtém a cabeça/sentinela da árvore em `this + 4`.
2. Inicia a busca pela raiz, obtida como `cabeça[1]` (inferência: campo pai da cabeça).
3. Percorre a árvore até o sentinela global `DAT_100facec`, comparando `*keyPtr` com a chave do nó atual (`nó[3]`).
4. Se a chave for menor, desce pelo filho esquerdo (`nó[0]`); caso contrário, desce pelo filho direito (`nó[2]`).
5. Guarda o último nó visitado como `parent` e o resultado da última comparação em `wentLeft`.
6. Se `this + 8 == 0` (inferência: modo de chaves únicas), tenta evitar duplicata:
   - Se a última descida foi para a esquerda e `parent` não é o nó mais à esquerda da cabeça, chama `FUN_1001c444()` (inferência: ajusta para predecessor).
   - Se `*keyPtr <= parent->key`, considera chave já existente: retorna `parent` com `inserido = false`.
7. Caso contrário, ou se duplicatas forem permitidas, chama `FUN_1001bf0d(...)` para inserir/alocar nó.
8. Preenche a saída com o iterador retornado e `inserido = true`.

## Globais / estruturas / offsets
### Contêiner (`this`)
- `+4`: ponteiro para cabeça/sentinela da árvore (inferência).
- `+8`: `char` de modo (inferência: `0` = chaves únicas; diferente de `0` = permite duplicatas).

### Nó da árvore (`int*`)
- offset `0`: filho esquerdo.
- offset `4`: pai.
- offset `8`: filho direito.
- offset `12`: chave (`uint`).

### Saída (`param_2`)
- offset `0`: iterador (`undefined4*`).
- offset `4`: booleano `inserido` (escrito como byte).

### Global
- `DAT_100facec`: sentinela nil global da árvore (inferência).

## Chamadas importantes
- `FUN_1001c444()`: chamada sem argumentos visíveis no decompilado; inferência de ajuste de iterador/predecessor no caso de busca à esquerda.
- `FUN_1001bf0d(&param_3, piVar4, piVar3, param_3)`: inferência de função de inserção/alocação de nó; retorna ponteiro para iterador.

## Pseudocódigo limpo
```c
void InserirOuLocalizarChave(Container* self, PairIterBool* out, uint* keyPtr)
{
    Node* head = self->head;          // self + 4
    Node* parent = head;
    Node* cur = head->parent;         // head + 4 (inferência)
    bool wentLeft = true;

    while (cur != NIL_GLOBAL) {       // DAT_100facec
        wentLeft = (*keyPtr < cur->key);
        parent = cur;
        cur = wentLeft ? cur->left : cur->right;
    }

    if (self->uniqueMode == 0) {     // self + 8
        if (wentLeft) {
            if (parent != head->left) {
                AjustarPredecessor(); // FUN_1001c444, inferência
            }
        }
        if (*keyPtr <= parent->key) {
            out->iterator = parent;
            out->inserted = false;
            return;
        }
    }

    Iter* it = InserirNo(&keyPtr, cur, parent, keyPtr); // FUN_1001bf0d
    out->iterator = *it;
    out->inserted = true;
}
```