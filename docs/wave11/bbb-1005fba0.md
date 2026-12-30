# Relatório de função `FUN_1005fba0`

## Nome provável (inferência)
**`ConverterSuperficiesTemporariasEmMalha`** / **`FinalizarSuperficiesDaMalha`**

A função parece converter superfícies temporárias armazenadas em um vetor global (`DAT_100fdf14`) para o formato interno de malha, anexando-as a uma estrutura de malha recebida em `param_1`, depois liberando os dados temporários e consolidando pools de vértices.

## Assinatura
```c
void __fastcall FUN_1005fba0(void* param_1); // param_1 provavelmente ponteiro para estrutura de malha/objeto
```

## Parâmetros
| Parâmetro | Tipo inferido | Descrição |
|---|---|---|
| `param_1` | `void*` / ponteiro para estrutura de malha | Objeto/malha de destino. Campos usados: `+0x14`, `+0x18`, `+0x28`. |

## Visão geral do fluxo
1. Percorre o vetor global de superfícies temporárias `DAT_100fdf14..DAT_100fdf18`.
2. Para cada superfície temporária, cria uma superfície interna com contagem de vértices e triângulos.
3. Bloqueia/atualiza a superfície interna.
4. Copia vértices de pools globais para a superfície interna, aplicando troca/negação de eixos e reordenando campos.
5. Converte cores de bytes normalizados para cor empacotada.
6. Copia índices, convertendo para `short`.
7. Cria um objeto wrapper de tamanho `0x20`, preenche campos e adiciona à lista `param_1 + 0x28`.
8. Sobrescreve o ponteiro original da superfície temporária pelo wrapper.
9. Processa a lista `param_1 + 0x14`, ajustando ponteiros/contadores.
10. Destrói/libera as superfícies temporárias globais.
11. Limpa o vetor global de superfícies temporárias.
12. Consolida/reorganiza os pools globais de vértices.

## Globais identificadas (inferência)
| Global | Papel inferido |
|---|---|
| `DAT_100fdf14` | Início do vetor de superfícies temporárias (`SrcSurface**`). |
| `DAT_100fdf18` | Fim do vetor de superfícies temporárias. |
| `DAT_100fdf24` | Ponteiro/estrutura auxiliar usada na limpeza/ordenação do vetor global. |
| `DAT_100fdf88` | Pool de vértices para índices não negativos. Stride `0x2c` (44 bytes). |
| `DAT_100fdf04` | Pool de vértices para índices negativos, acessado como `DAT_100fdf04 + (-índice - 1) * 0x2c`. |
| `DAT_100fdf08` | Limite/fim do pool consolidado/reorganizado ao final. |
| `_DAT_100d1478` | Limite inferior para componente de cor, provavelmente `0.0`. |
| `_DAT_100d14a8` | Limite superior para componente de cor, provavelmente `1.0`. |
| `_DAT_100d14ac` | Fator de escala de byte para float, provavelmente `1/255`. |

## Estruturas inferidas

### Estrutura de superfície temporária de origem (`SrcSurface`)
Offsets em relação a `puVar2` como `undefined4*`:
| Campo | Offset | Tipo inferido | Uso |
|---|---:|---|---|
| `[0]` | `0x00` | ponteiro/int | Sobrescrito com wrapper ao final da conversão. |
| `[1]` | `0x04` | int | Copiado para wrapper `+0x18`. |
| `[2]` | `0x08` | int | Copiado para wrapper `+0x1c`. |
| `[3]` | `0x0c` | int | Ajustado por `/3` na segunda passagem. |
| `[4]` | `0x10` | `int*` | Início do vetor de índices de vértices de origem. |
| `[5]` | `0x14` | `int*` | Fim do vetor de índices de vértices de origem. |
| `[6]` | `0x18` | desconhecido | Não usado diretamente na conversão principal. |
| `[7]` | `0x1c` | desconhecido | Não usado diretamente na conversão principal. |
| `[8]` | `0x20` | `int*` | Início do vetor de índices de triângulos. |
| `[9]` | `0x24` | `int*` | Fim do vetor de índices de triângulos. |

### Superfície interna criada por `FUN_10027b2b`
| Campo | Offset | Tipo inferido | Uso |
|---|---:|---|---|
| `indices` | `+0x08` | `short*` ou ponteiro de buffer | Destino dos índices convertidos. |
| `vertices` | `+0x14` | `float*` / buffer de vértices | Destino dos vértices convertidos. Stride `0x2c`. |

### Wrapper criado (tamanho `0x20`)
| Campo | Offset | Tipo inferido | Uso |
|---|---:|---|---|
| `field0` | `0x00` | definido pelo construtor `FUN_10040f20` | Usado na segunda passagem. |
| `surface` | `0x04` | ponteiro para superfície interna | Recebe `iVar9`. |
| `field8` | `0x08` | byte/flag | Recebe `local_59`. |
| `fieldC` | `0x0c` | int | Inicializado com 0. |
| `field10` | `0x10` | int | Inicializado com 0. |
| `field14` | `0x14` | int | Inicializado com 0. |
| `field18` | `0x18` | int | Recebe `src[1]`. |
| `field1c` | `0x1c` | int | Recebe `src[2]`. |

### Vértice (stride `0x2c` = 44 bytes)
Layout inferido para origem e destino, com reordenação de campos:
| Índice float | Offset | Conteúdo inferido |
|---:|---:|---|
| `[0]` | `0x00` | X |
| `[1]` | `0x04` | Y |
| `[2]` | `0x08` | Z |
| `[3]` | `0x0c` | componente UV/extra 1 |
| `[4]` | `0x10` | componente UV/extra 2 |
| `[5]` | `0x14` | componente UV/extra 3 |
| `[6]` | `0x18` | componente UV/extra 4 |
| `[7]` | `0x1c` | normal X ou campo vetorial |
| `[8]` | `0x20` | normal Y ou campo vetorial |
| `[9]` | `0x24` | normal Z ou campo vetorial |
| bytes | `0x28..0x2a` | RGB de cor, convertidos para cor empacotada |

A conversão observada:
```text
dest[0] = -src[1]
dest[1] =  src[2]
dest[2] =  src[0]
dest[3] = -src[8]
dest[4] =  src[9]
dest[5] =  src[7]
dest[6] = cor empacotada ARGB
dest[7] =  src[5]
dest[8] =  src[6]
dest[9] =  src[3]
dest[10]=  src[4]
```

### Estrutura de malha/objeto recebido (`param_1`)
| Campo | Offset | Tipo inferido | Uso |
|---|---:|---|---|
| `list14_begin` | `+0x14` | `void**` | Vetor processado na segunda passagem. |
| `list14_end` | `+0x18` | `void**` | Fim do vetor acima. |
| `list28` | `+0x28` | ponteiro/lista | Destino de inserção dos wrappers via `FUN_10062f90`. |

## Chamadas importantes
| Chamada | Papel inferido |
|---|---|
| `FUN_10027b2b(vertexCount, triangleCount, 0)` | Cria superfície/malha interna. |
| `FUN_1002ec8c()` | Início de atualização/bloqueio da superfície. |
| `FUN_1002eca4()` | Fim de atualização/desbloqueio da superfície. |
| `operator_new(0x20)` | Aloca wrapper. |
| `FUN_10040f20()` | Construtor do wrapper. |
| `FUN_10062f90(list, 1, &wrapper)` | Insere wrapper em lista de destino. |
| `FUN_10015db9()` | Possível destrutor/cleanup associado à destruição de entradas antigas. |
| `FUN_10069565(ptr)` | Liberação/destruição de objeto antigo. |
| `FUN_10062740(...)` | Operação sobre vetor global, provavelmente limpeza/reorganização. |
| `FUN_10036d90(begin, end)` | Liberação/destruição de intervalo de vetor. |
| `FUN_10064270(a, b, c)` | Consolidação/reorganização dos pools de vértices. |
| `__ftol()` | Conversão de componente de cor float para inteiro. |

## Pseudocódigo limpo (inferências marcadas)

```c
void __fastcall ConvertTempSurfacesToMesh(void* mesh) // FUN_1005fba0
{
    // Vetor global de superfícies temporárias: [g_tmpBegin, g_tmpEnd)
    for (i = 0; g_tmpBegin != NULL && i < (g_tmpEnd - g_tmpBegin) / 4; i++) {
        SrcSurface* src = g_tmpBegin[i];

        int vertexCount = src->verticesBegin ? (src->verticesEnd - src->verticesBegin) / 4 : 0;
        int indexCount  = src->indicesBegin  ? (src->indicesEnd  - src->indicesBegin)  / 4 : 0;

        Surface* dst = CreateSurface(vertexCount, indexCount / 3, 0); // FUN_10027b2b
        BeginSurfaceUpdate(); // FUN_1002ec8c

        // Copia vértices
        int outPos = 0;
        for (v = 0; v < vertexCount; v++, outPos += 0x2c) {
            int vi = src->verticesBegin[v];
            Vertex* sv = (vi < 0)
                ? &g_vertexPoolNeg[(-vi) - 1]
                : &g_vertexPoolPos[vi];

            Vertex* dv = (Vertex*)((char*)dst->vertexBuffer + outPos);

            dv->f[0] = -sv->f[1];
            dv->f[1] =  sv->f[2];
            dv->f[2] =  sv->f[0];
            dv->f[3] = -sv->f[8];
            dv->f[4] =  sv->f[9];
            dv->f[5] =  sv->f[7];

            // Bytes de cor em sv[0x28..0x2a] -> cor empacotada ARGB
            float a = sv->colorByte[0] * SCALE; // _DAT_100d14ac
            float r = sv->colorByte[1] * SCALE;
            float b = sv->colorByte[2] * SCALE;

            uint packedColor = 0;
            if (a > LOW && a < HIGH) packedColor |= (ftol(a) << 16) & 0x00FF0000; // inferência de faixa
            if (r > LOW && r < HIGH) packedColor |= (ftol(r) << 8)  & 0x0000FF00;
            if (b > LOW && b < HIGH) packedColor |= (ftol(b))        & 0x000000FF;
            packedColor |= 0xFF000000;

            dv->f[6] = (float)packedColor; // inferência: pode ser reinterpretação de bits
            dv->f[7] = sv->f[5];
            dv->f[8] = sv->f[6];
            dv->f[9] = sv->f[3];
            dv->f[10]= sv->f[4];
        }

        // Copia índices: 3 shorts por triângulo
        int outIdx = 0;
        uint t = 0;
        for (; src->indicesBegin != NULL &&
             t < (src->indicesEnd - src->indicesBegin) / 4;
             t += 3, outIdx += 6) {

            int* tri = src->indicesBegin + (t - 3? /* inferência de janela deslizante */) ; 
            // O código lê três inteiros consecutivos por triângulo.
            dst->indexBuffer[outIdx/2 + 0] = (short)tri[0];
            dst->indexBuffer[outIdx/2 + 1] = (short)tri[1];
            dst->indexBuffer[outIdx/2 + 2] = (short)tri[2];
        }

        EndSurfaceUpdate(); // FUN_1002eca4

        // Cria wrapper
        Wrapper* w = (Wrapper*)operator_new(0x20);
        if (w) {
            ConstructWrapper(w); // FUN_10040f20
            w->fieldC = 0;
            w->field8 = flagFromConstructor; // local_59, inferência
            w->field10 = 0;
            w->field14 = 0;
            w->field18 = src->field1; // src[1]
            w->field1c = src->field2; // src[2]
            w->surface = dst;
        }

        AddToList(mesh->surfaceList28, 1, &w); // FUN_10062f90
        src->ptrOrId = w; // *src = w
    }

    // Segunda passagem: lista em mesh + 0x14
    for (u = 0; mesh->list14Begin != NULL &&
         u < (mesh->list14End - mesh->list14Begin) / 4; u++) {
        WrapperOrSurface* obj = mesh->list14Begin[u];
        obj->field0 = *obj->field0; // inferência: resolução de ponteiro
        obj->field3 /= 3;           // inferência: ajuste de contador
        obj->field4 /= 3;           // inferência: ajuste de contador
    }

    // Destrói entradas antigas do vetor global
    for (u = 0; g_tmpBegin != NULL &&
         u < (g_tmpEnd - g_tmpBegin) / 4; u++) {
        void* old = g_tmpBegin[u];
        if (old) {
            CleanupStep1(); // FUN_10015db9, inferência
            CleanupStep2(); // FUN_10015db9, inferência
            DestroyObject(old); // FUN_10069565
            g_tmpBegin = DAT_100fdf14; // vetor pode ter sido alterado
        }
    }

    // Limpa vetor global de superfícies temporárias
    ClearOrSortVector(&local_44, *g_auxPtr, g_auxPtr); // FUN_10062740, inferência
    FreeVectorRange(g_tmpBegin, g_tmpEnd); // FUN_10036d90
    g_tmpEnd = g_tmpBegin;

    // Consolida pools de vértices
    void* newPoolEnd = MergeVertexPools(g_poolEnd, g_poolEnd, g_negPoolBegin); // FUN_10064270, inferência
    FreeVectorRange(newPoolEnd, g_poolEnd); // FUN_10036d90, inferência
    g_poolEnd = newPoolEnd;
}
```

## Observações e incertezas
- Os nomes das funções auxiliares são inferidos pelo contexto; apenas `FUN_1005fba0` é o nome original do binário.
- A semântica exata de `FUN_10015db9`, `FUN_10062740`, `FUN_10064270` e `FUN_10040f20` não pode ser determinada apenas pelo decompilado.
- A segunda passagem sobre `param_1 + 0x14` parece ajustar contadores por 3, mas sua finalidade exata é incerta.
- A conversão `uint -> float` no campo de cor pode ser artefato de tipagem do Ghidra; pode representar armazenamento de bits em campo inteiro.