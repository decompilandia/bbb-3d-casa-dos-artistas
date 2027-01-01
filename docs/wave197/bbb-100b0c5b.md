## Relatório de Análise: `FUN_100b0c5b`

### 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100b0c5b` |
| **Convenção de Chamada** | `cdecl` (padrão x86 32-bit) |
| **Nome Provável** | `InicializarEstruturaContexto` / `SetupContextStruct` (inferência) |
| **Retorno** | `void` |

### 2. Parâmetros
| Ordem | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| 1 | `void *` | `pEstrutura` | Ponteiro para buffer/estrutura a ser inicializada (tamanho mínimo 0x14 bytes). |
| 2 | `int` | `valorParam2` | Valor inteiro armazenado no offset `0xC` e usado no cálculo do 3º argumento da chamada interna. |
| 3 | `undefined4` (provavelmente `int` ou `void*`) | `valorParam3` | Valor armazenado diretamente no offset `0x10`. |

### 3. Análise Passo a Passo
1.  **Zerar Memória**: Preenche os primeiros **20 bytes (0x14)** da estrutura apontada por `pEstrutura` com zeros (`_memset`).
2.  **Armazenar Param2**: Escreve `valorParam2` no offset **`0xC`** (12 decimal) da estrutura.
3.  **Armazenar Param3**: Escreve `valorParam3` no offset **`0x10`** (16 decimal) da estrutura.
4.  **Chamada de Configuração Adicional**: Chama `FUN_100afc8d` passando a estrutura (`pEstrutura`) e `valorParam2 * 2`.
5.  **Retorno**: Finaliza a função.

### 4. Estrutura de Dados Inferida (Offsets)
Com base nos acessos diretos (`*(int *)((int)param_1 + offset)`), a estrutura mínima tem **20 bytes (0x14)**.

```c
struct EstruturaContexto { // Tamanho: 0x14 (20 bytes)
    // Offset 0x00 a 0x0B: Campos zerados pelo memset (provavelmente ponteiros, contadores ou flags)
    char    padding_0x0[12];      // 0x00 - 0x0B
    
    // Offset 0x0C: Armazena param_2
    int     campo_param2;         // 0x0C
    
    // Offset 0x10: Armazena param_3
    undefined4 campo_param3;      // 0x10 (provavelmente int ou ponteiro)
    
    // Fim da estrutura (0x14)
};
```
*Nota: Os primeiros 12 bytes são zerados mas não escritos explicitamente depois, sugerindo estado inicial "nulo/vazio".*

### 5. Chamadas Importantes
| Endereço | Função | Argumentos | Propósito Provável |
| :--- | :--- | :--- | :--- |
| `0x100afc8d` | `FUN_100afc8d` | `(pEstrutura, valorParam2 * 2)` | Alocação de buffer interno, inicialização de array ou configuração de capacidade baseada no dobro de `param_2` (inferência). |

### 6. Pseudocódigo Limpo
```c
// Inicializa uma estrutura de contexto/estado com parâmetros básicos
// e delega configuração adicional (ex: alocação) para FUN_100afc8d.
void InicializarEstruturaContexto(EstruturaContexto *pEstrutura, int valorParam2, int valorParam3)
{
    // 1. Zera a estrutura inteira (20 bytes)
    memset(pEstrutura, 0, sizeof(EstruturaContexto)); // 0x14 bytes

    // 2. Define campos específicos
    pEstrutura->campo_param2 = valorParam2; // Offset 0xC
    pEstrutura->campo_param3 = valorParam3; // Offset 0x10

    // 3. Configuração secundária (capacidade = param2 * 2 ?)
    FUN_100afc8d(pEstrutura, valorParam2 * 2);
}
```