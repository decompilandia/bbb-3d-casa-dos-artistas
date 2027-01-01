## Relatório de Análise: `FUN_100af7d0` (Bit Reverse 32-bit)

### 1. Nome Provável
**`BitReverse32`** / **`ReverseBits`** / **`MirrorBits`**  
*(Inferência: Implementação padrão de reversão de bits de 32 bits via método "Divide and Conquer" / SWAR [SIMD Within A Register]).*

---

### 2. Assinatura da Função
```c
uint32_t BitReverse32(uint32_t value);
```
*   **Parâmetro:** `value` (uint32_t) — Valor de entrada cujos bits serão invertidos (bit 31 ↔ bit 0, bit 30 ↔ bit 1, etc.).
*   **Retorno:** `uint32_t` — Valor com a ordem dos bits completamente invertida.
*   **Convenção de Chamada:** `register` / `fastcall` (provavelmente `EAX`/`ECX`/`EDX` para parâmetro e `EAX` para retorno, típico de Blitz3D/MSVC x86).

---

### 3. Análise Passo a Passo (Lógica SWAR)

A função executa 4 estágios de trocas progressivas (16→8→4→2→1 bits), mas o código descompilado funde o primeiro estágio (troca de 16 bits) com o segundo (troca de 8 bits) na primeira linha.

| Estágio | Operação Lógica | Máscaras Envolvidas (Ideais) | Descrição |
| :--- | :--- | :--- | :--- |
| **1. Byte Swap (8-bit)** | `value = (value >> 24) | ((value >> 8) & 0xFF00) | ((value << 8) & 0xFF0000) | (value << 24);` | `0xFF00FF00`, `0x00FF00FF` | Inverte a ordem dos 4 bytes (Endianness swap). O código Ghidra faz isso via rotações e máscaras `0xFF00FF`. |
| **2. Nibble Swap (4-bit)** | `value = ((value & 0x0F0F0F0F) << 4) | ((value & 0xF0F0F0F0) >> 4);` | `0x0F0F0F0F`, `0xF0F0F0F0` | Troca os nibbles (4 bits) dentro de cada byte. Código usa `0xFF0F0F0F` / `0x0F0F0F0F` (artefato de descompilação no byte alto). |
| **3. Pair Swap (2-bit)** | `value = ((value & 0x33333333) << 2) | ((value & 0xCCCCCCCC) >> 2);` | `0x33333333`, `0xCCCCCCCC` | Troca pares de bits adjacentes. **Código Ghidra mostra `0xF3333333` (erro/artefato no byte alto, deveria ser `0x33333333` ou `0xCCCCCCCC`)**. |
| **4. Bit Swap (1-bit)** | `value = ((value & 0x55555555) << 1) | ((value & 0xAAAAAAAA) >> 1);` | `0x55555555`, `0xAAAAAAAA` | Troca bits adjacentes (par↔ímpar). **Código Ghidra mostra `0xD5555555` (artefato: bit 31 setado indevidamente, deveria ser `0x55555555`)**. |

> **Nota sobre Artefatos:** As constantes `0xF3333333` e `0xD5555555` são **erros do descompilador** (provavelmente confusão de sinal/sem sinal ou propagação de constante do byte alto). A lógica matemática exige `0x33333333`/`0xCCCCCCCC` e `0x55555555`/`0xAAAAAAAA`.

---

### 4. Globais / Estruturas (Offsets)
**Nenhuma.** Função *leaf* (folha), puramente computacional, sem acesso a memória global, estruturas (`this`), ou estado do motor.

---

### 5. Chamadas Importantes
**Nenhuma.** Implementação *inline* via instruções de registrador (`SHL`, `SHR`, `AND`, `OR`, `MOV`). Não chama `memcpy`, `__aulldiv`, nem APIs do Blitz3D (`bbBank`, `bbObject`, etc.).

---

### 6. Pseudocódigo Limpo (C99 / Portable)

```c
#include <stdint.h>

/**
 * Inverte a ordem dos bits de um inteiro de 32 bits.
 * Ex: 0x80000000 -> 0x00000001
 *     0x12345678 -> 0x1E6A2C48
 * 
 * @param x Valor de entrada.
 * @return Bits invertidos (bit 31 <-> 0, 30 <-> 1, ...).
 */
uint32_t BitReverse32(uint32_t x)
{
    // Estágio 1: Troca bytes (32-bit rotate/bswap)
    // Equivalente a: x = (x >> 24) | ((x >> 8) & 0xFF00) | ((x << 8) & 0xFF0000) | (x << 24);
    x = ((x & 0x00FF00FF) << 8) | ((x & 0xFF00FF00) >> 8); // Troca bytes dentro de half-words
    x = (x << 16) | (x >> 16);                              // Troca half-words (completa Byte Swap)

    // Estágio 2: Troca nibbles (4 bits)
    x = ((x & 0x0F0F0F0F) << 4) | ((x & 0xF0F0F0F0) >> 4);

    // Estágio 3: Troca pares de bits (2 bits)
    x = ((x & 0x33333333) << 2) | ((x & 0xCCCCCCCC) >> 2); // (inferência: máscara correta 0x33333333/0xCCCCCCCC)

    // Estágio 4: Troca bits adjacentes (1 bit) -> Reversão final
    x = ((x & 0x55555555) << 1) | ((x & 0xAAAAAAAA) >> 1); // (inferência: máscara correta 0x55555555/0xAAAAAAAA)

    return x;
}
```

#### Versão Otimizada Moderna (Intrinsics / C23)
```c
// GCC/Clang/MSVC (x86/x64/ARM) - Compila para instrução única (rbit, bswap, etc)
#include <bit> // C++20
// return std::bit_reverse(x); 

// Ou builtin GNU/Clang:
// return __builtin_bitreverse32(x);

// MSVC (x86/x64):
// return _byteswap_ulong(_bitreverse_ulong(x)); // _bitreverse não existe nativo, usar _rotl/_rotr ou asm
```

---

### 7. Contexto no Jogo (Blitz3D / BBB3D / Casa dos Artistas) — *Inferências*

1.  **Descompactação de Dados / Bitstream:** Leitura de streams bit-a-bit (ex: Huffman, LZ, formatos de arquivo `.b3d`, `.tex`, `.wav` customizados) onde a ordem dos bits é LSB-first (Little Endian bit order) mas o CPU lê MSB-first.
2.  **Morton Order (Z-Order Curve) / Quadtrees/Octrees:** Embora a reversão total não gere código de Morton diretamente (isso exige *bit-interleaving* / `Part1By1`), a reversão de bits é um primitivo usado em algumas implementações de **Hash Espacial** ou **Swizzling de Textura** (Twiddle/Untwiddle) em GPUs antigas (PS2, GameCube, Xbox original) onde o endereçamento de textura exige bits invertidos.
3.  **PRNG / Hashing:** Função de mistura (avalanche) para gerar seeds ou IDs únicos a partir de índices sequenciais.
4.  **Rede (Serialização):** Conversão de endianness de bits para protocolos de rede proprietários (raro, geralmente faz-se byte-swap).
5.  **Blitz3D Interno:** O motor Blitz3D usa manipulação de bits para flags de entidade, máscaras de colisão, e chaves de renderização. Uma função `ReverseBits` exposta via `Asm`/`DllCall` seria útil para mods/scripts.

**Probabilidade Maior:** **Rotina de "Bit Twiddling" para Swizzling de Textura (Untwiddle) ou Leitura de Bitstream LSB-first** em carregador de assets customizado do mod "Casa dos Artistas". A ausência de loops/branches sugere uso em *hot path* (descompressão, upload de textura, culling).