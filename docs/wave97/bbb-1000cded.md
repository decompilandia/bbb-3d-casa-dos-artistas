# Relatório de tradução — `FUN_1000cded`

## Nome provável (inferência)
`TreeInsert` / inserção em árvore binária de busca (possivelmente `std::map`/`std::set` ou contêiner equivalente), retornando par `(iterador, inserido)`.

## Assinatura
```c
void __thiscall TreeInsert(
    void *this,          // param_1: contêiner/árvore
    void **outPair,      // param_2: saída [0]=nó/iterador, [1]=bool inserido
    uint *keyPtr         // param_3: ponteiro para chave/valor a inserir
);
```

## Parâmetros
- `param_1` (`this`): objeto contêiner; contém ponteiro para cabeçalho da árvore em `+4` e flag de modo em `+8`.
- `param_2`: ponteiro para estrutura de saída de 2 campos: ponteiro para nó e byte booleano.
- `param_3`: ponteiro para a chave (`uint`) usada na busca/inserção.

## Passo a passo
1. Carrega o cabeçalho da árvore: `header = *(int **)(this + 4)`.
2. Inicia a busca pela raiz: `root = header[1]`.
3. Percorre a árvore até o sentinela `DAT_100fa968`:
   - compara `*keyPtr` com `node[3]` (chave do nó);
   - se `*keyPtr < node[3]`, vai para filho esquerdo `node[0]`;
   - caso contrário, vai para filho direito `node[2]`;
   - `bVar5` registra se o último passo foi para a esquerda.
4. Ao sair do laço, `piVar3` é o nó pai candidato à inserção.
5. Se `*(char *)(this + 8) == 0` (modo de chaves únicas, inferência):
   - se o último passo foi para a esquerda e `piVar3` não é o primeiro nó (`header[0]`), chama `FUN_1000eed3()` para obter o predecessor;
   - se `*keyPtr <= piVar3[3]`, a chave já existe: retorna o nó existente com `inserido = false`.
6. Caso contrário, ou se o modo permitir duplicatas, chama `FUN_1000d8cd(...)` para criar/vincular o novo nó.
7. Preenche a saída:
   - `outPair[0] = nó retornado`;
   - `outPair[1] = true` (inserido).

## Globais / estruturas (offsets)
- `this + 4`: ponteiro para cabeçalho da árvore.
- `header + 0` (`piVar1[0]`): ponteiro para o primeiro nó / limite esquerdo (usado na comparação com `piVar3`).
- `header + 4` (`piVar1[1]`): raiz da árvore.
- `nó + 0`: filho esquerdo.
- `nó + 8` (`índice 2`): filho direito.
- `nó + 12` (`índice 3`): chave (`uint`).
- `this + 8`: flag `char`; `0` indica modo de chaves únicas (inferência).
- `DAT_100fa968`: sentinela/fim da árvore.
- `param_2[0]`: ponteiro para nó/iterador.
- `param_2[1]`: byte booleano de inserção.

## Chamadas importantes
- `FUN_1000eed3()`: obtém predecessor/decrementa iterador (inferência).
- `FUN_1000d8cd(&param_3, piVar4, piVar3, param_3)`: cria/vincula/insere o novo nó e retorna ponteiro para ele (inferência).

## Pseudocódigo limpo
```c
void TreeInsert(void *self, void **outPair, uint *keyPtr)
{
    int **header = *(int ***)((char *)self + 4);
    int *parent = (int *)header;
    int *node = (int *)header[1];   // raiz
    bool wentLeft = true;

    while (node != (int *)DAT_100fa968) {
        wentLeft = (*keyPtr < (uint)node[3]);
        parent = node;
        if (wentLeft)
            node = (int *)node[0];  // esquerda
        else
            node = (int *)node[2];  // direita
    }

    if (*(char *)((char *)self + 8) == 0) { // modo único (inferência)
        if (wentLeft) {
            if (parent == (int *)header[0])
                goto insert;
            FUN_1000eed3(); // predecessor (inferência)
        }
        if (*keyPtr <= (uint)parent[3]) {
            outPair[1] = (void *)0; // false
            outPair[0] = parent;
            return;
        }
    }

insert:
    {
        void **created = (void **)FUN_1000d8cd(&keyPtr, node, parent, keyPtr);
        outPair[0] = *created;
        outPair[1] = (void *)1; // true
    }
}
```