# Relatório de tradução da função `FUN_100ece00`

## Nome provável
Transformação in-place de blocos de 16 floats por rotações simétricas (possível etapa de DCT/IDCT ou transformada ortogonal similar) — **inferência**.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto que contém um buffer de `float` embutido no offset `+0x48`.
- `param_2`: ponteiro para descritor/controle com campos:
  - `+0x10`: tipo/modo;
  - `+0x14`: flag/condição adicional;
  - `+0x40`: quantidade base usada para calcular o número de blocos.

## Passo a passo
1. Verifica o tipo em `param_2 + 0x10`.
2. Se for igual a `2`:
   - Se `param_2 + 0x14` for `0`, retorna sem fazer nada.
   - Caso contrário, processa exatamente `1` bloco.
3. Caso contrário, calcula a quantidade de blocos como `*(int*)(param_2 + 0x40) - 1`.
4. Inicializa `p` como `(float*)(param_1 + 0x48)`. Esse ponteiro aponta para a posição central-direita do primeiro bloco de 16 floats.
5. Para cada bloco:
   - Executa 8 iterações.
   - Em cada iteração, mistura um par de floats simétricos em torno do centro do bloco:
     - `esquerda` = elemento à esquerda do centro;
     - `direita` = elemento à direita do centro.
   - Aplica a rotação:
     - `nova_esquerda = esquerda * C - direita * S`
     - `nova_direita = esquerda * S + direita * C`
   - `C` vem de `DAT_10148590`, com índice avançando de 4 em 4 bytes.
   - `S` vem de `DAT_10148570`, com o mesmo índice.
   - O ponteiro esquerdo avança para a esquerda e o ponteiro direito avança para a direita a cada iteração.
6. Após as 8 rotações, avança `p` em `0xB` floats a partir do último slot direito, o que equivale a avançar `18` floats desde o início do bloco atual.
7. Repete até consumir a quantidade de blocos calculada.

## Globais e estruturas (offsets)
- `param_1 + 0x48`: início/posição central do buffer de floats embutido na estrutura de `param_1`.
- `param_2 + 0x10`: campo de tipo/modo.
- `param_2 + 0x14`: flag/condição adicional.
- `param_2 + 0x40`: quantidade base de blocos.
- `DAT_10148570`: tabela global de floats usada como `S` (seno/coeficiente, inferência).
- `DAT_10148590`: tabela global de floats usada como `C` (cosseno/coeficiente, inferência).
- Stride entre blocos: `18` floats (`0x48` bytes), sendo 16 floats transformados e 2 floats não tocados por bloco — **inferência**.

## Chamadas importantes
- Nenhuma chamada de função interna.
- Apenas leituras diretas das tabelas globais `DAT_10148570` e `DAT_10148590`.

## Pseudocódigo limpo
```c
void FUN_100ece00(int param_1, int param_2)
{
    int count;

    if (*(int *)(param_2 + 0x10) == 2) {
        if (*(int *)(param_2 + 0x14) == 0) {
            return;
        }
        count = 1;
    } else {
        count = *(int *)(param_2 + 0x40) - 1;
    }

    float *p = (float *)(param_1 + 0x48);

    while (count != 0) {
        count--;

        int tableIndex = 0;
        float *right = p;
        float *leftSlot = NULL;

        for (int k = 0; k < 8; k++) {
            leftSlot = right;

            float leftValue = p[-1];   /* valor antigo da esquerda */
            p--;                      /* agora aponta para o slot esquerdo */

            float rightValue = *leftSlot; /* valor antigo da direita */

            float c = *(float *)((int)&DAT_10148590 + tableIndex);
            float s = *(float *)((int)&DAT_10148570 + tableIndex);

            *p = leftValue * c - rightValue * s;
            *leftSlot = leftValue * s + rightValue * c;

            tableIndex += 4;
            right = leftSlot + 1;
        }

        p = leftSlot + 0xB; /* avança para o próximo bloco: +18 floats */
    }
}
```