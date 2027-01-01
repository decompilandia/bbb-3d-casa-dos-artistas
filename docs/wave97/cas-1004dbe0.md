# Relatório de função

## Nome provável
`ContarPassosEntreIteradoresDeArvore` (inferência), possivelmente distância entre iteradores de árvore ordenada/árvore rubro-negra.

## Assinatura observada
```c
void FUN_1004dbe0(undefined4 *param_1, undefined4 *param_2, int *param_3)
```

## Parâmetros
- `param_1`: ponteiro para nó inicial da travessia (iterador de entrada), não é alterado no chamador por valor, mas é avançado localmente.
- `param_2`: ponteiro para nó final/sentinel de parada.
- `param_3`: ponteiro para contador inteiro; é incrementado a cada passo da travessia.

## Comportamento passo a passo
1. Se `param_1 == param_2`, não faz nada.
2. Caso contrário, repete:
   - Incrementa `*param_3`.
   - Obtém o filho direito do nó atual: `param_1[2]`.
   - Se o filho direito for o sentinela global `DAT_1012bbb4`:
     - Sobe para o pai: `param_1[1]`.
     - Se o nó atual for filho direito do pai, sobe sucessivamente enquanto continuar sendo filho direito.
     - Ao sair dessa subida, se o filho direito do nó atual não for igual ao pai encontrado, avança para esse pai.
   - Caso contrário, desce para o filho direito e então segue sempre pelo filho esquerdo até o sentinela, chegando ao menor nó da subárvore direita.
   - Atualiza `param_1` para o sucessor em ordem.
3. Termina quando `param_1 == param_2`.

## Globais / estruturas (offsets)
- `DAT_1012bbb4`: sentinela global de fim de árvore (inferência).
- Estrutura de nó, inferida pelos offsets:
  - offset `0`: filho esquerdo (`left`)
  - offset `1`: pai (`parent`)
  - offset `2`: filho direito (`right`)
- `param_3`: contador externo de passos/distância.

## Chamadas importantes
- Nenhuma chamada de função interna observada.
- Apenas manipulação de ponteiros e do contador.

## Pseudocódigo limpo
```c
void contar_passos_entre_iteradores(Node *it, Node *end, int *count)
{
    if (it == end)
        return;

    do {
        (*count)++;

        Node *right = it->right; // offset 2

        if (right == SENTINEL) { // DAT_1012bbb4
            Node *parent = it->parent; // offset 1

            if (it == parent->right) { // offset 2
                do {
                    it = parent;
                    parent = it->parent; // offset 1
                } while (it == parent->right); // offset 2
            }

            if (it->right != parent) // offset 2
                it = parent;
        } else {
            Node *cur = right;
            while (cur->left != SENTINEL) // offset 0
                cur = cur->left; // offset 0
            it = cur;
        }
    } while (it != end);
}
```