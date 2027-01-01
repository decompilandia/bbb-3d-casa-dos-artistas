# Relatório de tradução — `FUN_1002bfd0`

## Nome provável
`EqualRangeByKey` / `FindLowerAndUpperBound` em árvore binária de busca (BST) associada a um contêiner/mapa (inferência).

## Parâmetros
- `this` (`param_1`): ponteiro para o objeto contêiner/árvore.
- `param_2`: ponteiro para array/saída de 2 ponteiros de nó (`int*`), onde serão escritos os limites inferior e superior.
- `param_3`: ponteiro para a chave de busca (`uint*`).

## Retorno
`void`. O resultado é escrito em `param_2`.

## Passo a passo
1. Obtém o nó-cabeçalho a partir de `this + 0x04`.
2. Obtém a raiz a partir de `cabeçalho + 0x04` (campo usado como ponteiro para a raiz).
3. Se a árvore não estiver vazia, faz uma primeira travessia para encontrar o primeiro nó com chave **maior** que `*param_3`:
   - se `chave_buscada < nó.chave`, o nó atual é candidato a limite superior e desce pela esquerda;
   - caso contrário, desce pela direita.
4. Se a árvore não estiver vazia, faz uma segunda travessia para encontrar o primeiro nó com chave **maior ou igual** a `*param_3`:
   - se `nó.chave < chave_buscada`, desce pela direita;
   - caso contrário, o nó atual é candidato a limite inferior e desce pela esquerda.
5. Escreve em `param_2[0]` o limite inferior (`>= chave`) e em `param_2[1]` o limite superior (`> chave`).
6. Se a árvore estiver vazia, ambos os resultados apontam para o cabeçalho/sentinel de fim (inferência).

## Globais / estruturas (offsets)
- `DAT_1012b75c`: sentinel global de fim/nil usado nas folhas e comparações (inferência).
- `this + 0x04`: ponteiro para nó-cabeçalho do contêiner (inferência).
- Nó, offset `+0x00`: filho esquerdo.
- Nó, offset `+0x04`: na travessia não é usado como filho; no cabeçalho funciona como ponteiro para a raiz; em nós comuns pode ser pai (inferência).
- Nó, offset `+0x08`: filho direito.
- Nó, offset `+0x0C`: chave (`uint`).
- `param_2[0]`: limite inferior (primeiro nó com chave `>= *param_3`).
- `param_2[1]`: limite superior (primeiro nó com chave `> *param_3`).

## Chamadas importantes
- Nenhuma chamada de função externa é feita; apenas acessos a memória e comparações.

## Pseudocódigo limpo

```c
void EqualRangeByKey(Container* self, Node** outPair, const uint* keyPtr)
{
    Node* header = self->header;          // self + 0x04
    Node* root   = header->root;          // header + 0x04
    Node* upper  = header;                // primeiro > chave
    Node* lower  = header;                // primeiro >= chave

    if (root != NIL) {
        Node* cur = root;
        while (cur != NIL) {
            if (*keyPtr < cur->key) {
                upper = cur;
                cur = cur->left;          // +0x00
            } else {
                cur = cur->right;         // +0x08
            }
        }
    }

    if (root != NIL) {
        Node* cur = root;
        while (cur != NIL) {
            if (cur->key < *keyPtr) {
                cur = cur->right;         // +0x08
            } else {
                lower = cur;
                cur = cur->left;          // +0x00
            }
        }
    }

    outPair[0] = lower;
    outPair[1] = upper;
}
```