# Relatório de tradução — `FUN_1007dbc0`

## Nome provável (inferência)
`ComputeAABBFromTriangleList` / `CalculaCaixaDelimitadoraDeTriangulos`

Função aparentemente calcula a caixa delimitadora alinhada aos eixos (AABB) de um conjunto de triângulos de uma malha, escrevendo 6 floats de saída: mínimo e máximo em X, Y e Z.

## Assinatura
```c
void __thiscall FUN_1007dbc0(
    void *this,          // param_1
    float *outBounds,    // param_2: saída com 6 floats
    void *triangleList   // param_3: lista/intervalo de índices de triângulos
);
```

## Parâmetros
- `param_1` (`this`): objeto/malha (inferência). Contém ponteiros para vértices e triângulos.
- `param_2`: ponteiro para array de `float` de saída, com pelo menos 6 elementos (inferência).
- `param_3`: estrutura/lista contendo índices de triângulos a processar (inferência).

## Passo a passo
1. Obtém o ponteiro base da lista de índices de triângulos em `param_3 + 0x04`.
2. Inicializa os mínimos (`local_18[0..2]`) com um valor grande `_DAT_10100c28`.
3. Inicializa os máximos (`local_18[3]`, `local_8`, `local_4`) com o negativo desse valor grande.
4. Percorre a lista de índices de triângulos enquanto o ponteiro base não for nulo e o índice atual for menor que a quantidade calculada por `(fim - base) >> 2`.
5. Para cada índice de triângulo:
   - Obtém o registro do triângulo em `this + 0x14`, com stride `0x14` bytes.
   - Lê 3 índices de vértices nos offsets `+0x04`, `+0x08` e `+0x0C` do registro do triângulo (inferência).
   - Para cada vértice:
     - Obtém a posição em `this + 0x04`, com stride `0x0C` bytes (3 floats).
     - Atualiza os mínimos e máximos de X, Y e Z.
6. Copia os 6 valores calculados para `param_2[0..5]`.

## Globais / estruturas (offsets)
- `_DAT_10100c28`: constante grande usada como sentinela inicial para mínimo/máximo (inferência; valor exato não determinado pelo decompilado).
- `this + 0x04`: ponteiro para array de vértices, stride `0x0C` bytes (3 floats: X, Y, Z) (inferência).
- `this + 0x14`: ponteiro para array de registros de triângulos, stride `0x14` bytes (inferência).
  - Offset `+0x04` do registro: índice do 1º vértice (inferência).
  - Offset `+0x08` do registro: índice do 2º vértice (inferência).
  - Offset `+0x0C` do registro: índice do 3º vértice (inferência).
- `param_3 + 0x04`: ponteiro base da lista de índices de triângulos (inferência).
- `param_3 + 0x08`: ponteiro limite/fim da lista de índices de triângulos (inferência).
- Saída `param_2`:
  - `[0]`: mínimo X
  - `[1]`: mínimo Y
  - `[2]`: mínimo Z
  - `[3]`: máximo X
  - `[4]`: máximo Y
  - `[5]`: máximo Z

## Chamadas importantes
- Nenhuma chamada de função externa é feita.
- Operações relevantes: aritmética de ponteiros, leitura de arrays de vértices/triângulos e atualização de mínimo/máximo.

## Pseudocódigo limpo
```c
void ComputeAABBFromTriangleList(void *mesh, float *outBounds, TriangleIndexList *triList)
{
    int *triIndexPtr = triList->begin;          // mesh? triList + 0x04
    int *triIndexEnd = triList->end;            // triList + 0x08

    float minX = LARGE_VALUE;
    float minY = LARGE_VALUE;
    float minZ = LARGE_VALUE;
    float maxX = -LARGE_VALUE;
    float maxY = -LARGE_VALUE;
    float maxZ = -LARGE_VALUE;

    for (uint i = 0;
         triIndexPtr != NULL && i < (triIndexEnd - triIndexPtr);
         i++, triIndexPtr++)
    {
        Triangle *tri = (Triangle *)(mesh->triangles + (*triIndexPtr) * 0x14);

        for (int v = 0; v < 3; v++)
        {
            tri++; // avança para o próximo índice de vértice no registro
            int vertexIndex = *tri;
            float *pos = (float *)(mesh->vertices + vertexIndex * 0x0C);

            if (pos[0] < minX) minX = pos[0];
            if (pos[1] < minY) minY = pos[1];
            if (pos[2] < minZ) minZ = pos[2];

            if (maxX < pos[0]) maxX = pos[0];
            if (maxY < pos[1]) maxY = pos[1];
            if (maxZ < pos[2]) maxZ = pos[2];
        }
    }

    outBounds[0] = minX;
    outBounds[1] = minY;
    outBounds[2] = minZ;
    outBounds[3] = maxX;
    outBounds[4] = maxY;
    outBounds[5] = maxZ;
}
```