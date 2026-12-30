# Relatório de Análise de Função Descompilada (Blitz3D)

## Identificação
- **Nome Provável**: `CalculateTextureUV` (Cálculo de Coordenadas de Textura)
- **Endereço**: `0x1006ABF0`
- **Assinatura Inferida**: `void CalculateTextureUV(float* outUVWT, float* inVec9)`

## Parâmetros
1.  `param_1` (`float *`): **Saída**. Array de 4 floats. Provavelmente representa coordenadas de textura `(U, V, W, T)` ou vetor transformado.
2.  `param_2` (`float *`): **Entrada**. Array de 9 floats. Provavelmente uma matriz de transformação 3x3 ou dados geométricos concatenados.

## Variáveis Locais e Globais
- **Locais**:
    - `local_24[6]`: Buffer de trabalho. Recebe os 9 floats de `param_2` no início.
    - `local_c`, `local_8`, `local_4`: Variáveis temporárias escalares (provavelmente coordenadas X, Y, Z temporárias).
    - `local_30[12]`: Buffer temporário passado para rotinas de transformação.
- **Globais (Inferidas)**:
    - `_DAT_101006e8`: Constante de comparação (ex: `1.0f` ou limite de `W`).
    - `_DAT_101004b8`: Constante matemática (provavelmente `0.0f`).
    - `_DAT_101004b4`: Constante de escala ou offset (ex: `0.5f`).

## Chamadas de Função Importantes
1.  `FUN_10019cf0()`: Chamada sem parâmetros. Retorna um divisor escalar (ex: fator de escala ou `W` de um vértice). Usado para normalização.
2.  `FUN_10018ee0(ptr, val)`: Recebe dois buffers. Provavelmente uma função de **multiplicação de vetor por matriz** ou **transformação de vértice**.
3.  `FUN_1000d0e0(float, float, float)`: Recebe 3 floats. Provavelmente define uma **posição normalizada** (ex: `glVertexAttrib` ou preparação de dados para renderização).
4.  `SQRT(float)`: Função matemática padrão de raiz quadrada.

## Passo a Passo da Execução
1.  **Cópia de Dados**: Copia 9 valores (36 bytes) de `param_2` para `local_24`. Isso sugere que `param_2` é uma matriz 3x3.
2.  **Primeira Normalização**: Chama `FUN_10019cf0` e divide variáveis locais (`local_c`, `local_8`, `local_4`) pelo resultado. Isso normaliza um vetor inicial.
3.  **Primeira Transformação**: Chama `FUN_10018ee0` com `local_c` (normalizado). O resultado é usado para alimentar `FUN_1000d0e0`.
4.  **Segunda Transformação**: Chama `FUN_10018ee0` novamente usando valores de `local_24`. O resultado eixo-Z é isolado em `fVar1`, `fVar2`, `fVar3`.
5.  **Lógica de Projeção/UV**:
    - Calcula `fVar4` (soma de componentes locais).
    - Compara com `_DAT_101006e8`.
    - **Ramificações**: Executa cálculos complexos envolvendo raízes quadradas (`SQRT`) e multiplicações por constantes globais. A lógica alterna entre 4 blocos diferentes dependendo das comparações entre componentes do vetor transformado.
    - Esses cálculos ajustam os valores finais de `fVar2`, `fVar4`, `local_44`, `local_40` (que correspondem à saída).
6.  **Atribuição**: Preenche `param_1` com os resultados calculados.

## Pseudocódigo Limpo

```c
void CalculateTextureUV(float* outData, float* inMatrix9) {
    float buffer[6];
    float tempVect[3];
    float tempX, tempY, tempZ;
    float transResult[3];
    float termA, termB, termC, termD;
    float scaleFactor;
    
    // 1. Copia matriz/entrada (9 floats)
    memcpy(buffer, inMatrix9, sizeof(float) * 9);

    // 2. Normalização inicial
    scaleFactor = GetScaleFactor(); // FUN_10019cf0
    tempX /= scaleFactor;
    tempY /= scaleFactor;
    tempZ /= scaleFactor;

    // 3. Primeira transformação e uso (possivelmente corrige normals)
    float* res1 = TransformVector(tempVect, tempX); // FUN_10018ee0
    SetRenderAttribute(res1[0], res1[1], res1[2]); // FUN_1000d0e0

    // 4. Segunda transformação (Base para UV)
    buffer[0] = tempZ_inferred; // Lógica complexa de reassigned locals
    buffer[1] = tempY_inferred;
    buffer[2] = tempX_inferred;
    
    float* res2 = TransformVector(tempVect, buffer);
    float rX = res2[0];
    float rY = res2[1];
    float rZ = res2[2];

    // 5. Cálculo de saída (Lógica condicional de projeção)
    termA = rX;
    termB = rY;
    termC = rZ;
    
    // Cálculo de 'distância' ou fator base
    float checkVal = termD + termB + buffer[0];

    if (checkVal <= GLOBAL_LIMIT) {
        if ((buffer[0] <= termB) || (buffer[0] <= termD)) {
            if (termB <= termD) {
                // Caso 1: Cálculo de UV positivo
                termB = SQRT(((termD - termB) - buffer[0]) + GLOBAL_ZERO);
                scaleFactor = termB + termB;
                termA = (tempX + buffer[2]) / scaleFactor;
                termB = (tempY + tempZ) / scaleFactor;
                termC = scaleFactor * GLOBAL_HALF;
                termD = rX - buffer[1];
            } else {
                // Caso 2
                termB = SQRT(((termB - termD) - buffer[0]) + GLOBAL_ZERO);
                scaleFactor = termB + termB;
                termA = (buffer[1] + rX) / scaleFactor;
                termB = scaleFactor * GLOBAL_HALF;
                termC = (rZ + tempY) / scaleFactor;
                termD = buffer[2] - tempX;
            }
        } else {
            // Caso 3
            termB = SQRT(((buffer[0] - termB) - termD) + GLOBAL_ZERO);
            scaleFactor = termB + termB;
            termA = scaleFactor * GLOBAL_HALF;
            termB = (buffer[1] + rX) / scaleFactor;
            termC = (tempX + buffer[2]) / scaleFactor;
            termD = tempY - rZ;
        }
        termD = termD / scaleFactor;
    } else {
        // Caso 4: Projeção alternativa
        termB = SQRT(checkVal + GLOBAL_ZERO);
        termB = termB + termB;
        termA = (tempY - rZ) / termB;
        termB = (buffer[2] - tempX) / termB;
        termC = (rX - buffer[1]) / termB;
        termD = termB * GLOBAL_HALF;
    }

    // 6. Preenche saída
    outData[0] = termD; // Possível W ou U
    outData[1] = termA; // Possível U ou V
    outData[2] = termB; // Possível V
    outData[3] = termC; // Possível T ou Offset
}
```

## Inferências e Notas
- A função manipula intensamente dados de entrada que se assemelham a matrizes de rotação (9 floats), sugerindo cálculos de vetores de textura em tempo de execução ou projeção de sombra.
- A presença de `SQRT` e normalizações sugere cálculo de normais ou vetores unitários.
- Os desvios condicionaiscomplexos indicam tratamento de casos especiais para evitar divisão por zero ou esticar texturas em ângulos oblíquos (comum em motores antigos como Blitz3D).
- `_DAT_101006e8` é utilizado como um limiar de validade da projeção.
- `param_1` sendo `float *` e preenchido com 4 valores sugere fortemente uma estrutura de coordenadas de textura homogêneas ou um Quatérnion (embora o contexto gráfico favoreça UVs).