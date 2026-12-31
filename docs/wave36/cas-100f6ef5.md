# Relatório de `FUN_100f6ef5`

## Nome provável
Inicialização de estrutura de decodificação/mapeamento (inferência: relacionada a Ogg Vorbis/FMOD, com codebooks e decomposição em base variável). Nome original não recuperável do decompilado.

## Assinatura
```c
int *FUN_100f6ef5(int param_1, int param_2)
```

## Parâmetros
- `param_1`: ponteiro para um objeto/estado que contém, em `*(param_1 + 4) + 0x1c`, outro ponteiro; desse último, o campo `+0xb20` é a tabela base de elementos de tamanho `0x28`.
- `param_2`: ponteiro para uma estrutura de configuração/mapeamento com os campos usados abaixo.

## Retorno
Ponteiro para uma estrutura alocada de `0x2c` bytes (`11` campos de 4 bytes), contendo ponteiros e contadores usados posteriormente.

## Passo a passo
1. Aloca a estrutura principal com `FUN_100d25e1`.
2. Lê `iVar7 = *( *(param_1 + 4) + 0x1c )`.
3. Preenche:
   - `struct[0] = param_2`
   - `struct[1] = *(param_2 + 0x0c)` (chamado aqui de `countA`)
   - `struct[3] = *(iVar7 + 0xb20)` (tabela base)
   - `struct[4] = tabela_base + *(param_2 + 0x10) * 0x28` (codebook/elemento selecionado)
4. Lê `iVar2 = *struct[4]` (primeiro inteiro do elemento selecionado).
5. Aloca `struct[5]` como vetor de `countA` ponteiros.
6. Para cada índice `i` de `0` até `countA - 1`:
   - `iVar5 = FUN_100f70e2()` (inferência: contagem associada à máscara atual).
   - Se `iVar5 != 0`:
     - atualiza `local_1c = max(local_1c, iVar5)`;
     - aloca vetor de `iVar5` inteiros em `struct[5][i]`;
     - percorre `j` de `0` até `iVar5 - 1`;
     - se o bit `j` da máscara `*(uint *)(param_2 + 0x14 + i*4)` estiver ativo:
       - lê `iVar3` de `*(int *)(param_2 + 0x114 + local_14*4)`;
       - incrementa `local_14`;
       - avança o ponteiro de índices;
       - grava `struct[5][i][j] = tabela_base + iVar3 * 0x28`.
7. Calcula `struct[6]` (chamado aqui de `countB`) a partir de:
   - `fVar8 = FUN_1009aa09((double)countA, (double)iVar2)`
   - `FUN_1009ac0d((double)(fVar8 + _DAT_101004b0))`
   - `countB = __ftol()`
   - Inferência: provavelmente `countA ^ iVar2` com arredondamento/truncamento.
8. Define `struct[2] = local_1c` (máximo `iVar5` encontrado).
9. Aloca `struct[7]` como vetor de `countB` ponteiros.
10. Para cada `frame` de `0` até `countB - 1`:
    - `divisor = countB / countA`;
    - aloca vetor de `iVar2` inteiros em `struct[7][frame]`;
    - `resto = frame`;
    - para `k` de `0` até `iVar2 - 1`:
      - `digito = resto / divisor`;
      - `resto -= digito * divisor`;
      - `divisor /= countA`;
      - grava `struct[7][frame][k] = digito`.
11. Retorna `struct`.

## Estruturas e offsets

### Objeto acessado por `param_1`
- `param_1 + 0x04`: ponteiro para objeto intermediário.
- objeto intermediário `+ 0x1c`: ponteiro para objeto que contém a tabela base.
- objeto com tabela base `+ 0xb20`: início da tabela base de elementos de tamanho `0x28`.

### Estrutura de configuração `param_2`
- `param_2 + 0x0c`: `countA` (inteiro).
- `param_2 + 0x10`: índice na tabela base para selecionar o elemento inicial.
- `param_2 + 0x14`: início de vetor de máscaras `uint`, uma por entrada de `countA`.
- `param_2 + 0x114`: início de vetor de índices inteiros usados para montar ponteiros de codebook.

### Estrutura retornada (`0x2c` bytes)
- `+0x00`: `param_2` original.
- `+0x04`: `countA`.
- `+0x08`: máximo `iVar5` encontrado (`local_1c`).
- `+0x0c`: tabela base (`*(iVar7 + 0xb20)`).
- `+0x10`: ponteiro para elemento selecionado da tabela base.
- `+0x14`: vetor `struct[5]`, tamanho `countA`, contendo ponteiros para vetores de codebooks ou entradas não inicializadas quando `iVar5 == 0`.
- `+0x18`: `countB`.
- `+0x1c`: vetor `struct[7]`, tamanho `countB`, contendo vetores de `iVar2` dígitos.
- `+0x20`, `+0x24`, `+0x28`: não usados nesta função (inferência).

### Tabela base
- Elementos de tamanho `0x28`.
- O primeiro inteiro de cada elemento é usado como `iVar2`.

## Chamadas importantes
- `FUN_100d25e1`: alocador com rastreamento de origem/linha; usado para a estrutura principal e vetores internos.
- `FUN_100f70e2`: retorna inteiro usado como contagem; chamada sem argumentos visíveis no decompilado (inferência: depende de estado global ou da máscara corrente).
- `FUN_1009aa09`: função matemática de dois argumentos `double` (inferência: provável potência).
- `FUN_1009ac0d`: função matemática de um argumento `double` (inferência: provável arredondamento/truncamento).
- `__ftol`: conversão de ponto flutuante para inteiro.
- `FUN_100d244c`: alocador com rastreamento de origem/linha; usado para `struct[7]` e seus vetores internos.
- `_DAT_101004b0`: constante global usada no cálculo de `countB`.

## Pseudocódigo limpo
```c
int *FUN_100f6ef5(int param_1, int param_2)
{
    int *s = FUN_100d25e1(0, 0x2c, "F:\\dev\\fmodsrc\\3.72\\win\\ogg_vorbis\\...", ...);

    int *obj = *(int **)(param_1 + 4);
    int *baseObj = *(int **)(obj + 0x1c);
    void *baseTable = (void *)baseObj[0xb20 / 4]; /* base em +0xb20 */

    s[0] = param_2;
    int countA = *(int *)(param_2 + 0x0c);
    s[1] = countA;
    s[3] = (int)baseTable;

    int *selected = (int *)((char *)baseTable + *(int *)(param_2 + 0x10) * 0x28);
    s[4] = (int)selected;
    int iVar2 = selected[0];

    int local_14 = 0;
    int maxCount = 0;

    int **arrayA = FUN_100d25e1(0, countA * 4, "F:\\dev\\...", 0xf8);
    s[5] = (int)arrayA;

    uint *mask = (uint *)(param_2 + 0x14);
    int *indexPtr = (int *)(param_2 + 0x114);

    for (int i = 0; i < countA; i++) {
        int iVar5 = FUN_100f70e2(); /* inferência: contagem */

        if (iVar5 != 0) {
            if (maxCount < iVar5)
                maxCount = iVar5;

            int *sub = FUN_100d25e1(0, iVar5 * 4);
            arrayA[i] = sub;

            for (int j = 0; j < iVar5; j++) {
                if ((*mask & (1u << (j & 0x1f))) != 0) {
                    int idx = *indexPtr;
                    local_14++;
                    indexPtr++;
                    sub[j] = (int)baseTable + idx * 0x28;
                }
            }
        }

        mask++;
    }

    double f = FUN_1009aa09((double)countA, (double)iVar2);
    FUN_1009ac0d(f + _DAT_101004b0);
    int countB = __ftol();

    s[2] = maxCount;
    s[6] = countB;

    int **arrayB = FUN_100d244c(0, countB * 4, "F:\\dev\\...", 0x10c);
    s[7] = (int)arrayB;

    for (int frame = 0; frame < countB; frame++) {
        int divisor = countB / countA;
        int *digits = FUN_100d244c(0, iVar2 * 4, "F:\\dev\\...", 0x110);
        arrayB[frame] = digits;

        int resto = frame;
        for (int k = 0; k < iVar2; k++) {
            int digito = resto / divisor;
            resto -= digito * divisor;
            divisor /= countA;
            digits[k] = digito;
        }
    }

    return s;
}
```