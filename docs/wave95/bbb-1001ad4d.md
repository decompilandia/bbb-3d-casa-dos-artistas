# Relatório de tradução — `FUN_1001ad4d`

## Nome provável (inferência)
Inserção em árvore binária de busca / contêiner associativo com chave `uint`, retornando par `(iterador, bool)` indicando se houve inserção nova.

## Assinatura observada
```c
void __thiscall FUN_1001ad4d(
    void *this,              // param_1: contêiner/árvore
    undefined4 *param_2,     // saída: par {nó*, bool}
    uint *param_3            // ponteiro para chave a inserir/buscar
);
```

## Passo a passo
1. Inicializa `bVar5 = true`.
2. Obtém o nó-cabeçalho da árvore em `this + 4`.
3. Começa a travessia pela raiz, armazenada em `header[1]`.
4. Percorre a árvore até encontrar o sentinela `DAT_100face4`:
   - compara a chave `*param_3` com a chave do nó atual, em `nó[3]`;
   - se a chave for menor, vai para o filho esquerdo `*nó`;
   - caso contrário, vai para o filho direito `nó[2]`;
   - guarda o último nó visitado em `piVar3`.
5. Se `this + 8` for zero (inferência: modo de chaves únicas), tenta detectar chave já existente:
   - se a última direção foi para a esquerda (`bVar5 == true`):
     - se `piVar3` não for o nó referenciado por `*header`, chama `FUN_1001c37e()` (inferência: ajuste para predecessor/iterador anterior);
   - se `*param_3 <= piVar3[3]`, considera chave existente:
     - escreve `param_2[0] = piVar3`;
     - escreve `param_2[1] = false`;
     - retorna sem inserir.
6. Caso contrário, ou se não for modo de chaves únicas, chama `FUN_1001ba68(&param_3, sentinela, piVar3, param_3)` (inferência: inserção/alocação/rebalanceamento).
7. Escreve o nó retornado em `param_2[0]` e `param_2[1] = true`.

## Globais / estruturas (offsets)
- `this + 4`: ponteiro para nó-cabeçalho da árvore (inferência).
  - `header[0]`: referência usada na comparação com `piVar3` (inferência: mínimo/extremo esquerdo ou nó sentinela associado).
  - `header[1]`: raiz da árvore.
  - `header[2]`: não usado diretamente nesta função (inferência: máximo/extremo direito).
- `this + 8`: flag de comportamento (inferência: `0` = chaves únicas; outro valor = permite duplicatas ou modo alternativo).
- `DAT_100face4`: sentinela `nil` da árvore.
- Nó da árvore:
  - `nó[0]` (offset 0): filho esquerdo.
  - `nó[1]` (offset 4): não usado diretamente aqui (inferência: pai).
  - `nó[2]` (offset 8): filho direito.
  - `nó[3]` (offset 12): chave `uint`.
- `param_2`:
  - `param_2[0]`: ponteiro/iterador para nó resultante.
  - `param_2[1]`: byte booleano indicando inserção nova (`1`) ou chave já existente (`0`).

## Chamadas importantes
- `FUN_1001c37e()`: chamada sem argumentos visíveis no decompilado (inferência: ajuste de iterador/predecessor antes da verificação de duplicata).
- `FUN_1001ba68(&param_3, piVar4, piVar3, param_3)`: chamada de inserção/alocação/rebalanceamento (inferência), retornando ponteiro para nó/iterador.

## Pseudocódigo limpo
```c
void Container::insert_or_find(void *this, Pair<Node*, bool> *out, uint *keyPtr) {
    bool wentLeft = true;
    Node **header = *(Node ***)(this + 4);
    Node *parent = header;
    Node *cur = header[1]; // raiz

    while (cur != NIL_SENTINEL) {
        wentLeft = (*keyPtr < cur->key);
        parent = cur;
        cur = wentLeft ? cur->left : cur->right;
    }

    if (*(char *)(this + 8) == 0) { // modo de chaves únicas (inferência)
        if (wentLeft) {
            if (parent != header[0]) {
                decrement_iterator_or_predecessor(); // inferência
            }
        }
        if (*keyPtr <= parent->key) {
            out->node = parent;
            out->inserted = false;
            return;
        }
    }

    Node **inserted = insert_node(&keyPtr, NIL_SENTINEL, parent, keyPtr); // inferência
    out->node = *inserted;
    out->inserted = true;
}
```