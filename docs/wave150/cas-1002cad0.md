## Relatório de Análise: `FUN_1002cad0`

### 1. Identificação
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1002CAD0` |
| **Convenção de Chamada** | `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`) |
| **Nome Provável** | `InicializarMembroStruct` / `DefinirDadosBloco` / `SetupComponentData` *(inferência)* |
| **Tipo de Retorno** | `void` |

---

### 2. Parâmetros
| Reg/Stack | Nome Decompilado | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `void*` / `Struct*` | Ponteiro para a instância/estrutura de destino. |
| Stack +4 | `param_2` | `uint32_t` / `float*` | Valor escrito no offset `0xC`. |
| Stack +8 | `param_3` | `uint32_t` / `float*` | Valor escrito no offset `0x1C`. |
| Stack +12 | `param_4` | `uint32_t` / `float*` | Valor escrito no offset `0x2C`. |
| Stack +16 | `param_5` | `uint32_t` / `float*` | Valor escrito no offset `0x10`. |
| Stack +20 | `param_6` | `uint32_t` / `float*` | Valor escrito no offset `0x20`. |
| Stack +24 | `param_7` | `uint32_t` / `float*` | Valor escrito no offset `0x30`. |

> **Nota:** A ordem de escrita no código (`param_2, param_5, param_3, param_6, param_4, param_7`) difere da ordem declarada na assinatura da função. Isso sugere que a assinatura original agrupava os parâmetros logicamente (ex: 3 vetores de 2 componentes, ou 2 vetores de 3 componentes), mas o layout da struct na memória exige uma ordem física diferente.

---

### 3. Mapeamento de Offsets da Estrutura (`this`)
A função escreve 6 `DWORDs` (4 bytes cada) em offsets específicos. O tamanho mínimo da struct é **0x34 bytes (52 bytes)**.

| Offset | Fonte (Parâmetro) | Nome de Campo Sugerido *(inferência)* |
| :--- | :--- | :--- |
| `+0x0C` | `param_2` | `campo_0C` / `vetorA_x` / `matriz_00` |
| `+0x10` | `param_5` | `campo_10` / `vetorA_y` / `matriz_01` |
| `+0x1C` | `param_3` | `campo_1C` / `vetorB_x` / `matriz_10` |
| `+0x20` | `param_6` | `campo_20` / `vetorB_y` / `matriz_11` |
| `+0x2C` | `param_4` | `campo_2C` / `vetorC_x` / `matriz_20` |
| `+0x30` | `param_7` | `campo_30` / `vetorC_y` / `matriz_21` |

**Padrão de Layout Observado:**
*   Pares contíguos: `(0xC, 0x10)`, `(0x1C, 0x20)`, `(0x2C, 0x30)` — espaçamento de 4 bytes (1 `DWORD`).
*   Gaps entre pares: `0x10 -> 0x1C` (12 bytes / 3 `DWORDs`), `0x20 -> 0x2C` (12 bytes / 3 `DWORDs`).
*   **Hipótese Forte:** A struct contém **3 vetores 2D (ou pares de floats)** separados por **padding ou 3 campos extras** (ex: `Z`, `W`, flags, ponteiros) nos gaps. Comum em estruturas de vértice, matrizes 3x4 parciais ou dados de física/renderização do Blitz3D.

---

### 4. Passo a Passo (Lógica da Função)
1.  Recebe ponteiro `this` (`param_1`) e 6 valores de 32 bits via stack.
2.  Escreve `param_2` em `[this + 0xC]`.
3.  Escreve `param_5` em `[this + 0x10]` (par contíguo com anterior).
4.  Escreve `param_3` em `[this + 0x1C]` (início do 2º bloco).
5.  Escreve `param_6` em `[this + 0x20]` (par contíguo com anterior).
6.  Escreve `param_4` em `[this + 0x2C]` (início do 3º bloco).
7.  Escreve `param_7` em `[this + 0x30]` (par contíguo com anterior).
8.  Retorna (`void`).

---

### 5. Globais / Estruturas Relacionadas
*   **Nenhuma global acessada diretamente.** A função opera puramente no buffer apontado por `this`.
*   **Estrutura Alvo:** Provavelmente um objeto gerenciado pelo motor (entidade, malha, vértice, partícula, ou struct de transformação customizada).
*   **Contexto BBB3D/Casa dos Artistas:** Pode ser inicialização de dados de **vértice personalizado** (formato FVF customizado), **chave de animação** (chave de posição/rotação/escala), ou **propriedades de entidade** estendidas.

---

### 6. Chamadas Importantes
*   **Nenhuma.** Função *leaf* (apenas escrita de memória).

---

### 7. Pseudocódigo Limpo (C Style)

```c
// Definição inferida da struct alvo (layout parcial)
typedef struct _BlocoDados_1002CAD0 {
    // +0x00 a +0x0B: Cabeçalho / VTable / Outros campos (12 bytes)
    char _padding_00[0xC]; 
    
    // Bloco 1 (Offset 0xC)
    uint32_t campo_0C; // param_2
    uint32_t campo_10; // param_5
    
    // +0x14 a +0x1B: Gap / Padding / Campos desconhecidos (12 bytes)
    char _gap_14[0xC]; 
    
    // Bloco 2 (Offset 0x1C)
    uint32_t campo_1C; // param_3
    uint32_t campo_20; // param_6
    
    // +0x24 a +0x2B: Gap / Padding / Campos desconhecidos (12 bytes)
    char _gap_24[0xC]; 
    
    // Bloco 3 (Offset 0x2C)
    uint32_t campo_2C; // param_4
    uint32_t campo_30; // param_7
    
    // Tamanho mínimo: 0x34 bytes
} BlocoDados_1002CAD0;

// Assinatura original provável (agrupamento lógico: 3 pares/vetores)
// void __thiscall InicializarTresPares(BlocoDados_1002CAD0* this, 
//                                      uint32_t par1_a, uint32_t par2_a, uint32_t par3_a, 
//                                      uint32_t par1_b, uint32_t par2_b, uint32_t par3_b);

void __thiscall FUN_1002cad0(BlocoDados_1002CAD0* this, 
                             uint32_t p1_a, uint32_t p2_a, uint32_t p3_a, 
                             uint32_t p1_b, uint32_t p2_b, uint32_t p3_b)
{
    // Escrita na ordem física da memória (layout da struct)
    this->campo_0C = p1_a;  // param_2
    this->campo_10 = p1_b;  // param_5
    
    this->campo_1C = p2_a;  // param_3
    this->campo_20 = p2_b;  // param_6
    
    this->campo_2C = p3_a;  // param_4
    this->campo_30 = p3_b;  // param_7
}
```

---

### 8. Observações Finais & Inferências
*   **(Inferência Forte)** A função é um *setter* em bloco (*bulk setter*) para 3 pares de `DWORDs` (ex: 3 `Vector2`, 3 `Vec2` de UVs, 3 linhas de uma matriz 3x2, ou componentes X/Y de 3 vetores 3D ignorando Z).
*   **(Inferência Média)** Os gaps de 12 bytes (`0xC`) entre os pares sugerem fortemente que a struct original tem campos `Z` (float), `W` (float) e talvez `flags`/`ptr` entre os componentes X/Y, ou que é uma struct de vértice com `Position (x,y,z)`, `Normal (x,y,z)`, `TexCoord (u,v)` — onde esta função seta apenas X/Y de Position, X/Y de Normal e U/V de TexCoord.
*   **(Inferência Leve)** Nomes sugeridos baseados no contexto Blitz3D: `Entity_SetTransformRows`, `Vertex_SetXYComponents`, `AnimKey_SetPosRotScaleXY`.