# Relatório de Análise: `FUN_1002eecc` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Identificação da Função
| Atributo | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1002EECC` |
| **Convenção de Chamada** | `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`) |
| **Nome Provável** | `SetVector3`, `SetPosition`, `SetRotation` ou `CopyVec3ToOffsets` |
| **Tipo de Retorno** | `void` |

## 2. Parâmetros
| Reg/Stack | Nome (Ghidra) | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `ClassInstance*` | Ponteiro para a instância do objeto (entidade, nó, câmera, etc.). |
| `Stack[+4]` / `param_2` | `srcVec` | `const float*` / `const Vec3*` | Ponteiro para array de 3 `float` (ou `int` bruto) representando X, Y, Z. |

## 3. Análise Passo a Passo
1.  **Acesso ao `this`**: A função recebe o ponteiro do objeto (`param_1`).
2.  **Leitura da Fonte**: Lê 3 valores consecutivos de 4 bytes (`undefined4`) a partir do ponteiro `param_2` (índices 0, 1, 2).
3.  **Escrita no Destino**: Escreve esses 3 valores nos offsets **`0x40`**, **`0x44`** e **`0x48`** da estrutura do objeto `param_1`.
4.  **Retorno**: Retorna `void` (sem valor de retorno explícito).

## 4. Globais, Estruturas e Offsets (Inferidos)
> **Nota:** Offsets e nomes de estruturas são **inferências** baseadas em padrões comuns de engine Blitz3D (BB3D) e layout de memória.

| Offset (Hex) | Offset (Dec) | Nome Provável (Inferência) | Tamanho | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `+0x40` | `+64` | `position.x` / `vec.x` | 4 bytes | Componente X do vetor (posição, rotação ou escala). |
| `+0x44` | `+68` | `position.y` / `vec.y` | 4 bytes | Componente Y do vetor. |
| `+0x48` | `+72` | `position.z` / `vec.z` | 4 bytes | Componente Z do vetor. |

**Estrutura Parcial Inferida (`Entity` / `TEntity` / `BBEntity`):**
```c
struct BBEntity { // Tamanho mínimo estimado: 0x4C+ bytes
    // ... campos anteriores (0x00 - 0x3C) ...
    // Provavelmente: vtable, flags, parent, child, sibling, name ptr, etc.
    
    float pos_x;  // Offset 0x40
    float pos_y;  // Offset 0x44
    float pos_z;  // Offset 0x48
    // ... possivelmente mais campos (rotação, escala, matrix) ...
};
```
*Contexto Blitz3D:* Em BB3D, a posição mundial/local costuma ficar nesses offsets (0x40-0x48) na estrutura `TEntity` ou `TMesh`. A rotação (Euler) costuma seguir em `0x4C-0x54` e a escala em `0x58-0x5C`.

## 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada externa (`CALL`)** detectada no corpo da função.
*   Operação puramente de **movimentação de memória** (cópias de registradores/stack para memória).
*   Dependência: Requer que `param_1` seja um ponteiro válido para uma estrutura com pelo menos `0x4C` bytes alocados.
*   Dependência: Requer que `param_2` aponte para memória legível com 3 `dwords` (12 bytes).

## 6. Pseudocódigo Limpo (Estilo C++)

```cpp
// Inferência: Define os componentes de um Vetor3 (Posição/Rotação/Escala) na entidade.
// Offsets 0x40, 0x44, 0x48 correspondem tipicamente a X, Y, Z da Posição Local/Mundial.
void __thiscall Entity::SetVector3(float* srcVec) 
{
    // Validação implícita: assume this != nullptr e srcVec != nullptr
    
    // Cópia componente a componente (otimizado pelo compilador para MOV diretos)
    this->field_40_x = srcVec[0]; // Offset 0x40
    this->field_44_y = srcVec[1]; // Offset 0x44
    this->field_48_z = srcVec[2]; // Offset 0x48
    
    // Sem retorno
}
```

### Variante com Struct `Vec3` (Se a engine definir):
```cpp
struct Vec3 { float x, y, z; };

void __thiscall Entity::SetPosition(const Vec3* src) // Ou SetRotation/Scale
{
    // Offsets 0x40-0x48 mapeiam exatamente para Vec3
    *reinterpret_cast<Vec3*>(reinterpret_cast<uintptr_t>(this) + 0x40) = *src;
}
```

## 7. Observações Finais
*   **Otimização:** O compilador gerou 3 `MOV` independentes em vez de `REP MOVSD` ou `MEMCPY` devido ao tamanho fixo e alinhamento conhecido (12 bytes).
*   **Uso Comum:** Provavelmente chamado internamente por `EntityPosition()`, `EntityRotation()` ou `ScaleEntity()` da API Blitz3D quando passam um array `float[3]` ou struct `Vec3`.
*   **Perigo:** Não há verificação de `nullptr`. Passar `param_2` inválido causa *Access Violation* (Crash).