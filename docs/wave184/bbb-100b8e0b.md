# Relatório de Análise: `FUN_100b8e0b`

## 1. Informações Gerais
*   **Endereço:** `0x100b8e0b`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D).
*   **Retorno:** `undefined4` (inteiro 32 bits, usado como booleano: 1 = Sucesso, 0 = Falha).
*   **Nome Provável:** `GetEntityFloatProperty` / `GetEntityRadius` / `GetEntityScale` (inferência baseada no offset `0x28` e tipo `float`).

## 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `entityPtr` / `context` | Ponteiro para estrutura de entidade/objeto (verificado se não nulo). |
| `param_2` | `int` | `targetEntityPtr` | Ponteiro para a entidade alvo da leitura (verificado flags e offset). |
| `param_3` | `double *` | `outValue` | Ponteiro para `double` de saída onde o valor `float` lido será convertido e armazenado. |

## 3. Análise Passo a Passo
1.  **Validação de Ponteiros de Entrada:** Verifica se `param_1` (entidade/contexto) **E** `param_2` (entidade alvo) **E** `param_3` (saída) são diferentes de `NULL` (0x0). Se qualquer um for nulo, falha imediata (retorna 0).
2.  **Verificação de Flag (Offset `+0x8`):** Lê um `byte` em `param_2 + 0x8`. Realiza `AND` bit a bit com `1` (`*(byte *)(param_2 + 8) & 1`).
    *   Se o bit 0 **não** estiver seto (resultado 0), a função falha (retorna 0).
    *   *Significado provável:* Flag de "ativo", "válido", "visível" ou "tipo específico habilitado" (inferência).
3.  **Leitura do Valor (Offset `+0x28`):** Lê um `float` (32 bits) do endereço `param_2 + 0x28`.
4.  **Conversão e Armazenamento:** Converte o `float` lido para `double` (64 bits) e armazena no endereço apontado por `param_3` (`*param_3 = ...`).
5.  **Sucesso:** Retorna `1`.

## 4. Globais, Estruturas e Offsets (Inferidos)
> **Nota:** Nenhuma variável global é acessada diretamente. Acesso é feito via ponteiros passados como parâmetro.

### Estrutura em `param_2` (Entidade Alvo)
| Offset | Tamanho | Tipo | Descrição Provável |
| :--- | :--- | :--- | :--- |
| `+0x08` | 1 Byte | `uint8_t` / `byte` | **Flags/Status**. Bit 0 (máscara `0x1`) deve estar ativo para leitura prosseguir. |
| `+0x28` | 4 Bytes | `float` | **Valor Alvo**. Provavelmente **Raio (Radius)**, **Escala (Scale)**, **Distância** ou **Timer** (inferência). |

### Estrutura em `param_1`
*   Apenas verificado se não nulo. Não há desreferenciação de offsets neste trecho de código.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** identificada no corpo da função. Operação puramente de acesso à memória e conversão de tipo.

## 6. Pseudocódigo Limpo (C-style)

```c
/**
 * Tenta ler uma propriedade float de uma entidade e retorna como double.
 * 
 * @param entityContext   Ponteiro para contexto/entidade principal (apenas validação de nulidade).
 * @param targetEntity    Ponteiro para a estrutura da entidade alvo.
 * @param outValue        Ponteiro para double onde o valor será armazenado.
 * @return                1 (TRUE) se leitura bem-sucedida, 0 (FALSE) caso contrário.
 */
int GetEntityFloatProperty(int entityContext, int targetEntity, double *outValue)
{
    // 1. Validação básica de ponteiros
    if (entityContext == 0 || targetEntity == 0 || outValue == 0) {
        return 0; // FALSE
    }

    // 2. Verificação de Flag de Validade/Ativo no offset +0x8 (Bit 0)
    //    (inferência: entidade deve estar "ativa" ou "válida")
    uint8_t flags = *(uint8_t *)(targetEntity + 0x8);
    if ((flags & 0x1) == 0) {
        return 0; // FALSE - Flag não setada
    }

    // 3. Leitura do float no offset +0x28
    //    (inferência: Raio de colisão, Escala uniforme, ou parâmetro de shader/tempo)
    float value = *(float *)(targetEntity + 0x28);

    // 4. Conversão para double e escrita na saída
    *outValue = (double)value;

    return 1; // TRUE
}
```