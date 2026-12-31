# Relatório de tradução — `FUN_1000da1e`

## Nome provável
`RBTree_Erase` / remoção de nó em árvore rubro-negra (inferência).

## Parâmetros e contexto de chamada
A assinatura decompilada é `void FUN_1000da1e(void)`, mas a função usa `unaff_EBP` e acessa parâmetros na pilha:

- `this` / objeto árvore: recebido em `ECX`, salvo em `EBP-0x10` (inferência).
- `out`: `int **` em `EBP+8` — estrutura/iterador de saída.
- `nodeRef`: `int **` em `EBP+0xc` — referência ao nó a remover; o nó efetivo é `*nodeRef`.
- Retorno efetivo: `*out = nodeRef` (valor de `EBP+0xc`), ao final (inferência).

## Passo a passo
1. Chama `FUN_1007622c()` e salva `ECX` em `EBP-0x10` como `this`.
2. Obtém `z = *nodeRef` (`EBP+0xc`).
3. Chama `FUN_1000f3ea()`.
4. Usa `DAT_100fa970` como sentinela `NIL`.
5. Determina o nó a desligar (`y`) e seu filho substituto (`x`):
   - Se `z->left == NIL`: `y = z`, `x = z->right`.
   - Se `z->left != NIL` e `z->right != NIL`: procura o sucessor mais à esquerda em `z->right`; `y = sucessor`, `x = y->right`.
   - Caso contrário: `y = z`, `x = z->left`.
6. Chama `FUN_100694b4()`.
7. Se `y == z`, desliga `z` diretamente e atualiza cabeçalho da árvore (`header->parent/left/right`).
8. Se `y != z`, transplanta `y` para a posição de `z`, move `z` para a antiga posição de `y`, troca cores e prepara `z` para remoção.
9. Se a cor do nó removido for preta (`== 1`), executa rebalanceamento rubro-negro:
   - Identifica se `x` é filho esquerdo ou direito.
   - Trata irmão vermelho, rotações e recoloração.
   - Usa `FUN_1000ef0f` e `FUN_1000ef53` como rotações (inferência: esquerda/direita).
10. Ao final, marca `x` como preto, chama limpeza:
    - `FUN_10069550()`
    - `FUN_1000f685(nodeToDelete + 0xc)` — destrói valor no offset `+0xc`
    - `FUN_10069565(nodeToDelete)` — libera nó
11. Decrementa tamanho da árvore em `this+0xc`.
12. Define `*out = nodeRef`.
13. Restaura `ExceptionList`.

## Globais e estruturas (offsets observados)
### Global
- `DAT_100fa970`: sentinela `NIL` da árvore.

### Objeto árvore (`this`, `EBP-0x10`)
- `+4`: nó cabeçalho (`header`) (inferência).
- `+12` (`0xc`): contador/tamanho da árvore.

### Nó cabeçalho (`header`)
- `+0`: filho esquerdo (`left`, mínimo) (inferência).
- `+4`: pai (`parent`, raiz) (inferência).
- `+8`: filho direito (`right`, máximo) (inferência).

### Nó da árvore
- `+0`: filho esquerdo (`left`).
- `+4`: pai (`parent`).
- `+8`: filho direito (`right`).
- `+12` (`0xc`): valor/objeto destruído por `FUN_1000f685`.
- `+32` (`0x20`, índice 8): cor do nó (`0` vermelho, `1` preto) (inferência).

## Chamadas importantes
- `FUN_1007622c()`: prólogo/obtenção de `this` (