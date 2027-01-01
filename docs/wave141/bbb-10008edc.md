# Relatório de Análise: `FUN_10008edc`

## 1. Informações Gerais
*   **Endereço:** `0x10008EDC`
*   **Convenção de Chamada:** `__thiscall` (implícito `this` em `ECX`, aqui mapeado para `param_1`)
*   **Tipo de Retorno:** `void`

## 2. Nome Provável
*   **`Vector3_CopyWithMask`** ou **`Vec3_CopyComponents`** (inferência)
*   **Razão:** A função copia componentes (X, Y, Z) de um vetor origem para um vetor destino, selecionando quais componentes copiar através de uma máscara de bits (`param_3`). O deslocamento `+3` (0xC bytes) sugere fortemente uma estrutura de 3 `floats`/`ints` (12 bytes), típica de `Vector3` ou `Vec3` em engines 3D como Blitz3D.

## 3. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` / `src` | `Vector3*` / `float*` | Ponteiro para o vetor **origem**. |
| `param_2` | `dest` | `Vector3*` / `float*` | Ponteiro para o vetor **destino** (escrita). |
| `param_3` | `mask` | `uint8_t` / `byte` | **Máscara de bits** controlando quais componentes copiar e de qual offset da origem. |

### Detalhes da Máscara (`param_3`) (inferência)
| Bit | Valor | Componente Afetado | Comportamento se Setado (1) | Comportamento se Limpo (0) |
| :--- | :--- | :--- | :--- | :--- |
| **Bit 0** | `0x1` | **X** (Índice 0) | Lê da **segunda metade** da estrutura origem (`src + 3`). | Lê do **início** da estrutura origem (`src + 0`). |
| **Bit 1** | `0x2` | **Y** (Índice 1) | Lê do **início** da estrutura origem (`src + 0`). | Lê da **segunda metade** da estrutura origem (`src + 3`). |
| **Bit 2** | `0x4` | **Z** (Índice 2) | Lê do **início** da estrutura origem (`src + 0`). | Lê da **segunda metade** da estrutura origem (`src + 3`). |

> **Nota:** A lógica dos bits 1 e 2 é **invertida** em relação ao bit 0 (teste `== 0` vs `!= 0`).

## 4. Estruturas e Offsets (Inferência)
Assumindo `Vector3` como `float[3]` (tamanho 0xC bytes):

```c
struct Vector3 { // Tamanho: 0xC
    float x; // Offset 0x0
    float y; // Offset 0x4
    float z; // Offset 0x8
};
```
*   **Offset `+3` (em `undefined4*`):** Equivale a **+12 bytes (0xC)**, ou seja, o início de um **segundo `Vector3`** adjacente na memória (ex: `Vector3 src[2]`).
*   A função trata `param_1` como um array de 6 floats (2 Vector3s consecutivos).

## 5. Passo a Passo (Lógica Interna)
1.  **Calcula ponteiro para componente Z (Índice 2) da origem:**
    *   Base: `src + 3` (Segundo Vector3).
    *   Se **Bit 2 (0x4) == 0**: Usa `src + 3` (Segundo Vector3).
    *   Se **Bit 2 (0x4) != 0**: Usa `src + 0` (Primeiro Vector3).
    *   Salva valor em `uVar1`.
2.  **Calcula ponteiro para componente Y (Índice 1) da origem:**
    *   Base: `src + 3` (Segundo Vector3).
    *   Se **Bit 1 (0x2) == 0**: Usa `src + 0` (Primeiro Vector3).
    *   Se **Bit 1 (0x2) != 0**: Usa `src + 3` (Segundo Vector3).
    *   Salva valor em `uVar2`.
3.  **Calcula ponteiro para componente X (Índice 0) da origem:**
    *   Base: `src + 0` (Primeiro Vector3).
    *   Se **Bit 0 (0x1) != 0**: Usa `src + 3` (Segundo Vector3).
    *   Salva ponteiro base final em `param_1` (reutiliza variável local).
4.  **Escreve no Destino (`param_2`):**
    *   `dest[0] (X)` = Valor do ponteiro X calculado.
    *   `dest[1] (Y)` = `uVar2` (Valor Y calculado).
    *   `dest[2] (Z)` = `uVar1` (Valor Z calculado).

## 6. Chamadas Importantes
*   **Nenhuma.** Função puramente de manipulação de memória/registradores (leaf function).

## 7. Pseudocódigo Limpo (C)

```c
// Inferência: Estrutura de 3 floats (Vector3)
typedef float Vec3[3]; 

// Máscaras para legibilidade (inferência)
#define MASK_X_SRC_SECOND  0x01 // Bit 0: X vem do segundo vetor (src+3)
#define MASK_Y_SRC_FIRST   0x02 // Bit 1: Y vem do primeiro vetor (src+0) -- Lógica Invertida
#define MASK_Z_SRC_FIRST   0x04 // Bit 2: Z vem do primeiro vetor (src+0) -- Lógica Invertida

void __thiscall Vector3_CopyWithMask(const Vec3* src, Vec3* dest, uint8_t mask)
{
    // src aponta para um array de 2 Vec3: src[0] e src[1] (src+3 em float*)
    const float* src_base = (const float*)src;
    const float* src_second = src_base + 3; // src[1]

    // --- Seleção do componente Z (Índice 2) ---
    // Se Bit 2 (0x4) SET -> usa src[0].z (src_base[2])
    // Se Bit 2 (0x4) CLR -> usa src[1].z (src_second[2])
    float val_z = (mask & 0x4) ? src_base[2] : src_second[2];

    // --- Seleção do componente Y (Índice 1) ---
    // Se Bit 1 (0x2) SET -> usa src[1].y (src_second[1])
    // Se Bit 1 (0x2) CLR -> usa src[0].y (src_base[1])
    // NOTA: Lógica invertida em relação ao Bit 0 e 2 (testa == 0)
    float val_y = (mask & 0x2) ? src_second[1] : src_base[1];

    // --- Seleção do componente X (Índice 0) ---
    // Se Bit 0 (0x1) SET -> usa src[1].x (src_second[0])
    // Se Bit 0 (0x1) CLR -> usa src[0].x (src_base[0])
    const float* ptr_x = (mask & 0x1) ? src_second : src_base;

    // --- Escrita no Destino ---
    dest[0] = ptr_x[0]; // X
    dest[1] = val_y;    // Y
    dest[2] = val_z;    // Z
}
```

## 8. Casos de Uso Comuns (Inferência)
*   **`mask = 0x0`**: Copia `src[1]` (segundo vetor) para `dest`.
*   **`mask = 0x7` (0b111)**: Copia `src[0]` (primeiro vetor) para `dest`.
*   **`mask = 0x1`**: Copia X de `src[1]`, Y de `src[0]`, Z de `src[1]` (Swizzle/Shuffle).
*   **Interpolação/Morphing:** Permite montar um vetor resultado pegando componentes de dois vetores fonte distintos (`src[0]` e `src[1]`) em uma única chamada, útil para blending de vértices ou animação.