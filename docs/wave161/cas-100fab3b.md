# Relatório de Análise: `FUN_100fab3b`

## 1. Informações Gerais
*   **Endereço:** `0x100FAB3B`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB)
*   **Nome Provável:** `GetEntityFieldMasked` / `GetObjectPropertyMasked` (inferência)
*   **Retorno:** `uint` (valor do campo AND máscara `param_2`)

## 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `ushort` | `entityHandle` / `index` | Identificador da entidade/objeto (0xFFFF = inválido/nulo). |
| `param_2` | `ushort` | `bitMask` | Máscara de bits a ser aplicada sobre o valor lido. |

## 3. Globais e Estruturas (Offsets)
| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `PTR_DAT_10114670` | `ushort *` | **Tabela Global de Handles/Propriedades (Inferência)**. Array de `ushort` indexado por `entityHandle` para handles < 256. Provavelmente `g_entityTable` ou `g_handleMap`. |
| `FUN_100a93f5` | `int (__cdecl *)(int, void*, int, void*, int, int)` | **Função de Resolução de Handle Estendido (Inferência)**. Chamada quando `handle >= 256`. Provavelmente `ResolveHandle` ou `GetEntityDataPtr`. |

## 4. Chamadas Importantes
1.  **`FUN_100a93f5(1, &param_1, 1, &local_8, 0, 0)`**
    *   Resolve o valor associado a um handle "grande" (>= 256).
    *   Argumento `1` sugere tipo de operação (ex: `OP_READ` ou `TYPE_ENTITY`).
    *   Retorna `0` em falha (handle inválido), `!= 0` em sucesso.
    *   Escreve o valor bruto (provavelmente 32-bit, mas lido como `ushort` via `local_8`) em `local_8`.

## 5. Passo a Passo (Lógica)
1.  **Validação Nula:** Se `entityHandle == 0xFFFF`, retorna `0` imediatamente (handle inválido padrão Blitz3D).
2.  **Caminho Rápido (Handle Pequeno < 256):**
    *   Acessa diretamente a tabela global `PTR_DAT_10114670` no índice `entityHandle * 2` (tamanho `ushort`).
    *   Carrega o valor `ushort` para `local_8`.
3.  **Caminho Lento (Handle Grande >= 256):**
    *   Chama `FUN_100a93f5` para resolver o handle.
    *   Se a resolução falhar (retorno `0`), retorna `0`.
    *   Valor resolvido fica em `local_8`.
4.  **Aplicação de Máscara:** Retorna `local_8 & 0xFFFF & bitMask`.
    *   Garante que o resultado seja truncado para 16 bits antes de aplicar a máscara do usuário.

## 6. Pseudocódigo Limpo

```c
// Inferência: Nomes e tipos baseados em padrões Blitz3D (BBB3D)
uint GetEntityFieldMasked(ushort entityHandle, ushort bitMask)
{
    uint fieldValue = 0;

    // 1. Handle nulo/inválido (0xFFFF padrão Blitz3D)
    if (entityHandle == 0xFFFF) {
        return 0;
    }

    // 2. Acesso direto à tabela de handles pequenos (cache/array fixo < 256)
    if (entityHandle < 256) {
        // PTR_DAT_10114670 -> g_entityHandleTable (ushort*)
        fieldValue = (uint)g_entityHandleTable[entityHandle];
    }
    // 3. Resolução via sistema de handles estendido (handles >= 256)
    else {
        // FUN_100a93f5 -> ResolveHandleEx / GetEntityData
        // Args: (opType=1, pHandleIn, count=1, pValueOut, unk1=0, unk2=0)
        int success = ResolveHandleEx(1, &entityHandle, 1, &fieldValue, 0, 0);
        if (success == 0) {
            return 0; // Handle inválido ou erro na resolução
        }
    }

    // 4. Aplica máscara de bits (trunca para 16 bits antes)
    return (fieldValue & 0xFFFF) & bitMask;
}
```