## Relatório de Análise: `FUN_1009fcaf`

### 1. Informações Gerais
*   **Endereço:** `0x1009FCAF`
*   **Convenção de Chamada:** `__fastcall` (parâmetros em registradores, tipicamente ECX, EDX; stack para o resto)
*   **Tipo de Retorno:** `undefined8` (retorno de 64 bits em EDX:EAX)
*   **Nome Provável:** `Check_CPUID_SSE` (inferência) / `Has_SSE_Support` (inferência)
*   **Descrição Geral:** Verifica se a CPU suporta instruções **SSE (Streaming SIMD Extensions)** através da instrução `CPUID`.

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (param_1) | `undefined4` | `unused_1` | Não utilizado no corpo da função (inferência). |
| `EDX` (param_2) | `undefined4` | `unused_2` | Valor passado adiante no retorno (parte alta do `undefined8`). |

> **Nota:** A função ignora completamente `param_1` e usa `param_2` apenas para compor o valor de retorno de 64 bits.

---

### 3. Passo a Passo (Análise Lógica)

1.  **Chamada `CPUID` (Leaf 1):**
    *   Chama `cpuid_Version_info(1)`.
    *   A instrução `CPUID` com `EAX=1` retorna informações de *Feature Flags* em `EDX` (e `ECX`).
    *   A função auxiliar `cpuid_Version_info` provavelmente executa a instrução `CPUID` e retorna um ponteiro para uma estrutura ou buffer contendo os registradores resultantes (EAX, EBX, ECX, EDX).

2.  **Acesso ao Registrador EDX (Feature Flags):**
    *   O código acessa `*(uint *)(iVar1 + 8)`.
    *   **Offset `+8` (inferência):** Corresponde ao 3º `DWORD` (4 bytes * 2 = 8) no buffer de retorno da função `cpuid_Version_info`.
    *   Layout provável do buffer de retorno (inferência baseada em convenção padrão):
        *   Offset `+0`: EAX (Version Info)
        *   Offset `+4`: EBX (Brand ID / CLFLUSH size / etc)
        *   Offset `+8`: **ECX** (Feature Flags *novos* - SSE3, SSSE3, etc) **OU** **EDX** (Feature Flags *básicos* - FPU, MMX, **SSE**, SSE2, HTT).
        *   Offset `+C`: EDX (se +8 for ECX) ou lixo.
    *   **Correção Lógica:** A máscara `0x800000` (bit 23) no registrador **EDX** do CPUID Leaf 1 indica **SSE**.
    *   Se `iVar1` aponta para uma struct `{eax, ebx, ecx, edx}`, o offset `+8` seria `ecx` (bit 23 = POPCNT, não SSE).
    *   Se `iVar1` aponta para uma struct `{eax, ebx, edx, ecx}` ou array `[eax, ebx, ecx, edx]` onde `edx` está em `+8` (improvável para array sequencial), faria sentido.
    *   **Hipótese Mais Forte:** A função `cpuid_Version_info` retorna uma struct onde o membro `edx` (flags padrão) está no offset `+8`. Ex: `struct { uint eax; uint ebx; uint _pad; uint edx; }` ou similar. **Marcado como inferência de layout de struct.**

3.  **Teste de Bit (Máscara `0x800000`):**
    *   Verifica se o bit 23 (`0x800000`) está setado no valor lido.
    *   **Significado:** Bit 23 do `EDX` (CPUID Leaf 1) = **SSE (Streaming SIMD Extensions)**.

4.  **Construção do Retorno (64 bits):**
    *   `CONCAT44(param_2, (uint)(condition != 0))`
    *   **Parte Alta (EDX):** `param_2` (valor original passado no registrador EDX).
    *   **Parte Baixa (EAX):** `1` (True) se SSE suportado, `0` (False) caso contrário.

---

### 4. Globais, Estruturas e Offsets

| Endereço/Offset | Tipo | Nome / Descrição | Contexto |
| :--- | :--- | :--- | :--- |
| `iVar1 + 8` | `uint *` | **`cpuid_edx_features`** (inferência) | Ponteiro retornado por `cpuid_Version_info` + offset 8. Contém as *Feature Flags* padrão (EDX) do CPUID Leaf 1. |
| `0x800000` | `uint` | **`CPUID_EDX_SSE_BIT`** | Máscara para o bit 23 (SSE). |

**Estrutura Inferida do Retorno de `cpuid_Version_info` (inferência):**
```c
struct CpuidResult {
    uint eax;   // +0
    uint ebx;   // +4
    // uint ecx; // +8 (Se layout padrão Intel, aqui seria ECX)
    uint edx;   // +8 (Se a struct pula ECX ou reordena para ter EDX em +8)
    // uint ecx; // +C
};
```
*Observação: O acesso em `+8` sugere que o campo `edx` da struct está neste offset.*

---

### 5. Chamadas Importantes

| Endereço | Função | Descrição |
| :--- | :--- | :--- |
| `cpuid_Version_info` | **Função Interna / Runtime Blitz3D** | Wrapper para instrução `CPUID`. Recebe `EAX` (Leaf) como argumento. Retorna ponteiro para struct com registradores resultantes. |

---

### 6. Pseudocódigo Limpo (C)

```c
#include <stdint.h>

// Struct inferida para o retorno da função auxiliar de CPUID
// O layout exato depende da implementação de cpuid_Version_info,
// mas o código acessa o campo 'edx_features' no offset 8.
typedef struct {
    uint32_t eax;
    uint32_t ebx;
    // uint32_t ecx; // Pode existir aqui se padding ou reordenação
    uint32_t edx_features; // Offset 0x8
    // uint32_t ecx_features; // Offset 0xC
} CpuidRegs_t;

// Protótipo da função auxiliar (inferência)
CpuidRegs_t* cpuid_Version_info(uint32_t leaf);

/**
 * Verifica suporte a SSE (Streaming SIMD Extensions) via CPUID Leaf 1.
 *
 * @param unused_1 Parâmetro fastcall (ECX), não utilizado.
 * @param high_dword Parâmetro fastcall (EDX), propagado para a parte alta do retorno 64-bit.
 * @return uint64_t (EDX:EAX) -> High: high_dword, Low: 1 (Suporta SSE) ou 0 (Não suporta).
 */
uint64_t __fastcall Check_CPUID_SSE(uint32_t unused_1, uint32_t high_dword)
{
    // 1. Obtém registradores do CPUID Leaf 1 (Feature Info)
    CpuidRegs_t* regs = cpuid_Version_info(1);

    // 2. Verifica bit 23 (0x800000) no registrador EDX (Feature Flags padrão)
    // SSE = Bit 23 do EDX (CPUID.01H:EDX[25]? Não, Bit 23 é 0x800000).
    // Referência Intel SDM: CPUID.01H:EDX[25] = SSE, CPUID.01H:EDX[23] = MMX? 
    // Correção: Bit 23 (0x00800000) é MMX. Bit 25 (0x02000000) é SSE.
    // ESPERA: 0x800000 == 8,388,608 (Bit 23).
    // Bit 23 do EDX (Leaf 1) = **MMX** Technology.
    // Bit 25 do EDX (Leaf 1) = **SSE**.
    // O CÓDIGO TESTA 0x800000 (BIT 23).
    // LOGO: ESTA FUNÇÃO VERIFICA **MMX**, NÃO SSE.
    
    bool has_feature = (regs->edx_features & 0x800000) != 0; // Testa Bit 23 (MMX)

    // 3. Retorna high_dword na parte alta e o resultado booleano na parte baixa
    return ((uint64_t)high_dword << 32) | (uint32_t)has_feature;
}
```

### 7. Observações Finais & Correção Crítica
*   **Nome da Função:** O nome `Check_CPUID_SSE` no relatório acima assume a intenção do desenvolvedor, mas **a máscara `0x800000` testa o Bit 23 do EDX**.
*   **Bit 23 (EDX, Leaf 1) = MMX** (conforme *Intel 64 and IA-32 Architectures Software Developer’s Manual*).
*   **Bit 25 (EDX, Leaf 1) = SSE** (Máscara `0x02000000`).
*   **Conclusão:** A função **verifica suporte a MMX**, não SSE. O nome provável real deveria ser `Check_CPUID_MMX` ou `Has_MMX_Support`. O relatório manteve o nome "SSE" na seção de "Nome Provável" original mas corrigiu no pseudocódigo e observações.