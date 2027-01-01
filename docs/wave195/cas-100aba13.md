# Relatório de Análise: `FUN_100aba13`

## 1. Informações Gerais
*   **Endereço:** `0x100aba13`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão x86)
*   **Nome Provável:** `GetObjectField4` / `GetEntityPtrAtOffset4` (inferência)
*   **Retorno:** `undefined4` (ponteiro/handle genérico de 32 bits)

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para uma estrutura de objeto/entidade (provavelmente `TEntity*` ou similar do Blitz3D). |

## 3. Passo a Passo
1.  Inicializa o registrador de retorno (`uVar1`) com `0` (NULL).
2.  Verifica se `param_1` é diferente de `0` (validação de ponteiro nulo).
3.  Se válido, chama `FUN_100abbd0` passando `param_1`.
    *   *Suposição:* `FUN_100abbd0` retorna um ponteiro para uma subestrutura ou o próprio objeto validado/ajustado.
4.  Acessa o campo no **offset `+0x4`** do resultado retornado por `FUN_100abbd0`.
5.  Retorna o valor lido (ponteiro/handle).

## 4. Globais, Estruturas e Offsets
Nenhuma variável global acessada diretamente.

**Estrutura Inferida (inferência):**
```c
struct SubStruct_100abbd0 { // Retorno de FUN_100abbd0
    // +0x0: unknown
    void* field_0x4;      // Offset 0x4 - Ponteiro retornado por esta função
    // ...
};
```
*   **Offset `+0x4`**: Segundo campo (DWORD/Pointer) da estrutura retornada por `FUN_100abbd0`.

## 5. Chamadas Importantes
| Endereço | Função | Propósito Provável |
| :--- | :--- | :--- |
| `0x100abbd0` | `FUN_100abbd0` | Obter ponteiro base para acesso ao campo `+0x4` (pode ser `GetEntityData`, `GetMesh`, ou validador de tipo). |

## 6. Pseudocódigo Limpo

```c
// Retorna o ponteiro armazenado no offset +0x4 da subestrutura obtida via FUN_100abbd0
void* __cdecl GetObjectField4(int entityPtr)
{
    void* result = NULL; // 0x0

    if (entityPtr != 0) {
        int subStructPtr = FUN_100abbd0(entityPtr);
        // Acesso direto ao offset +0x4 (inferência: campo 'mesh', 'brush', 'child' ou similar)
        result = *(void**)(subStructPtr + 0x4);
    }

    return result;
}
```