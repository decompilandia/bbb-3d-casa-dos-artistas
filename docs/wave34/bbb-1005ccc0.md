# Relatório de tradução — `FUN_1005ccc0`

## Nome provável
`InterpolarVerticesEntreFrames` (inferência) — interpola vértices e normais entre dois frames/estados de um objeto mesh/superfície.

## Assinatura
```c
void __thiscall InterpolarVerticesEntreFrames(
    void *this,          // param_1
    float *saida,        // param_2
    int frameA,          // param_3
    int frameB,          // param_4
    float fator          // param_5
);
```

## Parâmetros
- `this` (`param_1`): objeto que contém contagem de vértices e array de frames.
- `saida` (`param_2`): buffer de saída com 6 `float` por vértice: posição `x,y,z` seguida de normal `x,y,z`.
- `frameA` (`param_3`): índice do frame/estado de origem.
- `frameB` (`param_4`): índice do frame/estado de destino.
- `fator` (`param_5`): fator de interpolação, tipicamente entre `0.0` e `1.0`.

## Passo a passo
1. Calcula o endereço do frame de origem em `this + 0x30`, usando índice `frameA` e passo de `0x28` bytes.
2. Copia os 6 primeiros floats desse frame para variáveis locais: 3 fatores de escala e 3 translações (inferência).
3. Calcula o endereço do frame de destino da mesma forma, usando `frameB`.
4. Copia os 6 primeiros floats do frame de destino.
5. Se `this + 0x24` for maior que zero, trata esse valor como quantidade de vértices (inferência).
6. Obtém ponteiros para os dados de vértices de cada frame a partir do campo no offset `+0x1C` de cada frame (inferência: `pfVar[7]` em indexação de `float*`).
7. Para cada vértice:
   - Lê os bytes `x, y, z` do vértice de origem.
   - Transforma a posição de origem: `byte * escala + translação`.
   - Lê os bytes `x, y, z` do vértice de destino.
   - Transforma a posição de destino da mesma forma.
   - Interpola posição entre origem e destino usando `fator`.
   - Escreve a posição interpolada em `saida`.
   - Lê o 4º byte de cada vértice como índice de normal.
   - Busca as normais correspondentes na tabela global `DAT_100fdd28`.
   - Interpola a normal entre origem e destino usando `fator`.
   - Escreve a normal interpolada em `saida + 3`.
   - Avança os ponteiros de entrada e saída para o próximo vértice.
8. Repete até processar todos os vértices.

## Globais / estruturas (offsets)

### Objeto `this`
- `+0x24`: `int` — quantidade de vértices (inferência).
- `+0x30`: ponteiro para array de frames/estados (inferência).

### Frame/estado — tamanho `0x28` bytes (40 bytes)
- `+0x00`: `float` — fator de escala X (inferência).
- `+0x04`: `float` — fator de escala Y (inferência).
- `+0x08`: `float` — fator de escala Z (inferência).
- `+0x0C`: `float` — translação X (inferência).
- `+0x10`: `float` — translação Y (inferência).
- `+0x14`: `float` — translação Z (inferência).
- `+0x18`: `float` — não usado nesta função (inferência).
- `+0x1C`: ponteiro para dados de vértices, 4 bytes por vértice (inferência).

### Dados de vértice — 4 bytes por vértice
- byte 0: coordenada X bruta.
- byte 1: coordenada Y bruta.
- byte 2: coordenada Z bruta.
- byte 3: índice de normal na tabela global.

### Global
- `DAT_100fdd28`: ponteiro para tabela global de normais; cada entrada tem 3 `float`, tamanho `0x0C` bytes (inferência).

### Buffer de saída
- Cada vértice ocupa 6 `float` (24 bytes): posição `x,y,z` + normal `x,y,z`.

## Chamadas importantes
- Nenhuma chamada de função explícita.
- Apenas aritmética de ponto flutuante, leitura de bytes e acesso a tabelas/estruturas.

## Pseudocódigo limpo
```c
void InterpolarVerticesEntreFrames(void *self, float *saida,
                                  int frameA, int frameB, float fator)
{
    Frame *fa = (Frame *)((char *)self->frames + frameA * 0x28);
    Frame *fb = (Frame *)((char *)self->frames + frameB * 0x28);

    float sxA = fa->scaleX, syA = fa->scaleY, szA = fa->scaleZ;
    float txA = fa->transX, tyA = fa->transY, tzA = fa->transZ;

    float sxB = fb->scaleX, syB = fb->scaleY, szB = fb->scaleZ;
    float txB = fb->transX, tyB = fb->transY, tzB = fb->transZ;

    int count = self->vertexCount;
    if (count <= 0) return;

    unsigned char *va = fa->vertexData;
    unsigned char *vb = fb->vertexData;
    float *outPos = saida;
    float *outNor = saida + 3;

    for (int i = 0; i < count; i++) {
        float pxA = (float)va[0] * sxA + txA;
        float pyA = (float)va[1] * syA + tyA;
        float pzA = (float)va[2] * szA + tzA;

        float pxB = (float)vb[0] * sxB + txB;
        float pyB = (float)vb[1] * syB + tyB;
        float pzB = (float)vb[2] * szB + tzB;

        outPos[0] = (pxB - pxA) * fator + pxA;
        outPos[1] = (pyB - pyA) * fator + pyA;
        outPos[2] = (pzB - pzA) * fator + pzA;

        unsigned int niA = va[3];
        unsigned int niB = vb[3];

        float *nA = (float *)(normalTable + niA * 0x0C);
        float *nB = (float *)(normalTable + niB * 0x0C);

        outNor[0] = (nB[0] - nA[0]) * fator + nA[0];
        outNor[1] = (nB[1] - nA[1]) * fator + nA[1];
        outNor[2] = (nB[2] - nA[2]) * fator + nA[2];

        va += 4;
        vb += 4;
        outPos += 6;
        outNor += 6;
    }
}
```