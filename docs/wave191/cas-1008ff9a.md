# Relatório de Análise: `FUN_1008ff9a`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1008FF9A`
*   **Nome Provável:** `GetEntityField_Byte` ou `ReadEntityProperty8` (inferência)
*   **Assinatura Estimada:**
    ```c
    int __cdecl GetEntityField_Byte(int entityHandleOrPacked);
    ```
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D), argumento passado via pilha/registrador (`param_1`).

## 2. Parâmetros
| Nome (Decompilado) | Tipo Estimado | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (packed) | Valor de 32 bits contendo: **Low Word (bits 0-15)**: Handle/ID da entidade (ex: `entityHandle`). **High Byte (bits 16-23)**: Índice do campo/offset (inferência). **Highest Byte (bits 24-31)**: Provavelmente tipo/tamanho ou flags (inferência). |

## 3. Análise Passo a Passo
1.  **Validação do Handle (Low Word):**
    *   Extrai os 16 bits menos significativos de `param_1` (`(short)param_1`).
    *   Verifica se **não é igual a `-1` (0xFFFF)**. Em Blitz3D, `-1` costuma representar `NULL` ou handle inválido.
    *   Se for `-1`, salta para o final e retorna `-1` (erro).

2.  **Chamada de Resolução/Leitura (`FUN_1008fe74`):**
    *   Prepara argumentos para `FUN_1008fe74`:
        *   `arg1`: Endereço do **3º byte** de `param_1` (`&param_1 + 2`). Aponta para o byte de índice do campo (bits 16-23).
        *   `arg2`: Valor completo de `param_1` (packed).
        *   `arg3`: `0` (flag/offset extra?).
        *   `arg4`: `0` (flag/offset extra?).
    *   Executa `FUN_1008fe74`. Provavelmente resolve o ponteiro base da entidade + offset do campo e lê o valor (inferência).

3.  **Verificação de Sucesso:**
    *   Se `FUN_1008fe74` retorna `1` (sucesso/verdadeiro):
        *   Retorna o byte localizado em `param_1._2_1_` (bits 16-23 do `param_1` original). **Nota:** Isso sugere que a função retorna o *índice do campo* ou um valor lido que coincidentemente está nessa posição, ou que `FUN_1008fe74` modifica a pilha/registradores de forma não capturada. Mais provável: retorna o valor lido do campo (byte) que foi colocado em `AL`/`_2_1_` pela sub-rotina (inferência forte sobre convenção de retorno de byte em `EAX`).

4.  **Falha:**
    *   Se handle inválido OU `FUN_1008fe74` falhar (retorno `!= 1`): Retorna `-1`.

## 4. Globais, Estruturas e Offsets
*   **Nenhum global direto acessado** no corpo desta função.
*   **Estrutura Implícita (Packed Arg `param_1`):**
    *   `Offset 0x00` (Word): `entityHandle` (validado contra `-1`).
    *   `Offset 0x02` (Byte): `fieldIndex` (passado por referência para `FUN_1008fe74` e usado como valor de retorno em caso de sucesso).
    *   `Offset 0x03` (Byte): `flags_ou_tipo` (não usado explicitamente aqui).
*   **`FUN_1008fe74`**: Função auxiliar crítica. Provavelmente `ResolveEntityFieldPointer` ou `GetEntityFieldPtr`.

## 5. Chamadas Importantes
| Endereço | Nome (Atual) | Nome Provável (Inferência) | Propósito |
| :--- | :--- | :--- | :--- |
| `0x1008FE74` | `FUN_1008fe74` | `ResolveEntityField` / `GetFieldPtr` | Recebe ponteiro para índice do campo, handle packed, e flags. Retorna `1` se encontrou/leu o campo. Provavelmente escreve o valor lido em `AL` (byte baixo de `EAX`). |

## 6. Pseudocódigo Limpo

```c
// Retorna o valor do byte (campo) da entidade, ou -1 se erro.
// param_1: Packed (Handle[15:0] | FieldIndex[23:16] | Flags[31:24])
int __cdecl GetEntityField_Byte(int packedArgs)
{
    // Extrai Handle (Low Word)
    short entityHandle = (short)packedArgs;

    // 1. Valida Handle (Blitz3D NULL handle == -1)
    if (entityHandle != -1)
    {
        // 2. Tenta resolver/ler o campo
        // &packedArgs + 2 aponta para o byte FieldIndex (bits 16-23)
        // FUN_1008fe74 provavelmente popula AL com o valor lido do campo
        if (FUN_1008fe74((int)&packedArgs + 2, packedArgs, 0, 0) == 1)
        {
            // 3. Sucesso: Retorna o byte lido (provavelmente em AL / packedArgs._2_1_)
            // Inferência: FUN_1008fe74 retorna o valor do campo em AL, 
            // que coincide com a posição _2_1_ do argumento original na pilha/registrador.
            return (unsigned char)(packedArgs >> 16); // Ou simplesmente o valor retornado em EAX (byte)
        }
    }

    // 4. Falha: Handle inválido ou campo não encontrado
    return -1;
}
```

**Observações Finais:**
*   O retorno `(int)param_1._2_1_` no assembly original é ambíguo: pode significar "retorna o byte do índice do campo" (o que faria pouco sentido sem ler a memória) ou "retorna o valor que a sub-rotina deixou no registrador `AL` (byte baixo de EAX), que o decompilador mapeou erroneamente para o byte 2 do argumento da pilha". A interpretação do pseudocódigo acima assume a **segunda hipótese** (leitura real de memória via `FUN_1008fe74`).