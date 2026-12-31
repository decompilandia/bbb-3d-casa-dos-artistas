# Relatório de função decompilada

## Nome provável
`InserirNoArvoreRubroNegra` (inferência: rotina de inserção com rebalanceamento de árvore rubro-negra).

## Assinatura provável
```c
void InserirNoArvoreRubroNegra(
    ArvoreRB* this,          // param_1
    NoRB** outNovoNo,        // param_2
    int param_3,             // param_3
    NoRB* pai,               // param_4
    const Valor& valor       // param_5
);
```

## Parâmetros
- `param_1` (`this`): objeto contêiner/árvore.
- `param_2`: ponteiro de saída para o nó recém-criado.
- `param_3`: inteiro comparado com o sentinela `DAT_1012badc`; papel exato não confirmado (inferência: indicador de ramo/posicionamento ou chave sentinela).
- `param_4`: nó pai onde a inserção ocorre.
- `param_5`: valor copiado para o novo nó.

## Passo a passo
1. Aloca um nó de `0x24` bytes.
2. Inicializa:
   - filho esquerdo = sentinela `DAT_1012badc`;
   - pai = `param_4`;
   - filho direito = sentinela `DAT_1012badc`;
   - cor = `0` (vermelho, inferência);
   - valor copiado por `FUN_10040a50(novo + 3, param_5)`.
3. Incrementa o contador de elementos em `this + 0x0c`.
4. Se `pai != cabeçalho` e `param_3 == sentinela`:
   - chama `FUN_1000320b(pai + 3)`;
   - se retorno `>= 0`, insere `novo` como filho direito de `pai`;
   - se `pai` era o nó máximo referenciado pelo cabeçalho, atualiza essa referência;
   - segue para rebalanceamento.
5. Caso contrário, insere `novo` como filho esquerdo de `pai`.
6. Se `pai == cabeçalho`:
   - define `novo` como raiz (`cabeçalho->pai = novo`);
   - atualiza referência de máximo (`cabeçalho->dir = novo`) (inferência).
7. Se `pai == cabeçalho->esq`:
   - atualiza referência de mínimo (`cabeçalho->esq = novo`) (inferência).
8. Rebalanceia a árvore rubro-negra:
   - enquanto o nó atual não for a raiz e seu pai for vermelho:
     - identifica avô e tio;
     - se tio for vermelho: recolore pai e tio de preto, avô de vermelho, sobe para o avô;
     - se tio for preto: realiza rotação(ões) apropriada(s), recolore e ajusta ponteiros;
   - casos simétricos para pai filho esquerdo ou direito.
9. Define a raiz como preta.
10. Retorna o novo nó em `*param_2`.

## Globais e estruturas (offsets)
### Sentinela global
- `DAT_1012badc`: nó nulo/nil da árvore (inferência).

### Objeto árvore (`param_1`)
- `+0x04`: ponteiro para nó-cabeçalho (header) (inferência).
- `+0x0c`: contador de elementos/tamanho.

### Nó-cabeçalho (`header`)
- `+0x00` (`header[0]`): referência ao mínimo/filho esquerdo (inferência).
- `+0x04` (`header[1]`): ponteiro para a raiz (pai do cabeçalho) (inferência).
- `+0x08` (`header[2]`): referência ao máximo/filho direito (inferência).

### Nó (`NoRB`)
- `+0x00`: filho esquerdo.
- `+0x04`: pai.
- `+0x08`: filho direito.
- `+0x0c` em diante: valor, inicializado por `FUN_10040a50(nó + 3, param_5)` (inferência).
- `+0x20`: cor (`0` = vermelho, `1` = preto) (inferência).

## Chamadas importantes
- `operator_new(0x24)`: aloca nó.
- `FUN_10040a50(piVar2 + 3, param_5)`: copia/inicializa o valor do nó (inferência).
- `FUN_1000320b(param_4 + 3)`: comparação usada para decidir inserção à direita (inferência; semântica exata não confirmada).

## Pseudocódigo limpo
```c
void InserirNoArvoreRubroNegra(
    ArvoreRB* arvore,
    NoRB** outNovoNo,
    int param3,
    NoRB* pai,
    const Valor& valor
) {
    NoRB* novo = new NoRB;
    novo->esq = NIL;
    novo->pai = pai;
    novo->dir = NIL;
    novo->cor = VERMELHO;
    CopiarValor(&novo->valor, valor); // FUN_10040a50

    arvore->tamanho++;

    if (pai != arvore->cabecalho && param3 == NIL) {
        int cmp = Comparar(pai->valor); // FUN_1000320b, inferência
        if (cmp >= 0) {
            pai->dir = novo;
            if (pai == arvore->cabecalho->dir) {
                arvore->cabecalho->dir = novo;
            }
            goto rebalancear;
        }
    }

    pai->esq = novo;

    if (pai == arvore->cabecalho) {
        arvore->cabecalho->pai = novo; // raiz
        arvore->cabecalho->dir = novo; // máximo, inferência
    } else if (pai == arvore->cabecalho->esq) {
        arvore->cabecalho->esq = novo; // mínimo, inferência
    }

rebalancear:
    NoRB* x = novo;
    while (x != Raiz(arvore)) {
        NoRB* p = x->pai;
        if (p->cor != VERMELHO) break;

        NoRB* g = p->pai;
        NoRB* tio = (p == g->esq) ? g->dir : g->esq;

        if (p == g->esq) {
            if (tio->cor == VERMELHO) {
                p->cor = PRETO;
                tio->cor = PRETO;
                g->cor = VERMELHO;
                x = g;
            } else {
                if (x == p->dir) {
                    x = p;
                    RotacaoEsquerda(arvore, x); // rotação inlined no original
                }
                p->cor = PRETO;
                g->cor = VERMELHO;
                RotacaoDireita(arvore, g);
            }
        } else {
            if (tio->cor == VERMELHO) {
                p->cor = PRETO;
                tio->cor = PRETO;
                g->cor = VERMELHO;
                x = g;
            } else {
                if (x == p->esq) {
                    x = p;
                    RotacaoDireita(arvore, x); // rotação inlined no original
                }
                p->cor = PRETO;
                g->cor = VERMELHO;
                RotacaoEsquerda(arvore, g);
            }
        }
    }

    Raiz(arvore)->cor = PRETO;
    *outNovoNo = novo;
}
```