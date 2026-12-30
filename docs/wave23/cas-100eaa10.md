# Relatório de Análise de Função Descompilada

### 1. Identificação
- **Nome Provável**: `BitStream_ReadCompressedIndices` ou `Mesh_ReadIndexBuffer`
- **Motivo**: A função manipula um fluxo de bits (`param_1` offsets 0x4868/0x486c) para preencher um buffer de saída (`param_2`). O uso de tabelas de consulta (`DAT_10121fc0`) e a lógica de preenchimento com zeros sugerem a leitura de índices de vértices compactados para uma malha 3D.

### 2. Parâmetros
- `param_1` (int): **Contexto/Stream**. Ponteiro para uma estrutura gerenciadora de bit stream (contém o ponteiro de dados e o contador de bits nos offsets `0x4868` e `0x486c`).
- `param_2` (uint*): **Buffer de Saída**. Array onde os valores lidos (provavelmente índices de faces/vértices) serão armazenados.
- `param_3` (int): **Cabeçalho do Bloco**. Estrutura contendo metadados sobre a compactação. O campo em `+0xC` define modos/tamanhos, e `+0x10` define o tipo de face.
- `param_4` (int): **Modo de Leitura**. Flag booleana. Se `0`, usa tabela direta; se `!= 0`, usa deslocamento em bits (shift right por 1).

### 3. Passo a Passo
1.  **Inicialização**: Determina a base de leitura do fluxo.
2.  **Decodificação de Cabeçalho**:
    - Lê um valor de controle em `param_3 + 0xC`.
    - Seleciona uma tabela de decodificação global (`DAT_10147d70` ou `DAT_10148b5c`) baseada em `param_4`.
    - Extrai flags do valor lido (bits 15, 12-14).
3.  **Configuração de Layout**:
    - Verifica `param_3 + 0x10` (tipo primitivo). Se for `2` (Triangle Strip?) e houver flag de `param_3 + 0x14`, ajusta o modo de leitura.
    - Seleciona um ponteiro para uma tabela de contagem de bits (`DAT_10121fc0` + offset).
4.  **Loop de Descompactação**:
    - O loop principal executa 4 vezes (`local_8 = 4`), sugerindo a leitura de até 4 componentes (ex: 4 índices para um quad ou logicamente alinhados).
    - Em cada iteração, extrai 3 bits do valor de controle `uVar11` (`uVar6 = uVar11 & 7`).
    - Se `uVar6 == 0`: Preenche o buffer com zeros (padding ou vértice nulo).
    - Se `uVar6 > 0`: Lê `*pbVar10` valores do bit stream. Cada valor é lido usando `uVar6` bits de largura. Atualiza o contador total de bits lidos (`local_10`).
5.  **Finalização**:
    - Calcula um tamanho de preenchimento/restante baseado em `param_3 * 2 + 1`.
    - Preenche o restante do buffer com zeros.
    - Retorna o total de bits consumidos (`local_10`).

### 4. Estruturas e Offsets
- **Estrutura `param_1` (BitStream)**:
    - `+0x4868` (int): Contador de bits (offset dentro do byte atual).
    - `+0x486c` (ptr): Ponteiro para os dados compactados no espaço de endereço `param_1`.
- **Estrutura `param_3` (GeometryHeader)**:
    - `+0x0C` (uint): Configuração de compactação/Tamanho.
    - `+0x10` (int): Tipo de primitiva (ex: 2 = Triangle Strip).
    - `+0x14` (int): Flag condicional para o tipo de primitiva.
- **Globais Inferidas**:
    - `DAT_10147d70`: Tabela de constantes de controle (Modo Padrão).
    - `DAT_10148b5c`: Tabela de constantes de controle (Modo Alternativo/Shiftado).
    - `DAT_10121fc0`: Tabela de configuração de largura de bits (Lookup Table para quantos bits ler por componente).

### 5. Chamadas Importantes
- A função realiza operações *inline* de leitura de bit stream. Não há chamadas externas diretas no trecho, mas acessa memória global estática (Tabelas de Lookup).

### 6. Pseudocódigo Limpo
```c
// Limpa macros e tipos do Ghidra para legibilidade
int Mesh_DecodeIndices(void* context, uint* outBuffer, void* geomHeader, int useShiftMode) {
    uint controlVal;
    uint* bitWidthTable;
    uint bitsConsumed = 0;
    int primitiveType;
    int lookupIndex = 0;
    
    // 1. Seleciona valor de controle
    if (useShiftMode == 0) {
        controlVal = GlobalLookupTable1[*(uint*)(geomHeader + 0xC)];
    } else {
        controlVal = GlobalLookupTable2[*(uint*)(geomHeader + 0xC) >> 1];
    }

    // 2. Extrai metadados
    // bit 15: Flag desconhecida salva em geomHeader+0x4C
    *(uint*)(geomHeader + 0x4C) = (controlVal >> 15) & 1;

    // 3. Determina configuração de primitiva
    primitiveType = *(int*)(geomHeader + 0x10);
    if (primitiveType == 2 && *(int*)(geomHeader + 0x14) != 0) {
        lookupIndex = 2;
    } else {
        lookupIndex = (primitiveType == 2) ? 1 : 0;
    }

    // Ponteiro para quantidades de bits a ler (tabela estática)
    // Formula: Base + ((bits[12-14] + index) * 4) ?
    // Cursor de leitura cicla 4 vezes
    byte* widthCursor = &GlobalBitWidthTable[(controlVal >> 12 & 7) + lookupIndex * 6];

    // 4. Loop de leitura (4 iterações)
    for (int i = 0; i < 4; i++) {
        uint bitWidth = controlVal & 7;
        controlVal >>= 3;
        
        int count = *widthCursor;

        if (bitWidth == 0) {
            // Modo Zero: preenche buffer com 'count' zeros
            for (int k=0; k<count; k++) *outBuffer++ = 0;
        } else {
            // Modo Leitura: lê 'count' valores de 'bitWidth' bits
            for (int k=0; k<count; k++) {
                uint val = BitStream_ReadBits(context, bitWidth); // Inferência da lógica inline
                *outBuffer++ = val;
                bitsConsumed += bitWidth;
            }
        }
        widthCursor++;
    }

    // 5. Padding final
    int paddingCount = (lookupIndex + 1) * 2; // Inferência da fórmula iVar8
    if (paddingCount > 0) {
        for(int k=0; k<paddingCount; k++) *outBuffer++ = 0;
    }

    return bitsConsumed;
}

// Função auxiliar inferida (lógica inline complexa no original)
uint BitStream_ReadBits(void* ctx, uint count) {
    byte* dataPtr = *(byte**)(ctx + 0x486c);
    int bitOffset = *(int*)(ctx + 0x4868);
    
    // Lê 2 bytes alinhados
    uint rawValue = *(uint16*)dataPtr; // (CONCAT11)
    
    // Extrai bits
    uint shift = bitOffset;
    uint result = (rawValue << shift) & 0xFFFF; // Mascaramento
    result = result >> (16 - count); // Ajuste final inferido da lógica
    
    // Atualiza ponteiros
    int newTotalBits = bitOffset + count;
    *(ctx + 0x486c) = dataPtr + (newTotalBits / 8);
    *(ctx + 0x4868) = newTotalBits % 8;
    
    return result; // Nota: Lógica exata do shift AppleWebKit difícil, mas é leitura de bits.
}
```