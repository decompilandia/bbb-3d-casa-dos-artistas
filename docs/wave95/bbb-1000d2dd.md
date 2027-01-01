# Relatório de função decompilada

## Nome provável
`InserirNaArvore` / equivalente a inserção em árvore binária de busca (inferência), possivelmente `std::map/set::_Insert` adaptado.

## Assinatura observada
```c
void __thiscall FUN_1000d2dd(
    int param_1,              // this: contêiner/árvore
    undefined4 *param_2,      // saída: par {nó*, bool/char}
    uint *param_3             // ponteiro para chave uint
);
```

## Parâmetros
- `param_1` (`this`): objeto contêiner que contém a árvore.
- `param_2`: ponteiro para estrutura de saída com dois campos:
  - `*param_2`: ponteiro para nó encontrado/inserido.
  - `*(param_2 + 1)`: byte de status, `0` se nó já existia, `1` se foi inserido.
- `param_3`: ponteiro para a chave `uint` a inserir/buscar.

## Passo a passo
1. Carrega o cabeçalho da árvore em `*(param_1 + 4)`.
2. Inicia a busca a partir da raiz, obtida em `cabeçalho[1]`.
3. Percorre a árvore até encontrar o sentinela global `DAT_100fa988`, comparando `*param_3` com a chave do nó em `nó[3]`.
4. Mantém em `piVar3` o último nó visitado e em `bVar5` a direção da última comparação:
   - `true`: chave procurada é menor que a chave do nó, desce pela esquerda.
   - `false`: chave procurada é maior ou igual, desce pela direita.
5. Se `*(char *)(param_1 + 8) == 0`, modo com verificação de duplicata (inferência):
   - Se a última descida foi para a esquerda:
     - Se o pai for igual a `*cabeçalho`, segue diretamente para inserção.
     - Caso contrário, chama `FUN_1000f173()` (inferência: ajuste de extremidade/iterador).
   - Se `*param_3 <= pai[3]`, a chave já existe ou é duplicada:
     - Define status `0`.
     - Retorna o nó pai em `*param_2`.
     - Encerra sem inserir.
6. Caso contrário, ou se não houver duplicata, chama `FUN_1000e8e5(...)` para inserir o nó.
7. Copia o resultado da inserção para `*param_2` e define status `1`.

## Globais e estruturas (offsets)
- `param_1 + 4`: ponteiro para cabeçalho da árvore (inferência).
- Cabeçalho da árvore:
  - offset `0` (`*cabeçalho`): provável nó mais à esquerda/mínimo (inferência).
  - offset `4` (`cabeçalho[1]`): raiz da árvore.
- `param_1 + 8`: `char` de modo/flag; `0` indica verificação de duplicata, valor diferente de `0` indica inserção sempre (inferência).
- Nó da árvore:
  - offset `0` (`nó[0]`): filho esquerdo.
  - offset `4` (`nó[1]`): pai.
  - offset `8` (`nó[2]`): filho direito.
  - offset `12` (`nó[3]`): chave `uint`.
- `DAT_100fa988`: sentinela global nil da árvore (inferência).

## Chamadas importantes
- `FUN_1000f173()`: auxiliar chamado em caso de descida à esquerda quando o pai não é o nó mais à esquerda; função exata desconhecida (inferência: atualização de extremidade/header).
- `FUN_1000e8e5(&param_3, piVar4, piVar3, param_3)`: auxiliar de inserção; retorna ponteiro para resultado contendo o nó inserido (inferência).

## Pseudocódigo limpo
```c
void InserirNaArvore(Container* self, Resultado* out, uint* chavePtr) {
    Header* header = self->treeHeader;          // self + 4
    Node* pai = header;
    Node* atual = header->root;                 // header[1]
    bool foiEsquerda = true;

    while (atual != SENTINELA_NIL) {           // DAT_100fa988
        foiEsquerda = (*chavePtr < atual->chave);
        pai = atual;
        atual = foiEsquerda ? atual->esquerda : atual->direita;
    }

    if (self->modoUnico == 0) {                // self + 8
        if (foiEsquerda) {
            if (pai != header->maisEsquerda) { // *header
                FUN_1000f173();
            }
        }

        if (*chavePtr <= pai->chave) {
            out->no = pai;
            out->inserido = 0;
            return;
        }
    }

    Resultado* r = FUN_1000e8e5(chavePtr, SENTINELA_NIL, pai, chavePtr);
    out->no = r->no;
    out->inserido = 1;
}
```