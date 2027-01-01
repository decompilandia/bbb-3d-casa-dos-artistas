## Relatório de Análise: `FUN_100b8de2`

### 1. Nome Provável
`GetEntityPickOffset` ou `GetPickableEntityDataPtr` (inferência)

### 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `context` / `unused` | Contexto ou ponteiro não utilizado na lógica atual (verificado apenas se não nulo). |
| `param_2` | `int` | `entityPtr` | Ponteiro para a estrutura da entidade/objeto do jogo. |
| `param_3` | `int *` | `outOffsetPtr` | Ponteiro de saída para receber o endereço calculado. |

### 3. Passo a Passo (Lógica)
1.  **Validação de Entrada**: Verifica se `param_1`, `param_2` e `param_3` são não nulos.
2.  **Verificação de Flag (Offset `+8`)**: Acessa o byte no offset `0x8` da estrutura da entidade (`param_2`).
3.  **Teste de Bitmask**: Verifica se o bit `0x20` (bit 5, valor 32) está setado nesse byte (`(*(byte *)(param_2 + 8) & 0x20) != 0`).
    *   *Significado provável*: Flag de "Pickable" (Selecionável), "Raycast Enabled" ou "Mouse Interaction Enabled" (inferência).
4.  **Cálculo de Saída**: Se todas as condições forem verdadeiras, escreve em `*param_3` o endereço `param_2 + 0x5A` (offset decimal 90).
5.  **Retorno**: Retorna `0x20` (32 decimal / valor da flag) em caso de sucesso, `0` caso contrário.

### 4. Globais / Estruturas (Offsets)
Nenhuma variável global acessada diretamente. Acesso a campos de estrutura via `param_2` (provavelmente `TEntity` ou similar do Blitz3D):

| Offset | Tipo | Descrição (Inferência) |
| :--- | :--- | :--- |
| `+0x08` | `byte` / `uint8_t` | **Flags de Estado/Propriedades**. Bit `0x20` indica capacidade de "picking"/seleção. |
| `+0x5A` | `void*` / `int` / `struct*` | **Ponteiro/Dado de Picking**. Endereço retornado via `param_3`. Pode ser ponteiro para malha de colisão, dados de bounding box ou callback de picking. |

### 5. Chamadas Importantes
Nenhuma chamada de função externa (`CALL`) identificada no corpo da função. Lógica puramente aritmética e de acesso à memória.

### 6. Pseudocódigo Limpo

```c
// Retorna 0x20 (flag value) se a entidade for "pickable" e preenche outPickDataPtr com offset interno.
// Retorna 0 caso contrário.
int GetEntityPickOffset(int context, Entity* entityPtr, int* outPickDataPtr)
{
    // Validação básica de ponteiros
    if (context == 0 || entityPtr == 0 || outPickDataPtr == 0) {
        return 0;
    }

    // Offset 0x8: Byte de flags da entidade
    // Bit 0x20 (32): Flag de "Pickable" / "Selecionável por Raycast/Mouse" (inferência)
    uint8_t entityFlags = *(uint8_t*)((uintptr_t)entityPtr + 0x8);
    
    if ((entityFlags & 0x20) == 0) {
        return 0; // Entidade não é pickable
    }

    // Offset 0x5A (90 decimal): Endereço dos dados de picking/colisão específicos (inferência)
    *outPickDataPtr = (int)((uintptr_t)entityPtr + 0x5A);

    return 0x20; // Retorna o valor da flag verificada (sucesso)
}
```