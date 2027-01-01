# Relatório de tradução — `FUN_1002edd0`

## Nome provável
`avançar_iterador_de_objetos` / possível `NextObject` ou `NextEntity` (inferência). A função recebe um ponteiro para um iterador (`int *`) e atualiza `*param_1` para outro nó/objeto, sem chamar outras funções.

## Assinatura e parâmetros
```c
void __fastcall FUN_1002edd0(int *param_1)
```
- `param_1`: ponteiro para uma variável inteira que armazena o ponteiro atual do iterador/nó (inferência).
- Retorno: `void`; o resultado é escrito em `*param_1`.

## Visão geral
A função manipula uma estrutura encadeada/árvore de nós. Ela:
1. Lê o nó atual em `*param_1`.
2. Se o nó não tem filhos e é o primeiro filho do seu pai, avança para o campo de offset `+8` do nó atual.
3. Caso contrário, lê o campo de offset `0` do nó atual.
4. Se esse campo for igual ao sentinela global `DAT_1012b77c`, trata o nó como um cabeçalho/lista e avança por uma cadeia de nós no offset `+4`, pulando uma sequência cujo campo `0` seja igual ao endereço do nó anteriormente armazenado.
5. Caso contrário, percorre uma cadeia no offset `+8` a partir do campo `0` do nó atual até o sentinela global e retorna o último nó antes do sentinela.

## Passo a passo
1. `piVar3 = (int *)*param_1;`  
   Obtém o nó atual.

2. Se `piVar3[4] == 0` e `*(int **)(piVar3[1] + 4) == piVar3`:  
   - O nó atual tem valor zero no campo de offset `+16` (inferência: sem filhos/contador vazio).  
   - O objeto apontado por `piVar3[1]` tem, no offset `+4`, um ponteiro igual ao nó atual (inferência: o nó atual é o primeiro filho desse objeto).  
   - Então `*param_1 = piVar3[2];` (offset `+8` do nó atual) e retorna.

3. `iVar1 = *piVar3;`  
   Lê o campo de offset `0` do nó atual.

4. Se `iVar1 == DAT_1012b77c`:  
   - `piVar3 = (int *)piVar3[1];` avança para o campo de offset `+4` do nó original.  
   - Se `*param_1 == *piVar3`: compara o endereço original do nó com o campo de offset `0` do novo nó.  
     - Enquanto essa igualdade se mantiver, atualiza `*param_1` para o nó atual da cadeia e avança `piVar3` pelo seu campo de offset `+4`.  
   - Ao sair, define `*param_1 = (int)piVar3;` e retorna.

5. Caso `iVar1 != DAT_1012b77c`:  
   - Inicia `iVar2 = *(int *)(iVar1 + 8)`, ou seja, lê o campo de offset `+8` do objeto apontado por `iVar1`.  
   - Enquanto `iVar2 != DAT_1012b77c`, atualiza `iVar1 = iVar2` e avança `iVar2 = *(int *)(iVar2 + 8)`.  
   - Ao final, define `*param_1 = iVar1;` e retorna.

## Globais, estruturas e offsets
- `DAT_1012b77c`: global usada como sentinela/comparador (inferência). Não se pode afirmar seu nome simbólico a partir do trecho.
- Estrutura inferida do nó, com campos por offset em bytes:
  - offset `0`: `f0` — lido como `*piVar3`; pode ser ponteiro para objeto/cabeçalho ou valor comparado ao sentinela (inferência).
  - offset `+4`: `f1` — lido como `piVar3[1]`; usado como próximo nó/objeto pai (inferência).
  - offset `+8`: `f2` — lido como `piVar3[2]`; usado como próximo/resultado em alguns caminhos (inferência).
  - offset `+12`: `f3` — não acessado diretamente neste trecho.
  - offset `+16`: `f4` — lido como `piVar3[4]`; usado como contador/flag de filhos (inferência).
- Acesso `*(int **)(piVar3[1] + 4)` lê o campo de offset `+4` do objeto apontado por `piVar3[1]`.
- Acesso `*(int *)(iVar1 + 8)` e `*(int *)(iVar2 + 8)` lê o campo de offset `+8` dos objetos apontados por `iVar1`/`iVar2`.

## Chamadas importantes
- Nenhuma chamada de função no corpo decompilado.
- Apenas leitura da global `DAT_1012b77c`.

## Pseudocódigo limpo
```c
void FUN_1002edd0(int *param_1)
{
    int *cur = (int *)*param_1;

    // Caso: nó sem filhos e é o primeiro filho do pai
    if (cur[4] == 0 && ((int **)cur[1])[1] == cur) { // offsets: +16 e +4
        *param_1 = cur[2]; // offset +8
        return;
    }

    int head = *cur; // offset 0

    if (head == DAT_1012b77c) {
        int *n = (int *)cur[1]; // offset +4

        // Pula nós cujo campo 0 seja igual ao endereço do nó anterior
        if (*param_1 == *n) {
            do {
                *param_1 = (int)n;
                n = (int *)n[1]; // offset +4
            } while (*param_1 == *n);
        }

        *param_1 = (int)n;
        return;
    }

    // Percorre cadeia no offset +8 até o sentinela
    for (int x = *(int *)(head + 8); x != DAT_1012b77c; x = *(int *)(x + 8)) {
        head = x;
    }

    *param_1 = head;
}
```