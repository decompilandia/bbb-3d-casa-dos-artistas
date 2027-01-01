# Relatório de Análise: `FUN_100b2dd3` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Nome Provável
**`CalcularOffsetIndiceBuffer`** ou **`GetVertexBufferOffset`** (inferência)
*   A função calcula um offset linear (índice de byte/elemento) dentro de um buffer com base em coordenadas 3D (vértice, textura, cor, etc.) e strides/pitches. O padrão `base + (y * stride_y) + (x * stride_x)` é clássico de indexação de buffers de vértices ou texturas.

## 2. Parâmetros
| Reg/Stack | Nome Sugerido | Tipo | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `pBuffer` / `pMesh` | `int*` / `struct Mesh*` | Ponteiro para objeto buffer/malha (não nulo). Provavelmente uma estrutura `BBMESH` ou `BBVERTEXBUFFER`. |
| `param_2` | `indiceComponente` / `coordU` | `int` | Índice do componente do vértice (ex: 0=X, 1=Y, 2=Z, 3=U, 4=V...) ou coordenada U textura. |
| `param_3` | `indiceVertice` / `coordV` | `int` | Índice do vértice alvo (linha) ou coordenada V textura. |

## 3. Análise Passo a Passo

1.  **Validação de Ponteiro**: Verifica se `param_1` (ponteiro do objeto) não é nulo. Se nulo, retorna `0`.
2.  **Inicialização/Validação Interna (`FUN_100b2d10`)**: Chama rotina de setup/validação no objeto.
3.  **Verificação de Tipo/Flag (`FUN_100b2d3c`)**:
    *   Obtém um valor (provavelmente *Formato do Vértice* / *FVF* / *Stride Type*).
    *   **Anomalia no Código**: Chama `FUN_100b2d3c` duas vezes se o valor não for `4`. A segunda chamada não usa o retorno. (inferência: *Possível bug no decompilador ou side-effect de lazy initialization/flag setting na função original*).
    *   O valor `4` parece ser um "tipo esperado" (ex: `VERTEX_FORMAT_XYZ_DIFFUSE` ou similar).
4.  **Coleta de Parâmetros de Layout**:
    *   `iVar1 = FUN_100b2d26(param_1)`: **Stride do Vértice** (tamanho em bytes de um vértice completo) ou *Pitch* da linha. (inferência: `GetVertexStride`).
    *   `iVar2 = FUN_100b2d7f(param_1)`: **Contagem de Vértices** (altura/linhas) ou *Stride* da segunda dimensão. (inferência: `GetVertexCount` ou `GetStrideY`).
    *   `iVar3 = FUN_100b2d3c(param_1)`: **Componentes por Vértice / Formato** (re-leitura do formato, valor usado no cálculo final).
    *   `iVar4 = FUN_100b2dad(param_1)`: **Endereço Base / Offset Inicial** do buffer de dados (ponteiro para `vertices[0]`). (inferência: `GetBufferPointer`).
5.  **Cálculo do Offset Final (Aritmética de Ponteiros)**:
    *   Fórmula: `Base + ((StrideVert - IndiceVertice) - 1) * StrideY + (Componentes * IndiceComponente >> 3)`
    *   **Observação Crítica**: A subtração `(iVar1 - param_3)` sugere **indexação invertida (Bottom-Up)** ou coordenadas de textura **V invertidas** (comum em Direct3D/OpenGL vs Blitz3D).
    *   O shift `>> 3` (divisão por 8) em `iVar3 * param_2` sugere que `iVar3` está em **bits** (ex: 32 bits por componente = 4 bytes) e o resultado final é em **bytes**. Ou `param_2` é um índice de bit.

## 4. Globais / Estruturas (Offsets Inferidos)

Assumindo `param_1` como `struct BBVertexBuffer*` (inferência baseada em Blitz3D SDK):

| Offset (Hex) | Offset (Dec) | Nome Provável | Tipo | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `+0x0` | 0 | `vtable` / `flags` | `int` | Ponteiro vtable ou flags de estado. |
| `+0x4` | 4 | `vertexStride` | `int` | **`FUN_100b2d26`** retorna isto. Tamanho do vértice em bytes. |
| `+0x8` | 8 | `vertexCount` / `height` | `int` | **`FUN_100b2d7f`** retorna isto. Número de vértices (linhas). |
| `+0xC` | 12 | `vertexFormat` / `fvf` | `int` | **`FUN_100b2d3c`** retorna isto. Formato (ex: 4 = XYZ | DIFFUSE). |
| `+0x10` | 16 | `pData` / `lockedPtr` | `void*` | **`FUN_100b2dad`** retorna isto. Ponteiro para memória do buffer. |
| `+?` | ? | `componentBitSize` | `int` | Relacionado a `iVar3` (usado como bits no shift `>> 3`). |

> **Nota**: Os offsets exatos dependem da definição da `struct` no BBB3D. As funções `FUN_100b2dXX` são getters triviais (`return pObj->campo;`).

## 5. Chamadas Importantes (Sub-rotinas)

| Endereço | Nome Sugerido | Função Provável |
| :--- | :--- | :--- |
| `FUN_100b2d10` | `Buffer_Validate` / `Lock` | Prepara buffer para acesso (Lock D3D, verifica se dinâmico). |
| `FUN_100b2d3c` | `Buffer_GetFormat` | Retorna `pObj->vertexFormat` (FVF). |
| `FUN_100b2d26` | `Buffer_GetStride` | Retorna `pObj->vertexStride` (bytes por vértice). |
| `FUN_100b2d7f` | `Buffer_GetCount` / `GetHeight` | Retorna `pObj->vertexCount` (total vértices). |
| `FUN_100b2dad` | `Buffer_GetDataPtr` | Retorna `pObj->pLockedData` (início do buffer). |

## 6. Pseudocódigo Limpo (C Style)

```c
// Inferência: Calcula offset em bytes para um componente específico de um vértice específico.
// Suporte a coordenadas V invertidas (param_3 conta do fim para o início).
int CalcularOffsetVertice(VertexBuffer* pBuffer, int indiceComponente, int indiceVerticeInvertido)
{
    // 1. Validação
    if (pBuffer == NULL) 
        return 0;

    // 2. Setup/Lock (Garante que pBuffer->pData é válido)
    Buffer_Validate(pBuffer); // FUN_100b2d10

    // 3. Obter Formato (FVF)
    // O '4' checa se é um formato específico (ex: XYZ | DIFFUSE = 0x102? ou custom 4).
    // A chamada dupla é suspeita; mantida a semântica original.
    int formato = Buffer_GetFormat(pBuffer); // FUN_100b2d3c
    if (formato != 4) 
    {
        Buffer_GetFormat(pBuffer); // Side-effect? (inferência)
    }

    // 4. Coletar Métricas do Buffer
    int strideVertice   = Buffer_GetStride(pBuffer);    // FUN_100b2d26 (Bytes por vértice)
    int countVertice    = Buffer_GetCount(pBuffer);     // FUN_100b2d7f (Total vértices / Altura)
    int bitsComponente  = Buffer_GetFormat(pBuffer);    // FUN_100b2d3c (Reuso: aqui parece ser bits por componente?)
    void* pBase         = Buffer_GetDataPtr(pBuffer);   // FUN_100b2dad

    // 5. Cálculo do Offset (Aritmética de Ponteiro -> Índice Inteiro)
    // Lógica: Base + [ (Stride - IndiceV - 1) * CountV ] + [ (BitsComp * IndiceU) / 8 ]
    
    // Termo Y: Indexação Invertida (Bottom-Up)
    // (strideVertice - indiceVerticeInvertido - 1) * countVertice
    // Nota: Se 'strideVertice' for o tamanho do vértice, multiplicar por 'countVertice' 
    // resulta em bytes^2. Provavelmente 'strideVertice' aqui age como 'Height' (Pitch Y)
    // e 'countVertice' como 'Stride Y' (Bytes por linha). 
    // Renomeando variáveis para clareza semântica:
    int pitchY          = strideVertice;   // iVar1 (FUN_100b2d26)
    int strideY         = countVertice;    // iVar2 (FUN_100b2d7f)
    int bitsPerComp     = bitsComponente;  // iVar3 (FUN_100b2d3c)

    int offsetY = (pitchY - indiceVerticeInvertido - 1) * strideY;
    int offsetX = (bitsPerComp * indiceComponente) >> 3; // Div 8: Bits -> Bytes

    return (int)pBase + offsetY + offsetX;
}
```

---

### Observações Finais (Inferências)
1.  **Nomes das Variáveis Locais**: `iVar1` (Stride/Pitch Y), `iVar2` (Count/Stride Y), `iVar3` (Formato/Bits), `iVar4` (Base Ptr). A semântica exata de `iVar1` vs `iVar2` no cálculo `((iVar1 - p3) - 1) * iVar2` sugere fortemente uma estrutura 2D (Textura/Superfície) ou Buffer de Vértices com layout estranho, onde `iVar1` é a **Altura (Pitch em linhas)** e `iVar2` é o **Stride em bytes por linha**.
2.  **Shift `>> 3`**: Confirma que `iVar3 * param_2` está em **bits**. Comum em FVFs onde componentes podem ser `D3DDECLTYPE_UBYTE4` (32 bits) ou formatos comprimidos.
3.  **Dupla Chamada `FUN_100b2d3c`**: Quase certamente um artefato de descompilação de `if (GetFormat() != EXPECTED) { SetFormat(EXPECTED); }` ou similar, onde o setter retorna void mas o decompilador vê a chamada.