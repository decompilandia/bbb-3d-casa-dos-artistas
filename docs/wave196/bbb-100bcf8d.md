## Relatório de Análise: `FUN_100bcf8d`

### 1. Nome Provável
`ResetOrAllocBuffer_120Bytes` (inferência)  
*Justificativa:* A função garante que o ponteiro em `param_1` aponte para um bloco de memória de exatamente `0x120` (288) bytes, liberando o anterior se necessário, alocando novo se o tamanho solicitado for menor que o limite, e zerando a memória no final.

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4 *` | `ppBuffer` | Ponteiro para a variável que armazena o endereço do buffer (saída/entrada). |
| `param_2` | `uint` | `uRequestedSize` | Tamanho solicitado/verificado. Se `< 0x120`, ocorre realocação. |

---

### 3. Passo a Passo
1.  **Carrega Ponteiro Atual**: Lê o endereço atual do buffer armazenado em `*param_1` para `_Dst`.
2.  **Verifica Condição de Tamanho**: Compara `param_2` com `0x120` (288 decimal).
3.  **Liberação Condicional (Se `param_2 < 0x120`)**:
    *   Chama `FUN_100b8d3d(_Dst)` passando o buffer antigo (provável `free` ou destrutor).
    *   Chama `FUN_100b8cff(2)` para alocar nova memória (argumento `2` sugere *pool*, *heap* ou *flags* específico).
    *   Atualiza `*param_1` com o novo endereço retornado.
4.  **Zeramento**: Preenche a memória apontada por `_Dst` (seja a antiga ou a nova) com zeros, tamanho fixo `0x120` bytes (`memset(_Dst, 0, 0x120)`).
5.  **Retorno**: `void`.

---

### 4. Globais / Estruturas (Offsets)
*Nenhum global ou acesso a estrutura (offset) identificado diretamente no corpo desta função.*  
A função opera exclusivamente nos parâmetros e heap.

---

### 5. Chamadas Importantes
| Endereço | Nome Original | Assinatura Inferida | Função Provável |
| :--- | :--- | :--- | :--- |
| `FUN_100b8d3d` | `FUN_100b8d3d` | `void FreeBuffer(void *ptr)` | Libera buffer anterior (inferência). |
| `FUN_100b8cff` | `FUN_100b8cff` | `void * AllocBuffer(int pool_or_flags)` | Aloca novo buffer; recebe `2` como argumento (inferência). |
| `_memset` | `_memset` | `void * memset(void *dst, int val, size_t size)` | CRT: zera `0x120` bytes. |

---

### 6. Pseudocódigo Limpo
```c
// Tamanho fixo do buffer gerenciado (288 bytes)
#define MANAGED_BUFFER_SIZE 0x120

/**
 * Garante que 'ppBuffer' aponte para um bloco válido de MANAGED_BUFFER_SIZE bytes zerados.
 * Se 'uRequestedSize' for menor que o tamanho gerenciado, força realocação.
 * 
 * @param ppBuffer       Ponteiro para o ponteiro do buffer (entrada/saída).
 * @param uRequestedSize Tamanho de verificação para trigger de realocação.
 */
void ResetOrAllocBuffer_120Bytes(void **ppBuffer, uint32_t uRequestedSize)
{
    void *pCurrentBuffer = *ppBuffer;

    // Condição de realocação: tamanho solicitado menor que o tamanho fixo gerenciado
    if (uRequestedSize < MANAGED_BUFFER_SIZE)
    {
        // 1. Libera buffer antigo se existir
        if (pCurrentBuffer != NULL) // (inferência: proteção contra NULL)
        {
            FreeBuffer(pCurrentBuffer); // FUN_100b8d3d
        }

        // 2. Aloca novo buffer (flag/pool = 2)
        pCurrentBuffer = AllocBuffer(2); // FUN_100b8cff(2)
        *ppBuffer = pCurrentBuffer;
    }

    // 3. Zera o buffer (antigo ou novo) com tamanho fixo 0x120
    // ATENÇÃO: Se uRequestedSize >= 0x120 e pCurrentBuffer for menor que 0x120, isso causa buffer overflow.
    memset(pCurrentBuffer, 0, MANAGED_BUFFER_SIZE);
}
```

---

### 7. Observações de Segurança / Lógica (Inferências)
*   **Risco de Overflow**: O `memset` usa tamanho fixo `0x120` independentemente do tamanho real alocado por `AllocBuffer(2)`. Se `AllocBuffer` retornar bloco menor, haverá corrupção de heap.
*   **Lógica Invertida?**: A realocação ocorre quando `param_2 < 0x120`. Geralmente espera-se realocar se o pedido *excede* a capacidade. Isso sugere que `param_2` pode não ser "tamanho pedido", mas sim um *contador*, *ID de versão* ou *flag de estado* onde valores baixos indicam "reset necessário".
*   **Ponteiro Nulo**: Não há checagem de `NULL` antes de `FreeBuffer` nem após `AllocBuffer` no código original (inferência: `FreeBuffer` pode aceitar `NULL` ou `AllocBuffer` nunca falha/não retorna `NULL` neste engine).