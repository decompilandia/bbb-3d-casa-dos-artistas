## Relatório de Análise: `FUN_100bb1f4`

### 1. Nome Provável
**`MemClear`** ou **`ZeroMemory`** (inferência)  
*Wrapper para zerar um bloco de memória.*

---

### 2. Parâmetros
| Ordem | Tipo | Nome | Descrição |
|-------|------|------|-----------|
| 1 | `void *` | `dest` | Ponteiro para o buffer de destino a ser preenchido com zeros. |
| 2 | `size_t` | `size` | Quantidade de bytes a zerar a partir de `dest`. |

---

### 3. Passo a Passo
1. Chama `_memset` passando o ponteiro de destino (`param_1`), o valor `0` e o tamanho (`param_2`).
2. Retorna ao chamador (função `void`, sem valor de retorno).

---

### 4. Globais / Estruturas (offsets)
*Nenhuma global ou estrutura acessada diretamente.*

---

### 5. Chamadas Importantes
| Endereço | Função | Convenção | Observação |
|----------|--------|-----------|------------|
| `_memset` | CRT `memset` | `cdecl` | Preenche `size` bytes em `dest` com `0`. |

---

### 6. Pseudocódigo Limpo
```c
void MemClear(void *dest, size_t size)
{
    memset(dest, 0, size);
}
```