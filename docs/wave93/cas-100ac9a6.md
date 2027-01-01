# Relatório de tradução — `FUN_100ac9a6`

## Nome provável
`Tree::insert` / inserção em árvore binária de busca balanceada (provável árvore vermelho-preta estilo STL `_Tree`), retornando par `(iterador, bool)` (inferência).

## Assinatura observada
```c
void __thiscall FUN_100ac9a6(
    int this,                 // objeto árvore/container
    undefined4 *param_2,      // saída: par (nó/iterador, bool inserido)
    int *param_3              // ponteiro para chave a inserir
);
```

## Parâmetros
- `this` (`param_1`): objeto contêiner/árvore.
- `param_2`: ponteiro de saída para um par. `*param_2` recebe o nó/iterador resultante; `*(param_2 + 1)` recebe byte booleano indicando se houve inserção.
- `param_3`: ponteiro para a chave (`int`) a ser inserida.

## Passo a passo
1. Obtém `piVar1 = *(int **)(this + 4)`, interpretado como nó-cabeça/sentinela da árvore.
2. Inicializa busca:
   - `piVar4 = piVar1` (nó pai/trailing);
   - `piVar5 = piVar1[1]` (provável raiz, já que `[1]` é o campo pai da cabeça) (inferência);
   - `bVar2 = true`.
3. Percorre a árvore enquanto `piVar5 != DAT_101337a8` (sentinela global nil) (inferência):
   - `bVar2 = *param_3 < piVar5[3]`;
   - `piVar4 = piVar5`;
   - se `bVar2` for verdadeiro, desce pela esquerda: `piVar5 = *piVar5`;
   - caso contrário, desce pela direita: `piVar5 = piVar5[2]`.
4. Ao final, `piVar4` é o pai onde a inserção ocorreria e `bVar2` indica se a última comparação foi “chave menor”.
5. Se `*(char *)(this + 8) == '\0'` (modo único, não multi, inferência):
   - Se a última busca foi para a esquerda (`bVar2 == true`):
     - Se `piVar4 == *piVar1` (provável nó mais à esquerda/cabeça), pula para inserção.
     - Caso contrário, chama `FUN_100accd5()` (auxiliar; no decompilado não há atribuição visível, provavelmente ajuste de predecessor/iterador) (inferência).
   - Se `*param_3 <= piVar4[3]`, considera chave já existente:
     - `*(param_2 + 1) = 0` (byte);
     - `*param_2 = piVar4`;
     - retorna sem inserir.
6. Caso contrário, ou se o modo permitir duplicatas, chama:
   ```c
   puVar3 = FUN_100acacd(&param_3, piVar5, piVar4, param_3);
   ```
   - `piVar5` é o nil onde a busca terminou;
   - `piVar4` é o pai de inserção;
   - retorna ponteiro para o nó/iterador inserido.
7. Preenche saída:
   - `*param_2 = *puVar3`;
   - `*(param_2 + 1) = 1` (byte), indicando inserção realizada.

## Globais e estruturas (offsets)
- `this + 4`: ponteiro para nó-cabeça/sentinela da árvore (`piVar1`).
- `this + 8`: `char` de modo; `0` = inserção única com verificação de duplicata; diferente de `0` = permite duplicatas (inferência).
- Nó da árvore, campos em `int`:
  - `[0]`: filho esquerdo;
  - `[1]`: pai; na cabeça, `[1]` aponta para a raiz (inferência);
  - `[2]`: filho direito;
  - `[3]`: chave (`int`).
- `DAT_101337a8`: sentinela global nil (inferência).
- `param_2 + 0`: saída do nó/iterador.
- `param_2 + 1`: byte booleano de inserção (escrito como `char` no início desse slot de 4 bytes).

## Chamadas importantes
- `FUN_100accd5()`: auxiliar chamada no caso de última descida à esquerda; no decompilado não aparece atribuição/argumento visível. Provável ajuste para predecessor/iterador ou operação auxiliar (inferência).
- `FUN_100acacd(&param_3, piVar5, piVar4, param_3)`: auxiliar de inserção/alocação/vinculação/rebalanceamento; retorna ponteiro para nó/iterador inserido (inferência).

## Pseudocódigo limpo
```c
void Tree::insert(int *outPair, int *keyPtr) {
    Node *head = this->head;          // this + 4
    Node *parent = head;
    Node *cur = head->parent;         // provável raiz
    bool wentLeft = true;

    while (cur != NIL) {
        wentLeft = (*keyPtr < cur->key);
        parent = cur;
        cur = wentLeft ? cur->left : cur->right;
    }

    if (this->uniqueMode == 0) {     // this + 8
        if (wentLeft) {
            if (parent != head->left) {
                auxAdjust(parent);    // FUN_100accd5, inferência
            }
        }
        if (*keyPtr <= parent->key) {
            outPair->first = parent;
            outPair->second = false;  // byte
            return;
        }
    }

    Node *inserted = insertNode(&keyPtr, cur, parent, keyPtr); // FUN_100acacd
    outPair->first = *inserted;
    outPair->second = true;           // byte
}
```