# Relatório de Análise: `FUN_100b2d7f`

## 1. Informações Gerais
*   **Endereço:** `0x100b2d7f`
*   **Nome Provável:** `CalculateAlignedSize` / `GetAlignedBlockSize` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D x86)
*   **Tipo de Retorno:** `uint` (tamanho em bytes, alinhado a 4 bytes)

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para uma estrutura/objeto gerenciado (provavelmente um `BBObject` ou similar). Se `NULL` (0), retorna 0. |

## 3. Análise Passo a Passo
1.  **Inicialização:** Define o valor de retorno `uVar1` como `0` (caso base para ponteiro nulo).
2.  **Verificação de Nulidade:** Testa se `param_1` é diferente de `0`.
3.  **Cálculo do Tamanho Base (Se válido):**
    *   Chama `FUN_100b2d53(param_1)` para obter o tamanho "bruto" ou necessário do objeto/bloco. O resultado é armazenado em `iVar2`.
4.  **Alinhamento de Memória (Align 4 bytes):**
    *   Adiciona `3` ao tamanho base (`iVar2 + 3U`).
    *   Aplica máscara bitwise `AND` com `0xfffffffc` (equivalente a `~3`).
    *   **Efeito:** Arredonda o valor para o **múltiplo de 4 mais próximo para cima** (ex: 1->4, 4->4, 5->8).
5.  **Retorno:** Retorna o tamanho alinhado calculado (`uVar1`).

## 4. Globais, Estruturas e Offsets
*   **Nenhum global acessado diretamente.**
*   **Nenhum offset de estrutura acessado diretamente** (o acesso à estrutura é delegado à função chamada `FUN_100b2d53`).

## 5. Chamadas Importantes
| Endereço | Nome Original | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100b2d53` | `FUN_100b2d53` | `GetRawObjectSize` / `GetTypeSize` (inferência) | Recebe o ponteiro do objeto (`param_1`) e retorna um tamanho inteiro (provavelmente baseado no tipo/vtable do objeto). |

## 6. Pseudocódigo Limpo (C)

```c
/**
 * Calcula o tamanho de memória alinhado a 4 bytes para um objeto gerenciado.
 * 
 * @param obj_ptr Ponteiro para o objeto (BBObject* ou similar). Pode ser NULL.
 * @return Tamanho em bytes alinhado para cima no múltiplo de 4. Retorna 0 se obj_ptr for NULL.
 */
uint32_t CalculateAlignedSize(void* obj_ptr)
{
    // Caso base: ponteiro nulo retorna tamanho 0
    if (obj_ptr == NULL) {
        return 0;
    }

    // Obtém o tamanho "bruto" necessário para o objeto (provavelmente via TypeInfo/VTable)
    // Inferência: FUN_100b2d53 lê o tipo do objeto e retorna sizeof(Type) ou tamanho do payload.
    int raw_size = GetRawObjectSize(obj_ptr); // FUN_100b2d53

    // Alinha para cima no múltiplo de 4 (Boundary de 4 bytes / DWORD)
    // Fórmula padrão: (size + alignment - 1) & ~(alignment - 1)
    // Aqui: (raw_size + 3) & 0xFFFFFFFC
    uint32_t aligned_size = (raw_size + 3) & ~3u;

    return aligned_size;
}
```