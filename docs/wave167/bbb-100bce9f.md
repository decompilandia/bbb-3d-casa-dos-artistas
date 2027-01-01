# Relatório de Análise: `FUN_100bce9f`

## 1. Nome Provável
`AllocZeroMemory` / `MemAllocClear` (inferência)  
Função utilitária para alocar memória e preencher com zeros (similar a `calloc`).

## 2. Parâmetros
| Reg/Stack | Tipo | Nome | Descrição |
|-----------|------|------|-----------|
| `param_1` | `undefined4` | `allocContext` | Contexto/handle do allocador customizado (passado para `FUN_100b8d4f`). |
| `param_2` | `int` | `count` | Quantidade de elementos (multiplicador). |
| `param_3` | `int` | `elementSize` | Tamanho de cada elemento em bytes. |

**Retorno:** `void *` — ponteiro para o bloco alocado e zerado, ou `NULL` se falha (depende de `FUN_100b8d4f`).

## 3. Passo a Passo
1. **Calcula tamanho total**  
   `_Size = param_2 * param_3` (total de bytes).
2. **Aloca memória**  
   Chama `FUN_100b8d4f(param_1, _Size)` → retorna `_Dst`.
3. **Zera o bloco**  
   - Se `_Size ≤ 0x8000` (32 KiB):  
     `_memset(_Dst, 0, _Size)` — única chamada.  
   - Se `_Size > 0x8000`:  
     - Zera primeiros `0x8000` bytes.  
     - Zera o restante (`_Size - 0x8000`) a partir do offset `0x8000`.
4. **Retorna** `_Dst`.

## 4. Globais / Estruturas (offsets)
Nenhum global ou estrutura acessado diretamente.  
Apenas constante literal `0x8000` (32 KiB) usada como limite de chunk para `memset`.

## 5. Chamadas Importantes
| Endereço | Função | Propósito |
|----------|--------|-----------|
| `FUN_100b8d4f` | Allocador customizado | Aloca `_Size` bytes usando contexto `param_1`. |
| `_memset` (CRT) | Preenchimento de memória | Zera o bloco alocado (uma ou duas chamadas). |

## 6. Pseudocódigo Limpo
```c
void *AllocZeroMemory(void *allocContext, int count, int elementSize)
{
    size_t totalSize = (size_t)count * (size_t)elementSize;
    void *ptr = CustomAlloc(allocContext, totalSize);   // FUN_100b8d4f
    if (!ptr) return NULL;                              // (inferência: propagação de falha)

    const size_t CHUNK_LIMIT = 0x8000;                  // 32 KiB
    if (totalSize <= CHUNK_LIMIT) {
        memset(ptr, 0, totalSize);
    } else {
        memset(ptr, 0, CHUNK_LIMIT);
        memset((uint8_t *)ptr + CHUNK_LIMIT, 0, totalSize - CHUNK_LIMIT);
    }
    return ptr;
}
```

> **Notas**  
> - A divisão em dois `memset` para blocos > 32 KiB sugere mitigação de limite interno do `memset` ou otimização de cache (inferência).  
> - `FUN_100b8d4f` é o allocador real; seu comportamento de falha não é visível aqui.